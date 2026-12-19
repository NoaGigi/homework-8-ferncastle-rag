We are starting Homework 8 for the AI Agents course: Ferncastle Support Bot – RAG and an Orders Database.



Work in the current EX8 directory.



First, inspect the provided homework instructions and the rag-ferncastle folder or ZIP archive. Read the policy PDF, SQL seed file, and CSV files. Verify the actual database schema and policy structure.



We have already made the following architectural decisions:

- Two Google Colab notebooks, following the course structure.
- Supabase with PostgreSQL and pgvector.
- OpenAI text-embedding-3-small with 1536 dimensions.
- Cosine similarity and HNSW indexing.
- Structure-based chunking by numbered policy subsections, combined with recursive splitting when necessary.
- Target chunk size of 1000 characters and overlap of 150 characters when recursive splitting is used. Preserve complete rules and table structure.
- Initial retrieval setting: top_k=4.
- Pinned context containing Sections 1.2 and 1.3, loaded from the original policy.
- One LangGraph agent with a chatbot node and a tools node.
- Fixed, predefined, read-only database tools rather than model-generated SQL.
- Customer identity controlled by the application, never by the LLM.
- Python tools for monetary and date calculations.
- Gradio chat interface with a customer selector for demonstration.
- LangSmith tracing.
- Fixed current date: February 15, 2027.
- All credentials must be loaded from Colab Secrets or environment variables.

For this first stage only:

1. Inspect the supplied files and verify their contents.
2. Extract the ZIP archive if necessary, preserving the original files.
3. Prepare the following project structure:
   - 1-index-store-policy.ipynb
   - 2-ferncastle-chatbot.ipynb
   - rag-ferncastle/
   - prompts/
   - README.md
   - tests.md
   - .gitignore
4. Create notebook skeletons with Markdown headings only.
5. Document the planned architecture in README.md.
6. Save this complete prompt in prompts/01-project-setup.md.
7. Report any discrepancies between the homework instructions and the actual supplied files.

Do not implement the RAG pipeline, agent, database tools, or Gradio interface yet.



Do not hardcode policy rules, customer data, expected test answers, or credentials.



Do not delete or overwrite existing source files.



At the end, report:

- Files inspected.
- Files created.
- Actual database schema and row counts.
- Policy section structure.
- Potential PDF extraction and chunking issues.
- Any missing files or unresolved decisions.
