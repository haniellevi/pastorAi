# Validação de Row Level Security (RLS) - PastorAI

O isolamento multitenant é a espinha dorsal de segurança do PastorAI. Garantimos que os dados de cada igreja (`igreja_id` ou `tenant_id`) fiquem completamente isolados no mesmo banco de dados PostgreSQL.

Este documento detalha o plano de teste, execução e validação das políticas de RLS criadas em `supabase/migrations/20260606164359_initial_schema.sql`.

---

## Estratégia de Isolamento

Usamos a função customizada `public.current_igreja_id()`, que extrai o ID da igreja do JWT da requisição autenticada do Supabase:
```sql
auth.jwt() -> 'app_metadata' ->> 'igreja_id'
```

Isso garante que:
1. O usuário final (pastor/líder) **não possa alterar** o seu próprio `igreja_id`, pois ele é mantido no `app_metadata` (gerenciado por administradores) e não no `user_metadata` (editável pelo usuário).
2. Todas as queries enviadas pelo frontend passam automaticamente pelas políticas RLS no nível do banco.

---

## Script de Validação Automatizada / Manual

Criamos o script `supabase/tests/rls_validation.sql` para simular transações de banco de dados fingindo ser diferentes igrejas.

### Como funciona a simulação de JWT no PostgreSQL:
Para simular que a requisição está vindo de um usuário autenticado com uma igreja específica dentro de uma sessão SQL padrão, executamos:
```sql
SELECT set_config(
  'request.jwt.claims',
  '{"app_metadata": {"igreja_id": "a0000000-0000-0000-0000-000000000001"}, "role": "authenticated"}',
  true
);
```

### Resultados Esperados da Execução:

#### 1. Sob o contexto do Tenant A (`a0000000-0000-0000-0000-000000000001`):
*   `SELECT FROM public.membros` retorna **apenas 4 membros** (Pastor Andre, Líder Lucas, Membro Marcos e Visitante Vinicius). Os membros do Tenant B não aparecem.
*   `INSERT` com `igreja_id = 'a0000000-0000-0000-0000-000000000001'` **funciona**.
*   `INSERT` com `igreja_id = 'b0000000-0000-0000-0000-000000000002'` **falha** com erro de RLS (bloqueado).
*   `UPDATE` no membro do Tenant B **não altera nenhuma linha** e não gera erro (comportamento padrão do PostgreSQL RLS: linhas invisíveis parecem não existir).

#### 2. Sob o contexto do Tenant B (`b0000000-0000-0000-0000-000000000002`):
*   `SELECT FROM public.membros` retorna **apenas membros da Igreja Esperança**.
*   `SELECT FROM public.celulas` retorna apenas a `Celula Ipanema Beach`.

---

## Como Rodar o Teste

Você pode copiar o conteúdo do script `supabase/tests/rls_validation.sql` e colá-lo no **SQL Editor** do seu painel do Supabase.

Como o script termina com `ROLLBACK;`, ele **não salvará** nenhum dos dados inseridos temporariamente no teste, mantendo seu banco de dados limpo e sem poluição.

### Resultado de sucesso esperado no console do Supabase:
```text
=== INICIANDO TESTE COMO TENANT A ===
igreja_id_detectada: a0000000-0000-0000-0000-000000000001
--- SELECT MEMBROS (Tenant A) --- (4 linhas retornadas)
--- INSERT MEMBRO (Tenant A) --- (1 linha inserida)
--- UPDATE MEMBRO (Tenant A) --- (1 linha alterada)
=== INICIANDO TESTE COMO TENANT B ===
igreja_id_detectada: b0000000-0000-0000-0000-000000000002
--- SELECT MEMBROS (Tenant B) --- (4 linhas retornadas)
=== TESTES DE RLS EXECUTADOS COM SUCESSO (Alteracoes revertidas via ROLLBACK) ===
```

Este teste garante o cumprimento estrito do **Pilar A: Infraestrutura Multitenant** do PRD do MVP!
