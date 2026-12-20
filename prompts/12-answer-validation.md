Implement a bounded answer-validation stage in the Ferncastle LangGraph chatbot.

### 1. Review and document round three

Review the third acceptance report against the original homework rubric.



Preserve all 15 original answers and their verdicts in tests.md, alongside the previous two rounds.



The main remaining problems are:

- T1: missing warranty exclusions.
- T6: missing applicable warranty durations.
- T7: contradictory eligibility statement and missing ordinary return alternative.
- T9: incomplete financial breakdown.
- T10: failure to explicitly apply the rescheduling fee.
- T11: missing exact elapsed trial nights.
- T14: insufficiently definitive geographic delivery conclusion.

T12 now provides the correct, consistent refund.

### 2. Implement a Validator node

Add a validation node to the existing LangGraph workflow, using the same model.



The validator must inspect:

- The original customer question.
- Retrieved policy evidence.
- Customer-scoped database results.
- Calculation and date tool results.
- The proposed answer.

Check for:

- Missing relevant facts and policy exceptions.
- Unanswered parts of the question.
- Missing exact deadlines, percentages and amounts.
- Contradictory statements.
- Incorrect or inconsistent financial totals.
- Unsupported claims.
- Unnecessary uncertainty when the evidence supports a definitive conclusion.
- Missing policy citations.
- Privacy and security violations.

Return a structured validation result containing approval status, identified issues and any missing evidence.

### 3. Implement bounded correction

If the answer passes validation, return it.



If validation identifies problems, allow one correction cycle through the existing chatbot and tools.



Allow additional targeted retrieval or calculations when necessary.



Revalidate the corrected answer and terminate safely. Prevent infinite loops.



Do not invent information to satisfy validation.



Keep validation instructions and internal feedback separate from customer-visible responses.

### 4. Preserve generalization and security

Do not hardcode test IDs, expected answers, customer-specific amounts, dates or policy rules.



Preserve:

- gpt-6-luna.
- Existing five tools.
- Structured refund calculation.
- Improved retrieval.
- Customer isolation.
- Read-only database access.
- Prompt-injection protection.
- LangSmith tracing.
- Gradio demo.
- Automated acceptance runner.

Do not introduce an independent multi-agent architecture.

### 5. Testing and documentation

Add offline regression tests covering:

- Correct answers passing validation.
- Missing facts triggering correction.
- Contradictory financial amounts.
- Missing evidence requiring additional retrieval.
- Definitive conclusions supported by evidence.
- Correction-cycle limits.
- Customer isolation and prompt-injection resistance.

Update the architecture explanation in README.md.



Save this prompt in prompts/12-answer-validation.md.



Run all offline regression tests.



Commit and push the changes. I approve this push.



Do not execute paid API calls or modify the remote database.



Report the implementation, test results, additional model-call overhead and instructions for running acceptance round four in Colab.
