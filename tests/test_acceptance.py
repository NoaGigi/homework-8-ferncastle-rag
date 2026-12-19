"""Compare Notebook 2 inputs with the assignment and exercise only mocked replies."""
import io
import os
import re
import tempfile
import unittest
from contextlib import nullcontext, redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

import nbformat
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
nb = nbformat.read(ROOT / "2-ferncastle-chatbot.ipynb", 4)
nbformat.validate(nb)
cells = {cell.id: cell.source for cell in nb.cells}


def extract_cases(path):
    cases = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages[2:5]:
            ids = page.crop((54, 0, 156, page.height)).extract_text()
            pairs = re.findall(r"(T\d+)\s+(C-\d+)", ids)
            column = page.crop((157, 0, 317, page.height)).extract_text()
            messages = re.findall("“([^”]+)”", " ".join(column.split()))
            cases.extend((tid, cid, q) for (tid, cid), q in zip(pairs, messages, strict=True))
    return cases


class AcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.reply = Mock(return_value="example")
        self.run = Mock(id="offline-id")
        self.run.get_url.return_value = "https://example.invalid/trace"
        self.ns = dict(answer=self.reply, re=re, os=os)
        exec(cells["chat-22"], self.ns)
        self.ns["trace"] = Mock(return_value=nullcontext(self.run))

    def test_inputs_and_default(self):
        cases = extract_cases(ROOT / "AI_Agents_Homework_RAG_Ferncastle.pdf")
        self.assertEqual([t for t, _, _ in cases], [f"T{i}" for i in range(1, 16)])
        self.assertEqual(self.ns["ACCEPTANCE_CASES"], cases)
        with redirect_stdout(io.StringIO()):
            exec(cells["chat-23"], self.ns)
        self.reply.assert_not_called()

    def test_export_isolation_and_continuation(self):
        self.reply.side_effect = [RuntimeError("sensitive error")] + [
            f"reply {i}\n```\nend" for i in range(2, 16)]
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(output), patch.dict(
                os.environ, LANGSMITH_TRACING="true"):
            rows, path = self.ns["run_acceptance"](tmp)
            report = path.read_text(encoding="utf-8")
        self.assertEqual(len(rows), 15)
        self.assertEqual(rows[0]["status"], "Error")
        self.assertEqual(rows[-1]["status"], "Completed")
        self.assertEqual(len({id(c.args[2]) for c in self.reply.call_args_list}), 15)
        for case, call, row in zip(self.ns["ACCEPTANCE_CASES"], self.reply.call_args_list,
                                   rows, strict=True):
            self.assertEqual(call.args, (*case[1:], {}))
            self.assertEqual(row["verdict"], "Pending manual review")
            for text in (report, output.getvalue()):
                for field in (*case, row["answer"], row["status"]):
                    self.assertIn(field, text)
                self.assertNotIn("sensitive error", text)
        self.assertIn("offline-id", rows[11]["trace"])
        self.assertIn("https://example.invalid/trace", report)
        self.ns["trace"].assert_called_once()

    def test_trace_failure_does_not_repeat_call(self):
        with patch.dict(os.environ, LANGSMITH_TRACING="true"):
            self.run.get_url.side_effect = RuntimeError()
            result = self.ns["run_case"](*self.ns["ACCEPTANCE_CASES"][11])
            self.assertIn("offline-id", result["trace"])
            self.reply.assert_called_once()
            self.ns["trace"].side_effect = RuntimeError()
            result = self.ns["run_case"](*self.ns["ACCEPTANCE_CASES"][11])
            self.assertIn("unavailable", result["trace"])
            self.assertEqual(self.reply.call_count, 2)
        with patch.dict(os.environ, LANGSMITH_TRACING="false"):
            result = self.ns["run_case"](*self.ns["ACCEPTANCE_CASES"][11])
            self.assertIn("disabled", result["trace"])
            self.assertEqual(self.reply.call_count, 3)
