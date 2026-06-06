# PastorAI

PastorAI e um SaaS multitenant para igrejas, com automacao pastoral via WhatsApp, agentes de IA e dashboard web.

## Arquitetura

- **Backend:** Python com FastAPI para APIs e webhooks, LangGraph para orquestracao dos agentes e cliente Supabase para persistencia.
- **Frontend:** Next.js com Tailwind CSS para o dashboard pastoral.
- **Database:** Supabase/PostgreSQL com Row Level Security para isolamento por igreja.

## Estrutura

```text
docs/
  PRD_MVP.md
  regras_banco.md
  estilo_ui.md
backend/
  api/
  agents/
  database/
  requirements.txt
frontend/
```

## Fluxo de trabalho

As regras do produto devem ser documentadas primeiro em `docs/`. Depois disso, os agentes de desenvolvimento devem ler os documentos relevantes e gerar codigo apenas nas pastas de backend, frontend ou database.

## Planejamento

O plano completo de execucao do MVP esta em `docs/PLANO_EXECUCAO_MVP.md`.

## Estudo Oficial

O resumo das documentacoes oficiais da stack e a politica de "modo estudo" estao em `docs/ESTUDO_DOCS_OFICIAIS.md`.

## Proximos passos

1. Definir o schema Supabase em `docs/regras_banco.md`.
2. Criar scripts SQL em `backend/database`.
3. Implementar webhooks da Evolution API em `backend/api`.
4. Implementar agentes LangGraph em `backend/agents`.
5. Construir o dashboard pastoral em `frontend`.
