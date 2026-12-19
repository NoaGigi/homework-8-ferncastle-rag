-- Run manually in Supabase SQL Editor as the project owner.
begin;
create extension if not exists vector with schema public;
-- Supabase may already have installed vector in extensions.
set local search_path = pg_catalog, public, extensions;

create table if not exists public.policy_chunks (
    chunk_id text primary key,
    section_id text not null,
    section_title text not null,
    page_start integer not null check (page_start > 0),
    page_end integer not null check (page_end >= page_start),
    source text not null,
    content text not null check (length(content) > 0),
    pinned_content text,
    embedding vector(1536) not null
);

create index if not exists policy_chunks_cosine_hnsw
    on public.policy_chunks using hnsw (embedding vector_cosine_ops);

alter table public.policy_chunks enable row level security;
-- No client policies. Supabase service_role bypasses RLS.
revoke all on public.policy_chunks from public, anon, authenticated, service_role;
grant select, insert, update on public.policy_chunks to service_role;

create or replace function public.match_policy_chunks(
    query_embedding vector(1536), match_count integer default 4
) returns table (
    chunk_id text, section_id text, section_title text,
    page_start integer, page_end integer, source text,
    content text, similarity double precision
)
language sql stable security invoker
set search_path = pg_catalog, public, extensions
as $$
    select c.chunk_id, c.section_id, c.section_title,
           c.page_start, c.page_end, c.source, c.content,
           1 - (c.embedding <=> query_embedding)
    from public.policy_chunks as c
    order by c.embedding <=> query_embedding
    limit least(greatest(match_count, 1), 40)
$$;

revoke all on function public.match_policy_chunks(vector, integer)
    from public, anon, authenticated, service_role;
grant execute on function public.match_policy_chunks(vector, integer) to service_role;
notify pgrst, 'reload schema';
commit;
