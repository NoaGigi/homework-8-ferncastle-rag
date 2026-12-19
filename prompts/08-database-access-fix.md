Notebook 2 failed during live Colab execution.



LangSmith tracing enabled successfully, and load_pinned(db) completed.



The failure occurs at:
```lua
roster = sorted(r["customer_id"] for r in read_rows(
    db.schema("ferncastle").table("customers").select("customer_id"),
    ["customer_id"]))
```

Error:



RuntimeError: Cannot verify database rows. Check project URL, grants and index.



The ferncastle schema was manually added to Exposed schemas, and the SQL granting USAGE and SELECT privileges to service_role completed successfully.



Please investigate the root cause.



The current read_rows function suppresses the original exception. Add safe diagnostic information, including database error codes and sanitized error messages, without exposing credentials or customer data.



Check schema access, permissions, Supabase client compatibility and response normalization.



Perform offline regression tests. If a manual Supabase change is required, provide exact instructions and explain why.



Do not execute paid API calls or remote SQL.



Save this prompt in prompts/08-database-access-fix.md, commit the changes locally and report your findings.
