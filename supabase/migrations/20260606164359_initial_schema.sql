-- PastorAI - Initial Supabase schema
-- Contexto de tenant esperado no JWT:
-- auth.jwt() -> 'app_metadata' ->> 'igreja_id'

create schema if not exists extensions;
create extension if not exists pgcrypto with schema extensions;

do $$
begin
  create type public.tipo_vinculo_membro as enum (
    'membro',
    'visitante',
    'lider',
    'pastor'
  );
exception
  when duplicate_object then null;
end $$;

do $$
begin
  create type public.status_consolidacao_membro as enum (
    'pendente',
    'em_andamento',
    'concluido',
    'n/a'
  );
exception
  when duplicate_object then null;
end $$;

create or replace function public.current_igreja_id()
returns uuid
language sql
stable
as $$
  with tenant_context as (
    select auth.jwt() -> 'app_metadata' ->> 'igreja_id' as igreja_id
  )
  select
    case
      when igreja_id ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[1-5][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'
        then igreja_id::uuid
      else null
    end
  from tenant_context;
$$;

comment on function public.current_igreja_id()
is 'Retorna o igreja_id do app_metadata do JWT autenticado para uso nas politicas RLS.';

revoke all on function public.current_igreja_id() from public;
grant execute on function public.current_igreja_id() to authenticated, service_role;

create table if not exists public.igrejas (
  id uuid primary key default gen_random_uuid(),
  nome_fantasia text not null check (length(trim(nome_fantasia)) > 0),
  cnpj text,
  ativo boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.membros (
  id uuid primary key default gen_random_uuid(),
  igreja_id uuid not null references public.igrejas(id) on delete cascade,
  nome_completo text not null check (length(trim(nome_completo)) > 0),
  telefone text not null check (length(trim(telefone)) > 0),
  tipo_vinculo public.tipo_vinculo_membro not null default 'visitante',
  status_consolidacao public.status_consolidacao_membro not null default 'pendente',
  bairro text,
  created_at timestamptz not null default now(),
  constraint membros_igreja_telefone_unique unique (igreja_id, telefone),
  constraint membros_id_igreja_unique unique (id, igreja_id)
);

create table if not exists public.celulas (
  id uuid primary key default gen_random_uuid(),
  igreja_id uuid not null references public.igrejas(id) on delete cascade,
  nome text not null check (length(trim(nome)) > 0),
  lider_id uuid,
  dia_reuniao text,
  created_at timestamptz not null default now(),
  constraint celulas_id_igreja_unique unique (id, igreja_id),
  constraint celulas_lider_mesma_igreja_fk
    foreign key (lider_id, igreja_id)
    references public.membros(id, igreja_id)
);

create table if not exists public.relatorios_celula (
  id uuid primary key default gen_random_uuid(),
  igreja_id uuid not null references public.igrejas(id) on delete cascade,
  celula_id uuid not null,
  data_reuniao date not null,
  presentes integer not null default 0 check (presentes >= 0),
  visitantes integer not null default 0 check (visitantes >= 0),
  decisoes_fe integer not null default 0 check (decisoes_fe >= 0),
  observacoes text,
  created_at timestamptz not null default now(),
  constraint relatorios_celula_celula_mesma_igreja_fk
    foreign key (celula_id, igreja_id)
    references public.celulas(id, igreja_id)
);

create index if not exists membros_igreja_id_idx
  on public.membros (igreja_id);

create index if not exists membros_igreja_tipo_vinculo_idx
  on public.membros (igreja_id, tipo_vinculo);

create index if not exists celulas_igreja_id_idx
  on public.celulas (igreja_id);

create index if not exists celulas_lider_id_idx
  on public.celulas (lider_id);

create index if not exists relatorios_celula_igreja_id_idx
  on public.relatorios_celula (igreja_id);

create index if not exists relatorios_celula_celula_id_idx
  on public.relatorios_celula (celula_id);

create index if not exists relatorios_celula_igreja_data_idx
  on public.relatorios_celula (igreja_id, data_reuniao desc);

grant usage on schema public to authenticated;
grant select, insert, update, delete on public.membros to authenticated;
grant select, insert, update, delete on public.celulas to authenticated;
grant select, insert, update, delete on public.relatorios_celula to authenticated;

alter table public.membros enable row level security;
alter table public.celulas enable row level security;
alter table public.relatorios_celula enable row level security;

create policy "membros_select_mesma_igreja"
on public.membros
for select
to authenticated
using (igreja_id = (select public.current_igreja_id()));

create policy "membros_insert_mesma_igreja"
on public.membros
for insert
to authenticated
with check (igreja_id = (select public.current_igreja_id()));

create policy "membros_update_mesma_igreja"
on public.membros
for update
to authenticated
using (igreja_id = (select public.current_igreja_id()))
with check (igreja_id = (select public.current_igreja_id()));

create policy "membros_delete_mesma_igreja"
on public.membros
for delete
to authenticated
using (igreja_id = (select public.current_igreja_id()));

create policy "celulas_select_mesma_igreja"
on public.celulas
for select
to authenticated
using (igreja_id = (select public.current_igreja_id()));

create policy "celulas_insert_mesma_igreja"
on public.celulas
for insert
to authenticated
with check (igreja_id = (select public.current_igreja_id()));

create policy "celulas_update_mesma_igreja"
on public.celulas
for update
to authenticated
using (igreja_id = (select public.current_igreja_id()))
with check (igreja_id = (select public.current_igreja_id()));

create policy "celulas_delete_mesma_igreja"
on public.celulas
for delete
to authenticated
using (igreja_id = (select public.current_igreja_id()));

create policy "relatorios_celula_select_mesma_igreja"
on public.relatorios_celula
for select
to authenticated
using (igreja_id = (select public.current_igreja_id()));

create policy "relatorios_celula_insert_mesma_igreja"
on public.relatorios_celula
for insert
to authenticated
with check (igreja_id = (select public.current_igreja_id()));

create policy "relatorios_celula_update_mesma_igreja"
on public.relatorios_celula
for update
to authenticated
using (igreja_id = (select public.current_igreja_id()))
with check (igreja_id = (select public.current_igreja_id()));

create policy "relatorios_celula_delete_mesma_igreja"
on public.relatorios_celula
for delete
to authenticated
using (igreja_id = (select public.current_igreja_id()));
