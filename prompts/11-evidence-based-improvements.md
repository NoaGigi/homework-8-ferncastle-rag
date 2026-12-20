Continue improving the Ferncastle chatbot based on the second acceptance run and our completed LangSmith investigation.

### 1. Document the confirmed findings

T14 — Retrieval failure:

- The agent performed three different policy searches.
- None retrieved Section 3.1, which defines geographic delivery coverage.
- The previously suspected duplicate-result issue was a copying error.
- Offline investigation found no evidence of incorrect embedding reuse or query forwarding.

T12 — Reasoning and calculation-planning failure:

- RAG successfully retrieved Sections 5.1, 5.2, 5.3 and 5.4.
- The database returned the correct order details, prices, clearance status and delivery fee.
- All nine calls to calculate_amount were mathematically correct.
- The model incorrectly used the total order amount of $895 instead of the eligible merchandise subtotal of $627.
- It correctly calculated total deductions of $146.35 but did not use the calculator to perform the final subtraction.
- The final answer contained contradictory refund amounts of $748.65 and $480.65.

### 2. Improve retrieval quality

Investigate and implement a minimal, general-purpose improvement to policy retrieval.



Consider:

- Search queries that use policy-oriented terminology.
- Separating independent customer intents.
- Increasing retrieval coverage when the initial evidence is insufficient.
- Avoiding unnecessary repeated searches.

Keep the existing embedding model, vector store and chunking unless a change is justified.

### 3. Improve financial reasoning

Require a consistent calculation workflow:

- Determine eligibility for each item before calculating refunds.
- Sum only eligible merchandise.
- Identify applicable deductions using retrieved policy.
- Calculate the final refund using deterministic Python tools.
- Present one final amount consistent with the breakdown.

Consider improving the generic calculation tool to support multi-component calculations in a single call.



Do not hardcode Ferncastle policy rules or acceptance-test answers.

### 4. Address the remaining incomplete answers

Review the second acceptance report against the original assignment rubric, including:

- T2: order status and delivery details.
- T3: explicit restocking fee percentage.
- T7: alternative eligible return remedies.
- T9: exact free-cancellation deadline.
- T11: exact elapsed trial nights.

Treat the underlying causes of these failures as hypotheses because their LangSmith traces were not investigated.

### 5. Preserve the existing architecture

Do not introduce a separate validator agent or additional reflection node at this stage.



Preserve customer isolation, read-only database access, prompt-injection protection, policy citations and the automated acceptance runner.

### 6. Documentation and testing

- Preserve both previous acceptance runs and their honest verdicts in tests.md.
- Document the confirmed LangSmith findings separately from hypotheses.
- Permanently add the stronger retrieval regression tests identified during the offline investigation.
- Add offline tests for the new improvements.
- Update README.md where necessary.
- Save this prompt in prompts/11-evidence-based-improvements.md.

Commit and push the changes. I approve this push.



Do not execute paid API calls or modify the remote database.



Report the changes, test results and instructions for running the third acceptance round in Colab.
