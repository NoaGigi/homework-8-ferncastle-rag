Continue Homework 8 in the existing EX8 project.



Stage 1 is complete. The new Supabase project has been created manually, and ferncastle_seed.sql has been successfully executed.



Verified database row counts:

- customers: 15
- products: 30
- orders: 42
- order_items: 64

Implement only the first notebook: 1-index-store-policy.ipynb.



Follow the architectural decisions documented in README.md and the original homework instructions.

### 1. Configuration and dependencies

Make the notebook runnable in Google Colab from a fresh session.



Use the following Colab Secrets, with environment-variable fallback:

- OPENAI_API_KEY
- FERNCASTLE_SUPABASE_URL
- FERNCASTLE_SUPABASE_SECRET_KEY

Never print, hardcode, or commit credentials.



Use the Supabase Python Client.

### 2. PDF extraction

Load rag-ferncastle/Ferncastle_Home_Policy.pdf.



Extract and clean the document automatically.

- Exclude the table of contents from indexing.
- Remove repeated page headers and page numbers.
- Preserve section identifiers and titles.
- Reconstruct sections spanning multiple pages.
- Preserve table headers and row relationships.
- Pay particular attention to the tables in Sections 3.1, 4.1, 5.1, and 7.1.

Do not manually hardcode policy content.

### 3. Chunking

Implement structure-based chunking using numbered subsections and standalone sections.



Use RecursiveCharacterTextSplitter when additional splitting is justified.

- Target chunk size: 1000 characters.
- Overlap: 150 characters when recursive splitting is used.
- Treat chunk size as a guideline rather than a strict limit.
- Preserve complete rules and meaningful table rows.
- Avoid splitting unrelated sections together.

Include metadata for every chunk:

- chunk_id
- section_id
- section_title
- page_start
- page_end
- source

Display chunk statistics and representative examples so we can inspect the extraction and chunking quality before indexing.

### 4. Pinned context

Automatically extract Sections 1.2 and 1.3 from the original PDF.



Make these sections available for the future chatbot notebook without manually copying their policy content into the source code.

### 5. Supabase vector storage

Use pgvector in the public schema, separate from the ferncastle orders schema.



Create a separate SQL setup file for:

- Enabling pgvector.
- Creating the policy_chunks table.
- Storing 1536-dimensional embeddings.
- Creating an HNSW index using cosine distance.
- Creating a vector similarity search RPC function.
- Enabling RLS and configuring explicit, minimal required permissions.

Do not modify or reset the existing ferncastle schema.



Do not execute remote database setup automatically. Provide clear instructions for running the setup SQL manually in Supabase SQL Editor.

### 6. Embeddings and indexing

Use OpenAI text-embedding-3-small with 1536 dimensions.



Implement batched embedding generation and storage.



Make indexing safe to rerun without creating duplicate chunks.



Validate embedding dimensions before insertion.

### 7. Retrieval

Implement semantic similarity search using the same embedding model.



Use cosine similarity and initial top_k=4.



Return chunk content, metadata, and similarity scores.



Include representative retrieval checks covering returns, warranty, delivery, price matching, Club membership, cancellations, and mattress trials.



Do not hardcode expected answers into the retrieval implementation.

### 8. Documentation and validation

Explain each notebook stage using concise Markdown cells, following the educational style of the course.



Update README.md with the actual implementation decisions.



Save this complete prompt in prompts/02-rag-indexing.md.



Validate notebook structure and Python syntax locally where possible.



Clearly distinguish local validation from tests requiring API credentials and remote execution.



Do not implement Notebook 2, the LangGraph agent, database tools, Gradio, or the final acceptance tests yet.



At the end, report:

- Files created or modified.
- Dependencies selected.
- PDF extraction strategy.
- Chunking implementation.
- Chunk statistics, if locally available.
- SQL setup instructions.
- Validation results.
- Remaining manual steps.
- Any issues or unresolved decisions.
