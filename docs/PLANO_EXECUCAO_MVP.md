# Plano de Execucao do MVP - PastorAI

## Objetivo do Plano

Este documento orienta a construcao completa do MVP definido em `docs/PRD_MVP.md`.

O objetivo e transformar o PRD em uma sequencia profissional de tarefas, sempre explicando:

- O que deve ser feito.
- Por que isso e necessario.
- Como executar.
- Qual entrega deve existir ao final.
- Qual criterio confirma que a etapa foi concluida.

## Estado Atual do Projeto

## Ja concluido

- Repositorio Git inicializado e conectado ao GitHub.
- Estrutura base criada com `docs`, `backend`, `frontend` e `supabase`.
- Frontend iniciado com Next.js, TypeScript, Tailwind e ESLint.
- Supabase CLI instalado localmente no projeto.
- Projeto Supabase remoto linkado.
- Migration inicial aplicada no Supabase remoto.
- Schema inicial criado para `igrejas`, `membros`, `celulas` e `relatorios_celula`.
- RLS ativado nas tabelas de tenant: `membros`, `celulas`, `relatorios_celula`.

## Pendencias tecnicas imediatas

- Limpar e padronizar `backend/.env`.
- Consolidar a pasta oficial de migrations para evitar duplicidade entre `backend/database/migrations` e `supabase/migrations`.
- Criar seed controlada de desenvolvimento.
- Validar RLS com dados reais de teste.
- Estruturar backend FastAPI de forma modular.
- Implementar clientes Supabase, Evolution API e LangGraph.
- Construir dashboard funcional.

## Principios de Execucao

- Toda regra de negocio nasce primeiro em `docs/`.
- Toda mudanca de banco deve virar migration em `supabase/migrations`.
- O backend nao deve acessar dados sem `igreja_id`.
- O agente de WhatsApp nao pode deletar dados.
- Idempotencia e obrigatoria nos webhooks.
- O dashboard e o unico caminho para alteracoes administrativas.
- Nenhuma etapa e considerada pronta sem criterio de aceite verificavel.

## Fase 0 - Higiene do Projeto e Padronizacao

## Tarefa 0.1 - Limpar variaveis de ambiente

**O que fazer:** Padronizar `backend/.env` e criar um `backend/.env.example` sem segredos.

**Por que:** Evita confusao entre chave publishable, service role, senha de banco e token do CLI.

**Como fazer:**

- Remover linhas soltas sem nome de variavel.
- Renomear `SUPABASE_SERVICE_ROLE` para `SUPABASE_SERVICE_ROLE_KEY`.
- Manter `SUPABASE_ACCESS_TOKEN`, `SUPABASE_PROJECT_REF` e `SUPABASE_DB_PASSWORD` apenas para operacoes locais do CLI.
- Criar `backend/.env.example` com nomes de variaveis e valores vazios.

**Entregaveis:**

- `backend/.env` limpo.
- `backend/.env.example`.

**Criterio de aceite:**

- Nao existe linha sem `NOME=valor`.
- `.env` continua ignorado pelo Git.
- `.env.example` pode ser versionado sem segredo.

## Tarefa 0.2 - Padronizar migrations

**O que fazer:** Definir `supabase/migrations` como pasta oficial de migrations.

**Por que:** O Supabase CLI usa `supabase/migrations` por padrao. Manter migrations duplicadas aumenta risco de divergencia.

**Como fazer:**

- Manter a migration aplicada em `supabase/migrations`.
- Usar `backend/database` para codigo de acesso ao banco, repositorios, queries e documentacao tecnica do backend.
- Decidir se os arquivos antigos em `backend/database/migrations` viram referencias historicas ou serao removidos antes do primeiro commit.

**Entregaveis:**

- Convencao documentada no README.
- Uma unica fonte oficial de migrations.

**Criterio de aceite:**

- `npx supabase migration list` mostra historico local e remoto sincronizado.
- Novas migrations sempre nascem com `npx supabase migration new <nome>`.

## Tarefa 0.3 - Primeiro commit de fundacao

