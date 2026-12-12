create extension if not exists pgcrypto;

create table if not exists public.execution_tasks (
    id uuid primary key default gen_random_uuid(),
    objective text not null check (char_length(objective) between 5 and 500),
    action text not null check (action in ('uppercase_text')),
    payload jsonb not null default '{}'::jsonb,
    status text not null default 'queued'
        check (status in ('queued', 'running', 'succeeded', 'failed')),
    result jsonb,
    verification jsonb,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists execution_tasks_status_created_idx
    on public.execution_tasks (status, created_at desc);

alter table public.execution_tasks enable row level security;

-- Access is restricted to the server-side service role through the API adapter.
-- Do not grant anon or authenticated users direct table access.
revoke all on table public.execution_tasks from anon, authenticated;
grant all on table public.execution_tasks to service_role;
