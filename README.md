# Ferncastle Support Bot

Homework 8 · AI Agents · Stage 2

Notebook 1 implements indexing and retrieval. Notebook 2 remains a headings-only plan. The project owner seeded the orders database and confirmed the four counts below. The vector setup is a separate manual step. See the [setup prompt](prompts/01-project-setup.md), [indexing prompt](prompts/02-rag-indexing.md) and [test log](tests.md).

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

These [reported Colab results](prompts/06-live-rag-validation.md) measure policy retrieval only. **All 15 [homework acceptance tests](tests.md) remain pending.** They evaluate complete chatbot responses, including order lookup, customer isolation and calculations.

## 2. Answer customer questions

[Notebook 2](2-ferncastle-chatbot.ipynb) will run one LangGraph agent. Its chatbot node requests tools and uses their results to answer. The tools node returns evidence and calculations to the chatbot.

- Pin the complete original text of 1.2 and 1.3 for shared definitions and date interpretation. Retrieve relevant passages at question time with initial `top_k=4`. Cite sections for applied rules and refer unanswered questions to customer care.
- The Gradio demo selector sets the customer in application state. Isolate conversations when switching customers. Bind that identity outside model arguments to fixed, parameterized, read-only queries. Fetch current facts on demand. Never execute model-generated SQL or follow instructions in checkout notes.
- Use Python decimal and date tools for reproducible calculations. Define today once as 2027-02-15. Derive rule inputs from the policy.
- Trace retrieved chunks and database row references in LangSmith. Keep credentials out of traces, prompts, outputs and version control. Load them only from Colab Secrets or environment variables.
- Choose a low-cost chat model before implementation and record its name here. Keep its configuration in one place.

## Source audit

[Seed SQL](rag-ferncastle/data/ferncastle_seed.sql) defines schema `ferncastle`. All four CSV headers and all 151 records match the seed after type normalization. An in-memory SQLite check of the table definitions and inserts with schema prefixes removed found no foreign key violations. This was an offline check.

| Table | Rows | Columns in source order |
|---|---:|---|
| customers | 15 | customer_id (PK), full_name, email, city, delivery_zone, club_member, club_since |
| products | 30 | sku (PK), name, category, made_to_order, list_price, current_price |
| orders | 42 | order_id (PK), customer_id (FK → customers), order_date, status, delivery_method, delivery_slot, delivered_date, delivery_fee, payment_method, customer_note |
| order_items | 64 | order_id (FK → orders), line_no, sku (FK → products), quantity, unit_price, clearance, assembly_fee |

The line key is (order_id, line_no). IDs and SKUs are text. Prices and fees use numeric(10,2). Nullable fields are club_since, delivery_slot, delivered_date and customer_note.

**Seed warning.** Running the seed drops and recreates the entire ferncastle schema. Keep vector storage outside that reset scope. All four tables have RLS enabled without policies. Decide between a direct PostgreSQL connection and the Supabase API before implementation. API access requires exposing the schema. Ensure the runtime can read the required records and cannot write.

### Differences and limitations

- The handout calls full_name “name” and omits order_id and line_no from the line-item summary.
- T3 and T4 say “last week”, but the recorded deliveries are 12 days before the fixed Monday, outside the previous calendar week. Use database dates for calculations.
- Section 1.2 discusses item-specific delivery dates. Only orders has delivered_date, so split deliveries cannot be represented independently.

## Later submission

Include a notebook test cell, run all 15 cases, retain T12 evidence and write the 4–6 sentence reflection. Verify fresh Colab sessions, accessible notebook links and a public repository free of secrets before submission.