**O que fazer:** Commitar a base inicial do projeto.

**Por que:** Cria um ponto de restauracao antes de implementar regras de negocio.

**Como fazer:**

- Revisar `git status`.
- Garantir que segredos nao estao versionados.
- Commitar estrutura, docs, frontend, migrations e configuracoes.

**Entregaveis:**

- Commit inicial no Git.
- Push para `origin`.

**Criterio de aceite:**

- GitHub contem a fundacao do projeto sem arquivos secretos.

## Fase 1 - Validacao do Banco Multitenant

## Tarefa 1.1 - Criar seed de desenvolvimento

**O que fazer:** Criar dados minimos para testar o MVP.

**Por que:** O dashboard, os agentes e o webhook precisam de dados previsiveis para desenvolvimento.

**Como fazer:**

- Criar uma igreja de teste.
- Criar um pastor/admin.
- Criar um lider.
- Criar uma celula.
- Criar um relatorio de celula.
- Usar UUIDs conhecidos para facilitar testes.

**Entregaveis:**

- `supabase/seed.sql`.
- Documentacao curta em `docs/dados_teste.md`.

**Criterio de aceite:**

- O seed roda localmente ou remotamente sem duplicar dados.
- As tabelas principais possuem pelo menos um registro relacionado.

## Tarefa 1.2 - Validar RLS por tenant

**O que fazer:** Testar se uma igreja nao acessa dados de outra igreja.

**Por que:** Isolamento de tenant e requisito central do PRD.

**Como fazer:**

- Criar dois tenants de teste.
- Simular JWT com `app_metadata.igreja_id`.
- Executar `SELECT`, `INSERT`, `UPDATE` e `DELETE` com contextos diferentes.
- Confirmar que linhas de outro `igreja_id` nao aparecem.

**Entregaveis:**

- `docs/testes_rls.md`.
- Scripts SQL auxiliares em `supabase/tests` ou `backend/database/tests`.

**Criterio de aceite:**

- Select retorna apenas dados do tenant atual.
- Insert falha quando `igreja_id` nao bate com o contexto.
- Update e delete nao afetam linhas de outro tenant.

## Tarefa 1.3 - Ajustar permissoes do agente WhatsApp

**O que fazer:** Definir permissao operacional do agente de WhatsApp.

**Por que:** O PRD proibe a IA do WhatsApp de deletar registros.

**Como fazer:**

- Definir se o agente usara role propria, service role no backend com regras aplicacionais, ou RPCs seguras.
- Criar funcoes controladas para inserir visitantes e relatorios.
- Evitar expor `DELETE` para operacoes automatizadas.

**Entregaveis:**

- Documento `docs/regras_agente_whatsapp.md`.
- Migration futura se forem criadas roles ou RPCs.

**Criterio de aceite:**

- O fluxo automatizado consegue ler e inserir.
- O fluxo automatizado nao possui caminho de exclusao.

## Fase 2 - Backend FastAPI Base

## Tarefa 2.1 - Modularizar backend

**O que fazer:** Organizar FastAPI em modulos claros.

**Por que:** O backend vai crescer com webhooks, agentes, banco e integracoes externas.

**Como fazer:**

- Separar `main.py`, `settings.py`, `dependencies.py`, routers e services.
- Criar namespaces: `api`, `agents`, `database`, `integrations`, `schemas`.
- Configurar carregamento de variaveis com `python-dotenv` ou Pydantic Settings.

**Entregaveis:**

- Estrutura modular em `backend/`.
- Endpoint `/health`.

**Criterio de aceite:**

- Backend sobe localmente com `uvicorn`.
- `/health` responde com status ok.

## Tarefa 2.2 - Cliente Supabase no backend

**O que fazer:** Criar camada de acesso ao Supabase.

**Por que:** Rotas e agentes nao devem espalhar acesso direto ao banco.

**Como fazer:**

- Criar cliente Supabase server-side.
- Centralizar URL, anon key e service role key em settings.
- Criar funcoes/repositories para `membros`, `celulas` e `relatorios_celula`.
- Garantir que toda funcao receba `igreja_id`.

