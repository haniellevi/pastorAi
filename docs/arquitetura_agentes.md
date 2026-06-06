# Arquitetura dos Agentes LangGraph - PastorAI

O **Pilar B: Automação via WhatsApp** do PastorAI é orquestrado de forma profissional usando o **LangGraph** (da LangChain). Isso permite criar um agente conversacional baseado em grafos de estado estruturados, ideal para guiar entrevistas de relatórios e coletas de dados de visitantes sem perder o contexto.

Este documento documenta o design do grafo, controle de estados e persistência das conversas.

---

## 1. O Grafo de Estados (StateGraph)

O fluxo conversacional é modelado como um Grafo de Estados direcionado:

```text
                  [Início: Mensagem Recebida]
                               │
                        ▼──────────────▼
                        │ Node: Router │
                        ▲──────────────▲
                               │
            ┌──────────────────┼──────────────────┐
            ▼                  ▼                  ▼
    (Telefone Inexistente) (Líder / Pastor)    (Membro Normal)
            │                  │                  │
   ▼────────▼────────▼   ▼─────▼─────▼   ▼────────▼────────▼
   │ Node: Visitor   │   │ Node: Lider │   │ Node: Member    │
   │ Flow            │   │ Report Flow │   │ Response        │
   ▲────────▲────────▲   ▲─────▲─────▲   ▲────────▲────────▲
            │                  │                  │
            └──────────────────┼──────────────────┘
                               │
                               ▼
                        [Fim do Fluxo]
```

---

## 2. Persistência de Estado (Conversational Memory)

Como o WhatsApp é um meio assíncrono e sem estado, usamos o **Thread ID** do LangGraph mapeado para o **Telefone do Remetente** (ex: `thread_id = "+5511999990002"`).

Isso nos permite:
1.  Saber exatamente em qual pergunta da entrevista o líder ou visitante parou.
2.  Recuperar as respostas parciais dadas até o momento.
3.  Manter o fluxo ativo por horas sem expirar de forma abrupta.

---

## 3. Estrutura dos Nós (Nodes)

### Nó 1: Router (Roteador)
*   **Ação:** Consulta o `MembrosRepository` filtrando por `telefone` e `igreja_id`.
*   **Transição Condicional:**
    *   Se não cadastrado ➔ Redireciona para o `Visitor Flow`.
    *   Se `tipo_vinculo` for `lider` ou `pastor` ➔ Redireciona para `Lider Report Flow`.
    *   Se `tipo_vinculo` for `membro` ou `visitante` já consolidado ➔ Redireciona para `Member Response` (resposta amigável padrão).

### Nó 2: Visitor Flow (Fluxo do Visitante)
*   **Objetivo:** Coletar Nome e Bairro para o primeiro cadastro de visitante.
*   **Estados de Passos:**
    1.  `PERGUNTAR_NOME`: Solicita o nome completo.
    2.  `PERGUNTAR_BAIRRO`: Solicita o bairro onde mora.
    3.  `FINALIZAR`: Insere os dados usando `MembrosRepository.upsert_visitante()` e envia mensagem de boas-vindas.

### Nó 3: Lider Report Flow (Fluxo de Relatório de Célula)
*   **Objetivo:** Coletar o relatório semanal do líder de célula.
*   **Estados de Passos:**
    1.  `SELECIONAR_CELULA`: Se o líder tiver mais de uma célula, pede para escolher. Se tiver apenas uma, seleciona automaticamente.
    2.  `PERGUNTAR_PRESENTES`: Pergunta quantos membros estavam presentes.
    3.  `PERGUNTAR_VISITANTES`: Pergunta se houve visitantes e quantos.
    4.  `PERGUNTAR_DECISOES`: Pergunta se houve decisões de fé (conversões).
    5.  `PERGUNTAR_OBSERVACOES`: Pede um breve resumo/oração/observação.
    6.  `FINALIZAR`: Insere o relatório no banco via `RelatoriosRepository.create()`, enviando uma mensagem de agradecimento.

---

## 4. Segurança Integrada nas Ferramentas

Nenhum nó tem permissão para remover dados do banco de dados. Os repositórios injetados no grafo apenas realizam `select`, `insert` e `update` estritos de dados do próprio tenant (`igreja_id`).
