"""Offline regression tests. Run python -m unittest discover -s tests -v."""
import ast
import json
import unittest
from pathlib import Path
from unittest.mock import Mock

import httpx
from postgrest import SyncPostgrestClient


def notebook_functions():
    # Load the actual functions without running installs, secrets or live cells.
    path = Path(__file__).resolve().parents[1] / "1-index-store-policy.ipynb"
    cells = json.loads(path.read_text(encoding="utf8"))["cells"]
    ns = {"json": json, "SOURCE": "fixture", "PIN_IDS": ("1.2", "1.3"),
          "BATCH_SIZE": 1, "TOP_K": 4}
    for cell in cells:
        code = "".join(cell["source"])
        if cell["cell_type"] != "code" or code.startswith("%"):
            continue
        tree = ast.parse(code)
        tree.body = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                     or (isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "TABLE")]
        exec(compile(tree, cell["id"], "exec"), ns)
    return ns


class PolicyIndexTest(unittest.TestCase):
    def setUp(self):
        self.rows = {}
        self.writes = 0
        self.reply = None
        client = httpx.Client(transport=httpx.MockTransport(self.respond))
        self.addCleanup(client.close)
        self.ns = notebook_functions()
        self.chunks = [dict(chunk_id=sid, section_id=sid, source="fixture",
                            content=sid, pinned_content=sid) for sid in self.ns["PIN_IDS"]]
        self.ns.update(db=SyncPostgrestClient("https://example.invalid", http_client=client),
                       embed=Mock(side_effect=lambda texts: [[1.0]] * len(texts)),
                       pinned={c["section_id"]: c["content"] for c in self.chunks})

    def respond(self, request):
        self.assertEqual(request.url.path, "/policy_chunks")
        if request.method == "GET":
            if self.reply is not None:
                return self.reply
            columns = request.url.params["select"].split(",")
            return httpx.Response(200, json=[{k: r[k] for k in columns}
                                            for r in self.rows.values()])
        self.assertEqual(request.method, "POST")
        self.assertEqual(request.url.params["on_conflict"], "chunk_id")
        self.assertIn("resolution=merge-duplicates", request.headers["prefer"])
        self.writes += 1
        for row in json.loads(request.content):
            self.rows[row["chunk_id"]] = row
        return httpx.Response(201)

    def test_empty_then_existing_and_rerun(self):
        self.assertEqual(self.ns["stored_rows"](), [])
        self.ns["index_policy"](self.chunks)
        first = self.ns["stored_rows"]()
        self.assertEqual(len(first), 2)
        self.ns["index_policy"](self.chunks)
        self.assertEqual(self.ns["stored_rows"](), first)
        self.assertEqual(self.writes, 4)

    def test_encoded_arrays(self):
        for rows in ([], self.chunks):
            self.reply = httpx.Response(200, json=json.dumps(rows))
            self.assertEqual(self.ns["stored_rows"](), rows)

    def test_text_response_reproduces_original_failure(self):
        self.reply = httpx.Response(200, text="<html>example</html>")
        raw = self.ns["db"].table("policy_chunks").select("*").execute().data
        self.assertIsInstance(raw, str)
        with self.assertRaises(TypeError):
            {r["chunk_id"] for r in raw}
        with self.assertRaisesRegex(RuntimeError, "Project URL"):
            self.ns["index_policy"](self.chunks)
        self.ns["embed"].assert_not_called()
        self.assertEqual(self.writes, 0)

    def test_invalid_shapes_and_obsolete_ids_stop_before_embedding(self):
        for body in ({"error": "unexpected"}, ["bad"], [{}],
                     [dict(self.chunks[0], chunk_id=None)],
                     [dict(self.chunks[0], chunk_id="obsolete")]):
            with self.subTest(body=body):
                self.reply = httpx.Response(200, json=body)
                with self.assertRaises(RuntimeError):
                    self.ns["index_policy"](self.chunks)
        self.ns["embed"].assert_not_called()
        self.assertEqual(self.writes, 0)

    def test_duplicate_input(self):
        with self.assertRaises(ValueError):
            self.ns["index_policy"](self.chunks * 2)
        self.ns["embed"].assert_not_called()