**Entregaveis:**

- `backend/database/client.py`.
- Repositories por entidade.

**Criterio de aceite:**

- Uma chamada backend consegue buscar membros de uma igreja.
- Nenhuma funcao de repository funciona sem `igreja_id`.

## Tarefa 2.3 - Contratos Pydantic

**O que fazer:** Definir schemas de entrada e saida.

**Por que:** Webhooks e agentes precisam de contratos previsiveis.

**Como fazer:**

- Criar modelos para mensagem recebida, visitante, relatorio de celula e resposta do agente.
- Validar telefone, texto vazio, UUID e dados numericos.

**Entregaveis:**

- `backend/schemas/`.

**Criterio de aceite:**

- Payloads invalidos retornam erro claro.
- Payloads validos passam para a camada de servico.

## Fase 3 - Integracao Evolution API

## Tarefa 3.1 - Documentar contrato da Evolution API

**O que fazer:** Criar documento com payloads reais da Evolution.

**Por que:** O webhook precisa refletir o payload verdadeiro, nao um exemplo generico.

**Como fazer:**

- Capturar um payload real de mensagem recebida.
- Documentar campos: instancia, telefone, texto, message id, timestamp e tipo de evento.
- Definir como o `igreja_id` sera resolvido: header, instancia, numero conectado ou tabela de configuracao.

**Entregaveis:**

- `docs/evolution_api.md`.

**Criterio de aceite:**

- O backend sabe extrair remetente, texto, id do evento e instancia.

## Tarefa 3.2 - Webhook idempotente

**O que fazer:** Implementar endpoint de webhook que ignora duplicatas.

**Por que:** O PRD exige idempotencia para evitar duplicacao de dados.

**Como fazer:**

- Criar tabela ou mecanismo para registrar `message_id`/`event_id`.
- Antes de processar, verificar se o evento ja foi recebido.
- Salvar status de processamento.
- Retornar sucesso para eventos duplicados sem reprocessar.

**Entregaveis:**

- Endpoint `POST /webhooks/evolution`.
- Migration para tabela de eventos, se necessaria.

**Criterio de aceite:**

- O mesmo payload enviado duas vezes gera apenas um processamento real.

## Tarefa 3.3 - Cliente de envio WhatsApp

**O que fazer:** Criar integracao para responder mensagens via Evolution API.

**Por que:** O agente precisa conversar com visitante e lider.

**Como fazer:**

- Configurar base URL e API key da Evolution.
- Criar funcao `send_message(instance_id, phone, text)`.
- Tratar falhas de rede e resposta invalida.

**Entregaveis:**

- `backend/integrations/evolution.py`.

**Criterio de aceite:**

- Backend consegue enviar uma mensagem de teste para numero configurado.

## Fase 4 - LangGraph e Agentes

## Tarefa 4.1 - Definir arquitetura dos agentes

**O que fazer:** Documentar grafo inicial do LangGraph.

**Por que:** A IA precisa de fluxo previsivel e testavel, nao respostas soltas.

**Como fazer:**

- Criar `docs/arquitetura_agentes.md`.
- Definir estados do grafo: entrada, identificacao, roteamento, fluxo visitante, fluxo lider, resposta.
- Definir ferramentas permitidas para cada no.

**Entregaveis:**

- Documento de arquitetura dos agentes.

**Criterio de aceite:**

- Cada no tem responsabilidade clara.
- Nenhum no possui permissao de deletar dados.

## Tarefa 4.2 - Agente roteador

**O que fazer:** Implementar agente que classifica o remetente.

**Por que:** O sistema precisa decidir se a mensagem e de membro, visitante ou lider.

**Como fazer:**

- Buscar telefone em `membros`.
- Se nao existir, classificar como visitante.
- Se existir como `lider` ou `pastor`, permitir fluxo de relatorio.
- Se existir como `membro`, responder conforme regras basicas do MVP.

**Entregaveis:**

- `backend/agents/router.py`.
- Testes unitarios do roteamento.

**Criterio de aceite:**

