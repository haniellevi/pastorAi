# Regras de Segurança e Permissões do Agente WhatsApp - PastorAI

O **Pilar B: Automação via WhatsApp** e a segurança do banco exigem que o agente de inteligência artificial interaja de forma restrita e segura com o banco de dados Supabase.

Este documento define as regras operacionais, os limites de privilégios e a arquitetura de segurança para as interações automatizadas via WhatsApp.

---

## 1. Princípio de Privilégio Mínimo (No-Delete)

Conforme exigido nos Requisitos Não Funcionais do `docs/PRD_MVP.md`:
*   **A IA do WhatsApp está expressamente proibida de deletar registros.**
*   Qualquer ação de exclusão (`DELETE`) ou alteração administrativa profunda deve ocorrer **exclusivamente** através do Dashboard Pastoral Web por usuários com perfil `Pastor` ou `Admin`.

### Implementação de Segurança Física:
1.  **Limitação de Ferramentas (LangGraph Tools):** As ferramentas fornecidas aos agentes no LangGraph (ex: `upsert_visitor`, `insert_cell_report`, `search_member_by_phone`) não expõem caminhos para deletar dados.
2.  **Operação de Escrita Controlada:** O agente interage com o banco de dados apenas por funções de repositório específicas que realizam inserção ou atualização de campos pontuais.

---

## 2. Como Mapear o `igreja_id` no Webhook

Quando a Evolution API dispara um webhook de mensagem recebida para o nosso backend, ela não envia o `igreja_id` diretamente. O webhook envia o nome da **instância** (ex: `central-sp` ou `esperanca-rj`).

### Fluxo de Resolução do Tenant:
1.  O webhook é recebido em `POST /api/webhooks/evolution`.
2.  O backend extrai o `instance_name` do payload.
3.  O backend busca no banco de dados (ou cache em memória) qual `igreja_id` está vinculado àquela instância da Evolution API.
4.  Todas as chamadas subsequentes ao banco de dados para processar essa mensagem usam obrigatoriamente esse `igreja_id`.

---

## 3. Estratégia de Autenticação no Supabase

Para realizar consultas e escritas seguras no Supabase, o backend FastAPI pode adotar uma das seguintes estratégias:

### Estratégia Recomendada: Cliente Supabase com Contexto de RLS (JWT Simulado)
Embora o backend tenha a `SUPABASE_SERVICE_ROLE_KEY` (que por padrão burla o RLS), para mitigar riscos de vazamento acidental de dados, o backend deve **gerar um JWT assinado** contendo o `igreja_id` no `app_metadata` e passá-lo para instanciar o cliente Supabase.

Dessa forma, mesmo que o backend execute queries complexas, o banco de dados aplicará o RLS de forma ativa, garantindo isolamento total contra bugs do backend.

*   **Token JWT gerado pelo backend:**
    ```json
    {
      "role": "authenticated",
      "app_metadata": {
        "igreja_id": "a0000000-0000-0000-0000-000000000001"
      }
    }
    ```
*   **Acesso do Agente:** O agente opera sob a role `authenticated`, herdando as mesmas políticas de RLS e ficando impossibilitado de ler ou gravar dados de outra igreja.

---

## 4. Conjunto de Ferramentas Permitidas ao Agente (LangGraph Tools)

O agente no LangGraph terá acesso estrito aos seguintes métodos (Repositories no Backend):

| Ferramenta / Método | Ação SQL | Finalidade |
| :--- | :--- | :--- |
| `get_member_by_phone(phone, igreja_id)` | `SELECT` | Verifica se o número do WhatsApp pertence a um pastor, líder, membro ou visitante. |
| `upsert_visitor(phone, nome, bairro, igreja_id)` | `INSERT/UPDATE` | Cria ou atualiza o cadastro de um visitante (marcando status_consolidacao como 'pendente'). |
| `create_cell_report(celula_id, data, presentes, visitantes, decisoes, observacoes, igreja_id)` | `INSERT` | Registra as métricas de uma reunião de célula enviadas pelo líder. |
| `get_celulas_by_lider(lider_id, igreja_id)` | `SELECT` | Lista as células lideradas pelo usuário para que ele selecione para qual deseja enviar o relatório. |

Nenhum repositório de agentes conterá o método `delete_*`.

---

## 5. Critério de Aceite para Auditoria de Segurança

1.  **Código Livre de Deletes:** Uma varredura no diretório `backend/agents` não pode conter nenhuma instrução `DELETE` do SQL ou chamadas a métodos `.delete()` de clientes ORM/Supabase.
2.  **Identificação de Tenant Obrigatória:** Todas as assinaturas de funções em `backend/database/repositories` devem exigir explicitamente o argumento `igreja_id: UUID`.
