-- Reference for the existing manual setup. Run only when provisioning a new project.
-- In Supabase Data API settings add ferncastle to Exposed schemas, keeping public.
-- Run after ferncastle_seed.sql. Do not rerun the seed to change access.
grant usage on schema ferncastle to service_role;
grant select on table ferncastle.customers, ferncastle.orders,
    ferncastle.order_items, ferncastle.products to service_role;
-- No grants to browser roles. These grants do not revoke pre-existing privileges.
-- The backend service role bypasses RLS. Scope each query in trusted Python.