- Telefone desconhecido cai no fluxo visitante.
- Lider cadastrado cai no fluxo de relatorio.

## Tarefa 4.3 - Fluxo de visitante

**O que fazer:** Coletar nome, bairro e permissao de acompanhamento.

**Por que:** Esse fluxo resolve perda de visitantes sem follow-up.

**Como fazer:**

- Implementar estado conversacional simples.
- Perguntar dados faltantes.
- Salvar visitante como `tipo_vinculo = visitante`.
- Marcar `status_consolidacao = pendente`.

**Entregaveis:**

- `backend/agents/visitor_flow.py`.
- Persistencia do visitante.

**Criterio de aceite:**

- Um visitante novo e salvo com telefone, nome e bairro.
- Conversa incompleta nao cria registro duplicado.

## Tarefa 4.4 - Fluxo de relatorio de celula

**O que fazer:** Coletar relatorio curto do lider.

**Por que:** Esse fluxo substitui cobranca manual e alimenta o dashboard.

**Como fazer:**

- Identificar celula do lider.
- Perguntar presentes, visitantes, decisoes de fe e observacoes.
- Validar numeros.
- Salvar em `relatorios_celula`.

**Entregaveis:**

- `backend/agents/cell_report_flow.py`.

**Criterio de aceite:**

- Lider consegue enviar relatorio completo pelo WhatsApp.
- Relatorio fica vinculado a `igreja_id` e `celula_id` corretos.

## Fase 5 - Dashboard Pastoral

## Tarefa 5.1 - Definir estilo visual

**O que fazer:** Completar `docs/estilo_ui.md`.

**Por que:** O dashboard precisa de consistencia antes de criar componentes.

**Como fazer:**

- Definir paleta, tipografia, espacamento e componentes base.
- Priorizar uma interface operacional, clara e pastoral.
- Definir estados vazios, loading e erro.

**Entregaveis:**

- `docs/estilo_ui.md` completo.

**Criterio de aceite:**

- Frontend tem direcao visual suficiente para implementacao.

## Tarefa 5.2 - Camada Supabase no frontend

**O que fazer:** Configurar cliente Supabase no Next.js.

**Por que:** O dashboard precisa ler dados do tenant autenticado.

**Como fazer:**

