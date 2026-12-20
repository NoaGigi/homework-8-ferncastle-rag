# Ferncastle Support Bot

Homework 8 · AI Agents · Customer support with policy retrieval and scoped order lookup

Notebook 1 builds the policy index. Notebook 2 runs the support chatbot against the existing index and seeded orders. Use separate fresh Colab runtimes because the notebooks have different SDK pins. See the [saved prompts](prompts/) and [acceptance test log](tests.md).

## Submission

**Selected version · round three · 7/15.** Notebook 2 and its compatible regression tests match [f77d83e](https://github.com/NoaGigi/homework-8-ferncastle-rag/commit/f77d83e64baafb86c1ccddba2418aa650d8eb51d). The submitted graph has one chatbot and a tools node. It has no validator. Its score comes from the original Colab run on December 20, 2026. No run met all 15 acceptance criteria.

[Open the chatbot in Colab](https://colab.research.google.com/github/NoaGigi/homework-8-ferncastle-rag/blob/main/2-ferncastle-chatbot.ipynb) · [Open indexing in Colab](https://colab.research.google.com/github/NoaGigi/homework-8-ferncastle-rag/blob/main/1-index-store-policy.ipynb) · [Selected answers](tests.md#selected-run) · [T12 trace evidence](T12-evidence.md) · [Reflection](#reflection)

| Round | Implementation | Passes | What we learned |
|---|---|---:|---|
| 1 | [d079325](https://github.com/NoaGigi/homework-8-ferncastle-rag/commit/d079325) | 8/15 | Correct complex refund, incomplete coverage of exceptions and deadlines |
| 2 | [214f0d9](https://github.com/NoaGigi/homework-8-ferncastle-rag/commit/214f0d9) | 8/15 | More order detail, but inconsistent T12 totals and a T14 retrieval miss |
| **3** | **[f77d83e](https://github.com/NoaGigi/homework-8-ferncastle-rag/commit/f77d83e)** | **7/15** | Scoped refund calculation, targeted expansion and substantive replies across all cases |
| 4 | [b5e145f](https://github.com/NoaGigi/homework-8-ferncastle-rag/commit/b5e145f) | 8/15 | Experimental validator returned four generic referrals |
| 5 | [923b1f9](https://github.com/NoaGigi/homework-8-ferncastle-rag/commit/923b1f9) | 6/15 | Revised validator still returned four generic referrals |

The [75 original replies and verdicts](tests.md) show where the selected version fell short. It passed T2, T3, T5, T8, T12, T13 and T15. It missed exclusions, component durations, precise timing or a complete decision in the remaining cases. T7 contained contradictory advice. Each version has only one recorded run, so the scores cannot establish repeatability.

I chose round three for its auditable line-level arithmetic, customer isolation and targeted retrieval. The [T12 evidence](T12-evidence.md) shows exactly how the eligible subtotal became a single $480.65 refund. The [round-four investigation](round-4-langsmith-diagnostic.md) found that none of six correction attempts produced a pass. Reviews accounted for about 49% of the estimated model cost that round. The selected version avoids those calls and their latency. Comparable total cost measurements are unavailable for all five rounds.

## Reflection

T7 was the hardest case because two damaged items needed separate reporting deadlines and the sideboard also required an ordinary return calculation. In round two, three T14 searches missed the delivery-zone rule, so the model lacked the necessary evidence. In T12 the model had the right facts but used the whole order as the refund base, which led me to move the calculation into a tool that works from eligible quantities. The later validator sometimes challenged correct calculations and replaced useful answers with referrals. Before deployment I would bind orders to authenticated accounts, restrict database permissions and repeat the evaluation with varied questions and human review of disputed outcomes.

## Starting from a fresh runtime

For an already configured demo project, go straight to [Notebook 2 setup](#setup-and-first-run). For an independent reproduction, use your own empty Supabase project, load the [seed](rag-ferncastle/data/ferncastle_seed.sql) once, then follow the indexing and chatbot instructions in order. The seed **drops and recreates the orders schema**. Never apply it to a populated project. Opening a Colab link does not transfer secrets. The [original handout](AI_Agents_Homework_RAG_Ferncastle.pdf) describes the fictional dataset and grading requirements.

## 1. Index the policy

1. Open [Notebook 1](1-index-store-policy.ipynb) in a fresh Colab runtime. Run sections 1–4 from the project root or upload [the original policy](rag-ferncastle/Ferncastle_Home_Policy.pdf) when prompted. Review all four tables, page spans and sample chunks.
2. In the existing Supabase project, open **SQL Editor → New query**. Paste the entire [policy setup SQL](sql/setup_policy.sql) and click **Run**. Do not rerun the orders seed. Setup uses public for the table, HNSW index, RPC and new vector installations. It also supports an existing extension in extensions.
3. In Colab Secrets enable access to `OPENAI_API_KEY`, `FERNCASTLE_SUPABASE_URL` (project HTTPS URL) and `FERNCASTLE_SUPABASE_SECRET_KEY` (backend secret key). Each falls back to the environment. Keep the key private. RLS blocks ordinary clients. The service role bypasses RLS and receives SELECT, INSERT and UPDATE on this table and EXECUTE on the invoker RPC. This powerful project key is unsuitable for browser code.
4. Run sections 5–7. The Supabase Python client checks access, then the notebook calls the paid embeddings API and upserts batches of 16. It checks saved text and pinned context, then prints four ranked results for each of seven questions. Review relevance manually. These checks do not run the 15 chatbot tests.

### Extraction and indexing

PDFPlumber 0.11.9 filters the bottom margin and uses heading type sizes to skip the contents list. It groups short horizontal rules by height to recover table cell boundaries and checks row text. These layout assumptions are specific to this edition. Section 1.2 spans pages 1–2 and Section 10 spans pages 6–7.

| Section | Subsections |
|---|---|
| 1. About this policy | 1.1–1.3 |
| 2. Ordering, prices and price match | 2.1–2.2 |
| 3. Delivery | 3.1–3.4 |
| 4. Assembly service | 4.1–4.2 |
| 5. Returns | 5.1–5.5 |
| 6. Damage on delivery | 6.1–6.2 |
| 7. Warranty | 7.1–7.3 |
| 8. Cancelling an order | 8.1–8.2 |
| 9. Ferncastle Club | Standalone |
| 10. Caring for your furniture | Standalone with material labels |
| 11. Contact us | Standalone |

Start with 23 numbered subsections and three standalone sections. LangChain's RecursiveCharacterTextSplitter uses whole paragraphs for oversized prose, targeting 1,000 characters including headings with up to 150 characters of overlap. Keep definitions and table sections intact. The first chunk of each pinned section stores its complete extracted text in `pinned_content`. Notebook 2 can use the filtered read in `load_pinned()` to recover 1.2 and 1.3 in order without overlap or similarity search.

Both documents and queries use OpenAI `text-embedding-3-small` (1,536 dimensions). Validate dimensions, finite values and nonzero vectors before writing. Stable IDs combine source stem, section and part number. Reruns regenerate embeddings and upsert by primary key. A changed layout with obsolete keys stops for review. Writes are atomic per batch, so rerun after any interrupted upload. The dedicated public.policy_chunks table holds one policy. The match_policy_chunks RPC orders by cosine distance and reports 1 minus distance. Initial top_k is 4.

### Local validation

The supplied seven-page PDF produced 27 chunks (239 minimum, 408 median, 925 maximum characters). Only 1.2 split. The four tables contain 3, 5, 9 and 6 data rows respectively. Notebook format and Python syntax passed local checks. Test doubles verified two successive upserts, pinned text recovery, rejection of a malformed vector and the retrieval loop.

### Live retrieval validation in Google Colab

Notebook 1 completed successfully after the project owner changed `FERNCASTLE_SUPABASE_URL` from the Supabase dashboard URL to the project API URL. With `top_k=4`, **all seven probes ranked the expected primary policy section first**. The indexing architecture and retrieval settings remain unchanged.

| Retrieval probe | Section at rank 1 | Cosine similarity |
|---|---:|---:|
| Returns | 5.1 | 0.673 |
| Warranty | 7.1 | 0.650 |
| Delivery | 3.1 | 0.547 |
| Price match | 2.2 | 0.637 |
| Club membership | 9 | 0.529 |
| Made-to-order cancellation | 8.2 | 0.631 |
| Mattress trial | 5.5 | 0.725 |

These [reported Colab results](prompts/06-live-rag-validation.md) measure policy retrieval only. The [homework acceptance tests](tests.md) also evaluate order lookup, customer isolation and calculations.

## 2. Answer customer questions

### Setup and first run

1. The owner has already added `ferncastle` to Supabase Data API exposed schemas alongside `public` and granted SELECT on the four tables to `service_role`. For a new project, expose the schema manually and apply [schema usage and table grants](sql/ferncastle_read_access.sql) after seeding. Existing projects need no reseed. The SQL grants read access without removing broader privileges.
2. Open [Notebook 2](2-ferncastle-chatbot.ipynb) in a fresh Python 3.11+ Colab runtime. Enable the three Notebook 1 secrets. Set `LANGSMITH_API_KEY` for tracing and optionally `LANGSMITH_PROJECT` (default `ferncastle-support`). The notebook falls back to environment variables. Without a tracing key the notebook reports tracing off.
3. Run sections 1–8 in order. The connection check reads pinned text and the demo ID roster. No indexing is needed. In section 9, choose an ID and message and enable `RUN_LIVE_TEST` when ready for paid requests. Each invocation starts fresh. For T12, inspect the policy and order tool outputs in LangSmith and capture the retrieved chunks and scoped records. Treat traces as private and share only reviewed course evidence.
4. Optionally enable `LAUNCH_DEMO` in section 10. The Colab share link can expose a paid app to anyone with the URL. Keep it private and close the app after class. **The selector is for fictional demo accounts only.** A production app must authenticate the user and bind their identity on the server. Gradio session state keeps separate histories per ID and passes at most six previous exchanges to the model.

### Live connection and initial chatbot test

The project owner [confirmed a successful Colab run](prompts/09-acceptance-tests.md). Saving the Exposed schemas configuration in Supabase resolved PGRST106. Notebook 2 loaded the policy and customer roster. The initial chatbot reply provided Ferncastle customer care contact details and opening hours and cited Section 11.

### Selected retrieval and calculation design

- **Search.** The agent requests one short policy query per intent and avoids equivalent repeats. Delivery-area queries gain policy vocabulary before embedding. If the first four results lack zone terminology, one wider RPC requests eight results with that same query vector. For other unresolved topics the model can request eight directly with `broaden=True`. There is no cross-query cache, fixed section selection or new index. The zone check is a heuristic.
- **Refunds.** After reading the current customer's orders, the agent classifies each line and provides eligible quantities, percentage deductions and any supported charge adjustments. The existing calculator's `refund` operation uses only prices from that turn's scoped order snapshot. It rejects missing or repeated lines, excess units and supplied gross operands. Decimal arithmetic rounds each line deduction half up to cents and computes eligible merchandise plus refundable charges minus line deductions and one shared fee. The prompt requires one final tool result per option. Eligibility, rates and faithful reporting still depend on the model.
- **Completeness.** Check status alongside the slot, fee rates alongside dollar amounts, alternative return conditions and deadlines, the last free cancellation date and exact elapsed trial nights.

### Run T1–T15 in section 11

1. Run sections 1–8 with LangSmith tracing enabled. The individual test and Gradio switches can stay off. Section 11 includes the exact customer IDs and messages extracted from pages 3–5 of the assignment. No PDF upload is required.
2. Set `RUN_ACCEPTANCE_TESTS=True` only when ready for paid API use. Each case starts with a new empty history. A failed case records the exception type and the runner continues. Reset the switch before saving the notebook.
3. Download the timestamped `ferncastle-acceptance-*.md` report. If the browser blocks the download, open the Colab Files panel. Each result is written immediately so earlier answers survive an interrupted run while the runtime remains available.
4. **Completed** means a reply was returned. Evaluate each full answer against the original rubric and record the reply, pass or fail, failures, fixes and any rounding differences in [tests.md](tests.md). Review exports for sensitive content before publishing.
5. The original [T12 evidence](T12-evidence.md) includes the trace link and a sanitized SDK export. Its public copy requires no sign-in.

### Troubleshooting the Notebook 2 roster read

In a fresh runtime run sections 1–8 only. Section 8 prints package versions and the public read checkpoint. A successful pinned read validates public access only. The roster uses a separate GET with `Accept-Profile: ferncastle`. The original generic exception hid the live cause. No schema change is confirmed necessary. Use the sanitized code before changing settings.

| Code | Check |
|---|---|
| PGRST106 | Open the same Supabase project as the Colab project URL. In Data API settings → Exposed schemas, confirm `ferncastle` is saved alongside `public`. Save if missing, then retry section 8. Extra search path alone does not expose a schema. |
| 42501 | Confirm Colab uses the project's backend secret key. In Supabase SQL Editor review the grants below. If a permission is false, apply only the missing grant from [read access](sql/ferncastle_read_access.sql). |
| PGRST205, 42P01 | In Table Editor select schema `ferncastle` and verify `customers` exists in this project. If present and exposed but PGRST205 persists, run `NOTIFY pgrst, 'reload schema'` in SQL Editor to refresh PostgREST metadata. Never rerun the seed as a diagnostic. |
| 401, 403, PGRST301, PGRST303 | Check the project and backend key pairing privately. Do not paste secrets into notebook cells or logs. |
| EMPTY | The request succeeded with no visible customers. Check the selected project, seeded rows and active role. Keep RLS enabled. |
| NON_JSON, SHAPE, FIELDS, CLIENT | Verify the project API origin and restart with the notebook's pinned dependencies. The reader accepts row arrays and JSON-encoded arrays. It rejects incomplete or malformed records. |

Optional read-only grant check in the project's SQL Editor. It returns permission flags without reading customer data.

```sql
select has_schema_privilege('service_role', 'ferncastle', 'USAGE') as schema_usage,
       has_table_privilege('service_role', 'ferncastle.customers', 'SELECT') as customers_read,
       has_table_privilege('service_role', 'ferncastle.orders', 'SELECT') as orders_read,
       has_table_privilege('service_role', 'ferncastle.order_items', 'SELECT') as items_read,
       has_table_privilege('service_role', 'ferncastle.products', 'SELECT') as products_read;
```

If these checks pass but access still fails, compare the request time with the project's private API logs. Share only the sanitized notebook diagnostic and package versions. See [Supabase custom schemas](https://supabase.com/docs/guides/api/using-custom-schemas) and [PostgREST error codes](https://docs.postgrest.org/en/stable/references/errors.html).

### Model and evidence

The chatbot uses the low-cost `gpt-6-luna` model with `reasoning_effort="none"` and Chat Completions. [LangChain ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai) binds the five tools with `use_responses_api=False`. Embeddings are billed separately. The first Colab run confirmed account access.

One LangGraph chatbot node requests tools and receives their results from a ToolNode. Each admitted turn starts with a policy search. The model can refine its query before answering.

| Tool | Evidence or operation |
|---|---|
| `search_store_policy` | Embed with text-embedding-3-small (1,536 dimensions) and call match_policy_chunks with four results by default or eight for a wider search. Preserve section, page, chunk and similarity metadata. Full sections 1.2 and 1.3 also come from the index. |
| `get_my_customer_details` | Fetch membership and delivery zone for the application-bound ID. |
| `get_my_orders` | Filter orders by that ID, items by those order IDs and products by those SKUs. Expose a note-presence flag and discard untrusted checkout text. |
| `calculate_amount` | Decimal arithmetic and line-based refund calculations from scoped order data. |
| `calculate_date` | Signed date differences, weekdays, calendar or business days and year offsets against a fixed 2027-02-15 clock. |

Neither customer tool takes an identity argument. The application checks explicit order references against the selected account before and after the graph. Missing and inaccessible references get the same response. The service key bypasses RLS, so the application enforces scope through fixed read queries. The model never supplies SQL. The system prompt requires citations and escalation when evidence is insufficient.

Run `python -m unittest discover -s tests -v` from EX8 with the Notebook 2 dependencies, nbformat and pdfplumber 0.11.9 installed. Offline tests compare all 15 input pairs with the PDF and use simulated replies, traces and HTTP responses. They do not score T1–T15.

## Source audit

[Seed SQL](rag-ferncastle/data/ferncastle_seed.sql) defines schema `ferncastle`. All four CSV headers and all 151 records match the seed after type normalization. An in-memory SQLite check of the table definitions and inserts with schema prefixes removed found no foreign key violations. This was an offline check.

| Table | Rows | Columns in source order |
|---|---:|---|
| customers | 15 | customer_id (PK), full_name, email, city, delivery_zone, club_member, club_since |
| products | 30 | sku (PK), name, category, made_to_order, list_price, current_price |
| orders | 42 | order_id (PK), customer_id (FK → customers), order_date, status, delivery_method, delivery_slot, delivered_date, delivery_fee, payment_method, customer_note |
| order_items | 64 | order_id (FK → orders), line_no, sku (FK → products), quantity, unit_price, clearance, assembly_fee |

The line key is (order_id, line_no). IDs and SKUs are text. Prices and fees use numeric(10,2). Nullable fields are club_since, delivery_slot, delivered_date and customer_note.

**Seed warning.** Running the seed drops and recreates the entire ferncastle schema, including its grants. The policy index lives separately in public. All four order tables have RLS enabled without client policies.

### Differences and limitations

- The handout calls full_name “name” and omits order_id and line_no from the line-item summary.
- T3 and T4 say “last week”, but the recorded deliveries are 12 days before the fixed Monday, outside the previous calendar week. Use database dates for calculations.
- Section 1.2 discusses item-specific delivery dates. Only orders has delivered_date, so split deliveries cannot be represented independently.
