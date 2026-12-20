# Ferncastle Support Bot

Homework 8 · AI Agents · Customer support with policy retrieval and scoped order lookup

Notebook 1 builds the policy index. Notebook 2 runs the support chatbot against the existing index and seeded orders. Use separate fresh Colab runtimes because the notebooks have different SDK pins. See the [saved prompts](prompts/) and [acceptance test log](tests.md).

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

### First acceptance review and revision

All 15 first-run cases executed. [Manual review](tests.md) found **8 passes and 7 incomplete answers**. The log preserves the original replies, the date-format assumption, evidence and possible causes. A citation alone cannot establish what else was retrieved. The revised agent has not yet been graded live.

The order tool now labels assembly bookings and calculates Decimal line subtotals, merchandise and assembly sums, and the gross order total including delivery. The stored assembly fee covers the line, including multi-unit lines. The total describes recorded charges, not an independently verified payment balance. Date results include a weekday, full date and comparison to the fixed clock.

The same model and four-result search now have more specific instructions for targeted follow-up searches, component coverage, exclusions, booked services, closed windows, separate remedies and net refunds. Additional searches can increase usage. The review does not change the index, schema, customer binding or test inputs. Compare a new run with the baseline, including previously passing cases. Save the new answers and evidence separately.

### Second acceptance review and changes for round three

Round two also produced 8 passes out of 15. T1, T5, T6 and T8 recovered. T3, T11, T12 and T14 regressed. T2, T7 and T9 stayed incomplete. [Both reports and verdicts](tests.md) distinguish findings from the owner's LangSmith review of T12 and T14 from hypotheses about the other five failures.

- **Search.** The agent requests one short policy query per intent and avoids equivalent repeats. Delivery-area queries gain policy vocabulary before embedding. If the first four results lack zone terminology, one wider RPC requests eight results with that same query vector. For other unresolved topics the model can request eight directly with `broaden=True`. There is no cross-query cache, fixed section selection or new index. The zone check is a heuristic. A live rerun must establish whether recall improves.
- **Refunds.** After reading the current customer's orders, the agent classifies each line and provides eligible quantities, percentage deductions and any supported charge adjustments. The existing calculator's `refund` operation uses only prices from that turn's scoped order snapshot. It rejects missing or repeated lines, excess units and supplied gross operands. Decimal arithmetic rounds each line deduction half up to cents and computes eligible merchandise plus refundable charges minus line deductions and one shared fee. The prompt requires one final tool result per option. Eligibility, rates and faithful reporting still depend on the model.
- **Completeness.** Check status alongside the slot, fee rates alongside dollar amounts, alternative return conditions and deadlines, the last free cancellation date and exact elapsed trial nights.

No reindexing or SQL is needed. Keep both previous runs. In the next T12 trace, verify the eligible quantities, fee inputs and final tool result against the reply. In T14, inspect separate intent searches and the coverage evidence. Do not assume a successful tool call means a correct answer.

### Third acceptance review and changes for round four

The [third report](tests.md) contains 15 completed replies. Strict review counted 7 passes and 8 failures. T12 gave one consistent refund. T4's closing advice excluded the last day despite naming the right deadline earlier. Treating that wording as acceptable would raise the count to 8. The third report predates validation.

### Round four evidence and final revision

[All 60 answers and verdicts](tests.md) are preserved. Round four scored **8/15**. The [LangSmith investigation](round-4-langsmith-diagnostic.md) includes the authenticated trace links and evidence for each failure. Four second rejections led to referrals. T10 lost a supported fee decision, T11 lost correct date arithmetic and T9 omitted the refund despite having the order and policy. T13 stopped safely before the graph.