- Criar helpers em `frontend/src/lib/supabase`.
- Configurar variaveis `NEXT_PUBLIC_SUPABASE_URL` e `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
- Decidir estrategia de auth: Supabase Auth, login simples inicial ou acesso interno temporario.

**Entregaveis:**

- Cliente Supabase do frontend.
- `.env.example` do frontend.

**Criterio de aceite:**

- Frontend conecta ao Supabase sem expor service role.

## Tarefa 5.3 - Tela principal do dashboard

**O que fazer:** Criar dashboard com metricas e lista de acoes.

**Por que:** Esse e o pilar C do PRD.

**Como fazer:**

- Top bar com total de membros ativos, relatorios da semana e visitantes recentes.
- Lista de alertas.
- Secoes para celulas, visitantes e relatorios recentes.

**Entregaveis:**

- Pagina principal em Next.js.
- Componentes reutilizaveis.

**Criterio de aceite:**

- Pastor consegue ver os indicadores principais em uma tela.

## Tarefa 5.4 - Alertas pastorais

**O que fazer:** Implementar alertas basicos da IA ou regras deterministicas.

**Por que:** O PRD exige lista de acao, nao apenas graficos.

**Como fazer:**

- Alerta para celula sem relatorio na semana.
- Alerta para visitantes pendentes de follow-up.
- Alerta para relatorio com observacoes relevantes.

**Entregaveis:**

- Query ou endpoint de alertas.
- Componente visual de lista de acoes.

**Criterio de aceite:**

- Alertas aparecem quando ha dados pendentes.

## Fase 6 - Autenticacao e Controle de Acesso

## Tarefa 6.1 - Definir usuarios administrativos

**O que fazer:** Definir como pastor/admin acessa o dashboard.

**Por que:** Alteracoes e exclusoes so podem ocorrer no dashboard por usuario autorizado.

**Como fazer:**

- Mapear usuario Supabase Auth para `igreja_id`.
- Guardar `igreja_id` em `app_metadata`.
- Definir papeis: `pastor`, `admin`, `lider`.

**Entregaveis:**

- `docs/regras_auth.md`.
- Migration para perfis, se necessaria.

**Criterio de aceite:**

- Usuario autenticado recebe contexto de tenant correto.

## Tarefa 6.2 - Proteger rotas do dashboard

**O que fazer:** Restringir acesso a telas e operacoes.

**Por que:** Sem auth, o dashboard nao pode operar dados reais.

**Como fazer:**

- Implementar login.
- Proteger rotas.
- Garantir que queries passam por RLS.

**Entregaveis:**

- Fluxo de login.
- Middleware ou guards de rota.

**Criterio de aceite:**

- Usuario sem sessao nao acessa dashboard.
- Usuario de uma igreja nao ve dados de outra.

## Fase 7 - Testes e Qualidade

## Tarefa 7.1 - Testes do banco

**O que fazer:** Validar schema, constraints e RLS.

**Por que:** Bugs de tenant sao criticos.

**Como fazer:**

- Testar unique de telefone por igreja.
- Testar FKs compostas.
- Testar constraints numericas.
- Testar politicas RLS.

**Entregaveis:**

- Scripts de teste ou checklist executavel.

**Criterio de aceite:**

- Falhas esperadas realmente falham.
- Operacoes validas realmente passam.

## Tarefa 7.2 - Testes do backend

**O que fazer:** Cobrir webhook, roteador e fluxos principais.

**Por que:** Webhook e agente sao a parte mais sensivel do MVP.

**Como fazer:**

- Usar pytest.
- Mockar Evolution API e Supabase quando necessario.
- Testar idempotencia.
- Testar visitante novo e relatorio de lider.

**Entregaveis:**

- Suite de testes backend.

**Criterio de aceite:**

- Testes rodam em ambiente local.
- Regressao em idempotencia quebra o teste.

## Tarefa 7.3 - Testes do frontend

**O que fazer:** Verificar dashboard em desktop e mobile.

**Por que:** O pastor precisa conseguir usar o painel sem friccao.

**Como fazer:**

- Rodar lint e build.
- Usar Playwright ou verificacao manual guiada.
- Testar empty, loading, erro e dados preenchidos.

**Entregaveis:**

- Checklist de QA.
- Ajustes de responsividade.

**Criterio de aceite:**

- `npm run lint` passa.
- `npm run build` passa.
- Dashboard nao quebra em mobile.

## Fase 8 - Deploy e Infraestrutura

## Tarefa 8.1 - Deploy do backend

**O que fazer:** Publicar FastAPI em ambiente acessivel pela Evolution API.

**Por que:** Webhook do WhatsApp precisa de URL publica.

**Como fazer:**

- Escolher ambiente: VPS Hostinger, container Docker ou outro.
- Configurar variaveis de ambiente.
- Expor HTTPS.
- Configurar healthcheck.

**Entregaveis:**

- URL publica do backend.
- Documentacao de deploy.

**Criterio de aceite:**

- `/health` responde publicamente.

## Tarefa 8.2 - Instalar e configurar Evolution API na VPS Hostinger

**O que fazer:** Subir Evolution API e conectar instancia WhatsApp.

**Por que:** O WhatsApp e a interface principal do usuario no MVP.

**Como fazer:**

- Criar documento `docs/deploy_evolution_hostinger.md`.
- Configurar Docker/compose na VPS.
- Configurar dominio/subdominio e HTTPS.
- Criar instancia e API key.
- Apontar webhook para backend.

**Entregaveis:**

- Evolution API operando.
- Instancia WhatsApp conectada.

**Criterio de aceite:**

- Mensagem enviada para o numero conectado chega no webhook do backend.

## Tarefa 8.3 - Deploy do frontend

**O que fazer:** Publicar dashboard Next.js.

**Por que:** Pastor/admin precisa acessar o painel via navegador.

**Como fazer:**

- Escolher plataforma: Vercel, VPS ou Hostinger.
- Configurar variaveis publicas do Supabase.
- Rodar build de producao.

**Entregaveis:**

- URL publica do dashboard.

**Criterio de aceite:**

- Dashboard acessivel e conectado ao Supabase.

## Fase 9 - Validacao do MVP com Igreja Piloto

## Tarefa 9.1 - Roteiro de teste ponta a ponta

**O que fazer:** Criar roteiro operacional para validar o MVP.

**Por que:** O MVP precisa provar o fluxo real, nao apenas partes isoladas.

**Como fazer:**

- Cadastrar igreja piloto.
- Cadastrar pastor.
- Cadastrar lider e celula.
- Enviar mensagem como visitante.
- Enviar relatorio como lider.
- Conferir dashboard.
- Conferir alertas.

**Entregaveis:**

- `docs/roteiro_teste_piloto.md`.

**Criterio de aceite:**

- Um visitante novo aparece no dashboard.
- Um relatorio enviado por WhatsApp aparece no dashboard.
- Alertas fazem sentido para o pastor.

## Tarefa 9.2 - Ajustes apos piloto

**O que fazer:** Registrar problemas e melhorias antes da v1.

**Por que:** A primeira igreja vai revelar friccoes reais.

**Como fazer:**

- Criar lista de feedback.
- Classificar bugs, ajustes de UX e ideias v2.
- Corrigir apenas o que bloqueia o MVP.
- Mover ideias fora do escopo para geladeira v2.

**Entregaveis:**

- `docs/feedback_piloto.md`.
- Backlog v2 separado.

**Criterio de aceite:**

- MVP atende os tres pilares do PRD sem bloqueios criticos.

## Backlog de Implementacao Sugerido

## Sprint 1 - Fundacao segura

- Limpar `.env`.
- Padronizar migrations.
- Criar seed.
- Validar RLS.
- Fazer primeiro commit e push.

## Sprint 2 - Backend operacional

- Modularizar FastAPI.
- Criar settings e cliente Supabase.
- Criar schemas Pydantic.
- Implementar webhook idempotente.
- Criar cliente Evolution API.

## Sprint 3 - Agentes MVP

- Documentar arquitetura LangGraph.
- Implementar roteador.
- Implementar fluxo visitante.
- Implementar fluxo relatorio de celula.
- Testar conversa ponta a ponta com payload simulado.

## Sprint 4 - Dashboard MVP

- Completar guia de UI.
- Configurar Supabase no Next.js.
- Criar dashboard principal.
- Criar metricas.
- Criar lista de alertas.

## Sprint 5 - Deploy e piloto

- Deploy backend.
- Instalar Evolution API na VPS Hostinger.
- Conectar webhook real.
- Deploy frontend.
- Rodar roteiro de teste com igreja piloto.

## Definition of Done do MVP

O MVP sera considerado contemplado quando:

- O banco Supabase estiver com tabelas, relacionamentos, RLS e seed de teste.
- Uma mensagem real do WhatsApp chegar no backend via Evolution API.
- Um visitante novo puder ser cadastrado pelo fluxo conversacional.
- Um lider puder enviar relatorio de celula pelo WhatsApp.
- O dashboard mostrar membros ativos, relatorios da semana e visitantes recentes.
- O dashboard mostrar alertas pastorais basicos.
- Dados de uma igreja nao forem acessiveis por outra igreja.
- Webhooks duplicados nao duplicarem dados.
- A IA do WhatsApp nao tiver caminho de exclusao de dados.
- Backend e frontend estiverem publicados em URLs acessiveis.

## Ordem Recomendada para o Proximo Trabalho

1. Limpar `backend/.env` e criar `.env.example`.
2. Resolver duplicidade de migrations.
3. Criar seed de desenvolvimento.
4. Validar RLS no Supabase remoto.
5. Modularizar backend FastAPI.
6. Implementar webhook idempotente.
7. Documentar payload real da Evolution API.
8. Implementar LangGraph.
9. Construir dashboard.
10. Publicar backend, Evolution API e frontend.
