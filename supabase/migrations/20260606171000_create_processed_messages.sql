-- Tabela de idempotência para evitar processamento duplicado de mensagens/webhooks
create table if not exists public.processed_messages (
  message_id text primary key,
  igreja_id uuid not null references public.igrejas(id) on delete cascade,
  processed_at timestamptz not null default now()
);

-- Ativar RLS para garantir isolamento por tenant
alter table public.processed_messages enable row level security;

create policy "processed_messages_select_mesma_igreja"
on public.processed_messages
for select
to authenticated
using (igreja_id = (select public.current_igreja_id()));

create policy "processed_messages_insert_mesma_igreja"
on public.processed_messages
for insert
to authenticated
with check (igreja_id = (select public.current_igreja_id()));

-- Conceder permissões de acesso
grant select, insert on public.processed_messages to authenticated;