For **round five**, open [Notebook 2 in Colab](https://colab.research.google.com/github/NoaGigi/homework-8-ferncastle-rag/blob/main/2-ferncastle-chatbot.ipynb) in a fresh runtime. Follow the section 11 instructions below. Keep the original index and database. Save the new Markdown report separately and retain the T12 reference. Live results for this revision are pending.

The final revision keeps four matches by default. A warranty query emphasizes component periods. Missing duration evidence triggers one eight-result search with the same vector, as with missing geographic coverage. The chatbot is asked to follow unresolved cross-references, evaluate remedies per item and avoid repeating resolved searches. The model still selects the relevant policy and inputs.

### Run T1–T15 in section 11

1. Run sections 1–8 with LangSmith tracing enabled. The individual test and Gradio switches can stay off. Section 11 includes the exact customer IDs and messages extracted from pages 3–5 of the assignment. No PDF upload is required.
2. Set `RUN_ACCEPTANCE_TESTS=True` only when ready for paid API use. Each case starts with a new empty history. A failed case records the exception type and the runner continues. Reset the switch before saving the notebook.
3. Download the timestamped `ferncastle-acceptance-*.md` report. If the browser blocks the download, open the Colab Files panel. Each result is written immediately so earlier answers survive an interrupted run while the runtime remains available.
4. **Completed** means a reply was returned. Evaluate each full answer against the original rubric and record the reply, pass or fail, failures, fixes and any rounding differences in [tests.md](tests.md). Review exports for sensitive content before publishing.
5. Open the T12 LangSmith reference and verify that policy chunks and scoped database rows are visible in its child runs. If the URL lookup fails, look up the run ID or search for `Ferncastle acceptance T12` in the configured project. A private link may require sign-in. Provide accessible reviewed evidence or redacted screenshots for grading. If tracing was disabled, enable it and rerun T12 separately with `print(format_case(run_case(*ACCEPTANCE_CASES[11])))` after the definitions cell.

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

[OpenAI's GPT-6 Luna documentation](https://developers.openai.com/api/docs/models/gpt-6-luna) lists `gpt-6-luna` at standard rates of $0.10 per million input tokens, $0.01 cached input and $0.50 output for ordinary contexts. This low-cost model supports function calling through Chat Completions with `reasoning_effort="none"`. [LangChain ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai) binds the five tools with `use_responses_api=False`. Embeddings are billed separately. The first Colab run confirmed account access. The revised behavior still needs live evaluation.

One LangGraph agent uses three nodes. Each admitted turn starts with a policy search.

```text
START → chatbot ⇄ tools
          ↓ draft
       validator → approved reply → END
          ├─ first rejection → chatbot ⇄ tools → validator
          └─ second rejection or failed check → safe referral → END
```

The same model reviews numbered tool evidence and the proposed answer without operational tools. Blocking issues, missing evidence and challenges are separate from optional paragraph deletions. A challenge must quote a scoped order, customer or policy result. Python checks the reference and quote. An unsupported challenge is replaced by a reminder to preserve verified results. Rejection still requires a new approval. Only an explicit approval of the remaining text allows whole optional paragraphs to be removed. Scope checks cover the original and retained text.

Python checks proposed refund and deadline references against successful calls in the current turn. It compares labeled net amounts to Decimal results, checks calculated cutoffs and flags omitted settlement calculations, inconsistent elapsed nights and missing notice comparisons in common English wording. The date tool returns the last notice date and whether the request meets the supplied minimum. These checks supplement review. They cannot establish whether every remedy was identified, whether a quote is relevant or whether the model chose the correct inputs. Unexpected phrasing can cause a missed check or a referral.

A single correction may request further evidence. The second review receives the earlier objections as untrusted context, the original tool evidence, new results and the revised draft. Only approved text or the safe response reaches the UI and chat history. Traces may contain private drafts and feedback.

Explicit inaccessible order references receive the same privacy reply as unknown orders. Scope checks run before reviewing drafts. Each draft has a maximum of 14 tool rounds, with a graph recursion limit as a backstop. Invalid review output, a failed validator call or exhausted tool budget cannot release an unapproved draft.

**Call overhead.** Approval adds one model call. Correction normally adds three calls relative to the original draft (first review, rewrite and recheck), plus another chatbot call per additional tool round. Searches may also incur embedding costs. These counts exclude provider retries. A pre-graph privacy refusal adds no model calls. This is a bounded model check, not proof of accuracy. The same model can repeat an error, and a referral may replace an otherwise useful draft.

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

## Later submission

Retain the rerun alongside the first run, confirm T12 evidence is accessible and write the 4–6 sentence reflection. Verify fresh Colab sessions, accessible notebook links and a public repository free of secrets before submission.
