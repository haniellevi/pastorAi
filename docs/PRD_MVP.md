# PRD MVP v1.0 - PastorAI / Church OS

## Visao Geral do Produto

**Nome do Projeto:** Church OS / PastorAI

**Objetivo:** Um sistema de gestao pastoral movido a IA, que centraliza a coleta de dados via WhatsApp e a visualizacao via dashboard web, automatizando a rotina da lideranca sem exigir a instalacao de novos aplicativos pelos membros.

**Modelo de Negocio:** SaaS B2B multitenant. Cada igreja e um `tenant_id` ou `igreja_id` isolado no mesmo banco de dados.

## 1. O Problema

Lideres e pastores gastam energia excessiva cobrando relatorios manuais de celulas, perdem o rastro de visitantes por falta de acompanhamento em tempo habil e nao possuem visao analitica centralizada da saude espiritual da congregacao.

## 2. Escopo do MVP

Para lancar a versao 1.0, testada na primeira igreja, o sistema tera apenas tres grandes pilares. Funcionalidades fora desta lista ficam na geladeira para a v2.0.

## Pilar A: Infraestrutura Multitenant

- Banco de dados PostgreSQL no Supabase configurado com Row Level Security.
- Tabelas obrigatorias iniciais: `igrejas`, `membros`, `celulas`, `relatorios_celula`.
- Toda requisicao deve obrigatoriamente conter o `igreja_id`.
- Os dados de uma igreja nao podem ser acessados por outra igreja.

## Pilar B: Automacao via WhatsApp

- Conexao via Evolution API.
- Agente Roteador: recebe a mensagem e identifica se o remetente e membro, visitante ou lider.
- Fluxo de Visitante: coleta nome, bairro e permissao de acompanhamento, salvando no banco.
- Fluxo de Relatorio de Celulas: identifica que o remetente e um lider e aplica uma entrevista estruturada curta para coletar presentes, visitantes e resumo da reuniao.

## Pilar C: Dashboard Pastoral Web

- Painel web construido em Next.js com layout modular.
- Metricas principais na top bar: total de membros ativos, relatorios entregues na semana e visitantes recentes.
- Lista de acao com alertas gerados pela IA, por exemplo:
- "A celula da Zona Sul nao enviou relatorio."
- "Temos 3 visitantes aguardando follow-up."

## 3. Requisitos Nao Funcionais

## Seguranca

- A IA do WhatsApp esta proibida de deletar registros do banco de dados.
- O agente de WhatsApp deve ter acesso apenas para leitura e insercao.
- Alteracoes e exclusoes devem ocorrer apenas pelo dashboard, por usuarios Pastor/Admin.

## Idempotencia

- O sistema de webhooks deve ignorar requisicoes duplicadas da Evolution API.
- Eventos recebidos mais de uma vez nao podem duplicar membros, visitantes ou relatorios no banco.

## Organizacao do Processo

- Toda regra de negocio deve ser registrada primeiro em `/docs`.
- Antes de implementar banco de dados, criar ou atualizar `docs/regras_banco.md`.
- Antes de implementar UI, criar ou atualizar `docs/estilo_ui.md`.
- O backend deve ler as regras documentadas antes de criar agentes, webhooks ou scripts SQL.
- O frontend deve seguir as regras de UI documentadas antes de criar telas.
