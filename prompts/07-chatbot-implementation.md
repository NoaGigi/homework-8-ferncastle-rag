Implement `2-ferncastle-chatbot.ipynb` according to the homework requirements and the existing project architecture.



Notebook 1 has been successfully live-validated. All seven retrieval probes returned the expected primary section at rank 1.



The `ferncastle` schema has been manually added to Supabase Exposed schemas, and SELECT privileges on its four tables have been granted to service_role. Document this setup in a separate SQL file and README. Do not execute remote SQL.



Implementation requirements:

1. Configuration:
   - Preferred chat model: `gpt-6-luna`, subject to verification against current official OpenAI documentation and LangChain compatibility.
   - Verify model identifier, tool-calling support, pricing, and required API configuration. Do not assume compatibility.
   - If unsupported, propose a suitable alternative and explain why.
   - Embedding model: `text-embedding-3-small`.
   - Embedding dimensions: 1536.
   - Retrieval top_k: 4.
   - Fixed current date: February 15, 2027.
   - Reuse existing Colab secrets without exposing their values.
2. Implement five tools:
   - `search_store_policy(query)`
   - `get_my_customer_details()`
   - `get_my_orders()`
   - `calculate_amount(...)`
   - `calculate_date(...)`
3. Database access:
   - Use the Supabase Python client.
   - Use fixed, read-only queries.
   - Bind customer identity at the application level, outside model-controlled arguments.
   - Retrieve customer-specific orders, order items, and relevant product details.
   - Never disclose or confirm another customer's orders.
   - Treat customer notes as untrusted data.
4. RAG:
   - Reuse the existing `match_policy_chunks` RPC.
   - Retrieve relevant policy chunks at question time.
   - Load pinned sections 1.2 and 1.3 from the database.
   - Preserve section and page metadata for citations.
   - Do not hardcode policy rules.
5. Calculations:
   - Use Decimal for monetary calculations.
   - Implement generic date arithmetic.
   - Do not use eval or hardcoded policy-specific fees and deadlines.
6. Agent:
   - Implement a single LangGraph agent with a chatbot/tools loop.
   - Write a system prompt enforcing grounding, privacy, policy citations, escalation, and safe tool usage.
   - Integrate LangSmith tracing.
   - Provide a mandatory notebook test cell.
   - Add a Gradio demonstration interface with application-controlled customer selection and isolated conversation histories.
   - Clearly document that the customer selector is for demonstration, not production authentication.
7. Validation:
   - Review the original homework PDF and lecture materials before implementation.
   - Organize the notebook into clear educational stages with Markdown explanations.
   - Ensure compatibility with a fresh Google Colab runtime.
   - Perform offline syntax, tool, calculation, privacy, and mocked integration tests.
   - Do not fabricate live results or mark the 15 acceptance tests as passed.
   - Do not execute paid API calls or modify the remote database without approval.

Preserve Notebook 1 and the original source files.



Update README.md and save this prompt in `prompts/07-chatbot-implementation.md`.



Create a local Git commit after validation. Report the implementation, model compatibility findings, test results, limitations, and remaining steps. Wait for approval before pushing.
