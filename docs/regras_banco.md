# Arquitetura de Banco de Dados - PastorAI

## Visao Geral

O sistema utiliza arquitetura SaaS multitenant com um unico banco PostgreSQL no Supabase. O isolamento de dados entre igrejas e garantido por Row Level Security. Nenhuma query de dados de tenant deve ser executada sem um `igreja_id` valido no contexto.

## Contexto de Tenant

As politicas RLS usam o valor `igreja_id` vindo de `auth.jwt() -> 'app_metadata' ->> 'igreja_id'`.

Esse valor deve ser gravado em `raw_app_meta_data`, nao em `raw_user_meta_data`, porque metadata de usuario pode ser editada pelo proprio usuario e nao deve ser usada para autorizacao.

## Tabelas do MVP

## 1. `igrejas`

Tabela raiz do tenant.

- `id`: UUID primary key.
- `nome_fantasia`: nome publico da igreja.
- `cnpj`: documento opcional.
- `ativo`: boolean com default `true`.
- `created_at`: timestamp de criacao.

## 2. `membros`

Armazena membros, visitantes, lideres e pastores.

- `id`: UUID primary key.
- `igreja_id`: UUID obrigatorio, foreign key para `igrejas.id`.
- `nome_completo`: nome da pessoa.
- `telefone`: telefone com DDI e DDD.
- `tipo_vinculo`: enum `membro`, `visitante`, `lider`, `pastor`.
- `status_consolidacao`: enum `pendente`, `em_andamento`, `concluido`, `n/a`.
- `bairro`: bairro opcional.
- `created_at`: timestamp de criacao.

Regras:

- `telefone` deve ser unico por `igreja_id`.
- O registro sempre pertence a uma unica igreja.

## 3. `celulas`

Representa grupos pequenos da igreja.

- `id`: UUID primary key.
- `igreja_id`: UUID obrigatorio, foreign key para `igrejas.id`.
- `nome`: nome da celula.
- `lider_id`: UUID opcional, foreign key para `membros.id`.
- `dia_reuniao`: texto livre para o dia da reuniao.
- `created_at`: timestamp de criacao.

Regras:

- `lider_id`, quando preenchido, deve apontar para um membro da mesma `igreja_id`.

## 4. `relatorios_celula`

Armazena metricas coletadas apos reunioes de celula.

- `id`: UUID primary key.
- `igreja_id`: UUID obrigatorio, foreign key para `igrejas.id`.
- `celula_id`: UUID obrigatorio, foreign key para `celulas.id`.
- `data_reuniao`: data da reuniao.
- `presentes`: total de presentes.
- `visitantes`: total de visitantes.
- `decisoes_fe`: total de decisoes de fe.
- `observacoes`: texto livre.
- `created_at`: timestamp de criacao.

Regras:

- `celula_id` deve apontar para uma celula da mesma `igreja_id`.
- Campos numericos nao podem ser negativos.

## RLS

- RLS fica habilitado em `membros`, `celulas` e `relatorios_celula`.
- A tabela `igrejas` fica sem RLS nesta migration inicial, pois tera politicas administrativas proprias depois.
- As operacoes `SELECT`, `INSERT`, `UPDATE` e `DELETE` nas tabelas com dados de tenant so sao permitidas quando o `igreja_id` da linha bate com o `igreja_id` do contexto autenticado.
- Acesso anonimo nao deve receber grants para tabelas de tenant.
