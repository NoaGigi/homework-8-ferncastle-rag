Notebook 1 successfully completed its live execution in Google Colab.



The original FERNCASTLE_SUPABASE_URL incorrectly pointed to the Supabase dashboard. It was corrected to the project API URL, and the updated notebook completed successfully.



All seven semantic retrieval probes returned the expected primary policy section at rank 1:

- Returns: Section 5.1, similarity 0.673
- Warranty: Section 7.1, similarity 0.650
- Delivery: Section 3.1, similarity 0.547
- Price match: Section 2.2, similarity 0.637
- Club membership: Section 9, similarity 0.529
- Made-to-order cancellation: Section 8.2, similarity 0.631
- Mattress trial: Section 5.5, similarity 0.725

Document these live validation results in README.md.



Keep top_k=4 and the existing indexing architecture unchanged.



Clearly distinguish these seven retrieval probes from the 15 final homework acceptance tests, which remain pending.



Save this prompt in prompts/06-live-rag-validation.md and create a local commit.



Do not rerun indexing, execute paid API calls, modify the remote database, or implement Notebook 2 yet.



I approve pushing this documentation commit to GitHub.
