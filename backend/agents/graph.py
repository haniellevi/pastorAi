from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END
from backend.agents.state import AgentState
from backend.database.repositories import MembrosRepository, CelulasRepository, RelatoriosRepository

# Instancia repositórios
membros_repo = MembrosRepository()
celulas_repo = CelulasRepository()
relatorios_repo = RelatoriosRepository()

def router_node(state: AgentState) -> AgentState:
    """
    Nó inicial. Identifica o perfil do usuário pelo telefone e direciona o fluxo.
    """
    phone = state["phone"]
    igreja_id = state["igreja_id"]
    last_message = state["last_message"].strip()
    
    # Se já está no meio de um fluxo, mantém
    if state.get("flow") == "visitor":
        return state
    if state.get("flow") == "report":
        return state

    # Busca o remetente no banco
    membro = membros_repo.get_by_phone(phone, igreja_id)
    
    if not membro:
        # Visitante Novo
        state["user_type"] = "visitante_novo"
        state["flow"] = "visitor"
        state["step"] = "PERGUNTAR_NOME"
        state["temp_data"] = {"initiated": True}
        state["response_text"] = (
            "Olá! Bem-vindo ao canal oficial da nossa igreja. 😊\n\n"
            "Notamos que este é o seu primeiro contato conosco. Para que possamos te acolher bem, "
            "poderia nos dizer o seu **nome completo**?"
        )
        return state
        
    state["user_id"] = str(membro["id"])
    state["user_name"] = membro["nome_completo"]
    state["user_type"] = membro["tipo_vinculo"]
    
    # Se for líder ou pastor, inicia fluxo de relatório de célula
    if membro["tipo_vinculo"] in ["lider", "pastor"]:
        # Se o líder digitou "relatorio" ou está iniciando
        celulas = celulas_repo.get_by_lider(str(membro["id"]), igreja_id)
        
        if not celulas:
            state["response_text"] = (
                f"Olá, líder {membro['nome_completo']}! Você está cadastrado no sistema, "
                f"mas ainda não possui nenhuma célula vinculada à sua liderança. "
                f"Por favor, peça ao seu pastor ou administrador para configurar no dashboard."
            )
            return state

        if len(celulas) == 1:
            celula = celulas[0]
            state["flow"] = "report"
            state["step"] = "PERGUNTAR_PRESENTES"
            state["temp_data"] = {"celula_id": str(celula["id"]), "celula_nome": celula["nome"], "initiated": True}
            state["response_text"] = (
                f"Olá, líder {membro['nome_completo']}! 📊\n\n"
                f"Vamos preencher o relatório da **{celula['nome']}**.\n\n"
                f"Para começar, digite apenas números: **Quantos membros estavam presentes** na reunião?"
            )
        else:
            # Líder com múltiplas células
            state["flow"] = "report"
            state["step"] = "SELECIONAR_CELULA"
            state["temp_data"] = {"celulas_disponiveis": {str(i+1): str(c["id"]) for i, c in enumerate(celulas)}, "initiated": True}
            
            lista_celulas = "\n".join([f"*{i+1}* - {c['nome']}" for i, c in enumerate(celulas)])
            state["response_text"] = (
                f"Olá, líder {membro['nome_completo']}! Você lidera mais de uma célula.\n"
                f"Selecione o número da célula que deseja relatar hoje:\n\n{lista_celulas}"
            )
    else:
        # Membro normal ou visitante antigo
        state["response_text"] = (
            f"Olá, {membro['nome_completo']}! Que alegria receber sua mensagem. ❤️\n\n"
            f"Como podemos te ajudar hoje? (Nosso sistema está coletando relatórios de líderes e acolhendo novos visitantes)."
        )

    return state


def visitor_node(state: AgentState) -> AgentState:
    """
    Controla o fluxo de cadastro conversacional de novos visitantes.
    """
    step = state.get("step")
    last_message = state["last_message"].strip()
    igreja_id = state["igreja_id"]
    phone = state["phone"]
    
    if step == "PERGUNTAR_NOME":
        if len(last_message) < 3:
            state["response_text"] = "Por favor, digite o seu nome completo (pelo menos duas palavras):"
            return state
            
        state["temp_data"]["nome"] = last_message
        state["step"] = "PERGUNTAR_BAIRRO"
        state["response_text"] = (
            f"Muito prazer, {last_message}! Nos diga agora, por favor:\n\n"
            f"Em qual **bairro** você mora?"
        )
        
    elif step == "PERGUNTAR_BAIRRO":
        nome = state["temp_data"]["nome"]
        bairro = last_message
        
        # Salva no banco de dados via repositório
        membros_repo.upsert_visitante(phone, nome, bairro, igreja_id)
        
        # Finaliza o fluxo
        state["flow"] = None
        state["step"] = "CONCLUIDO"
        state["response_text"] = (
            f"Maravilhoso, {nome}! Suas informações foram registradas com sucesso. 📝\n\n"
            f"A liderança da nossa igreja entrará em contato em breve para te acolher. "
            f"Que Deus abençoe ricamente a sua semana!"
        )
        
    return state


def report_node(state: AgentState) -> AgentState:
    """
    Entrevista estruturada para coleta de dados do relatório semanal de célula.
    """
    step = state.get("step")
    last_message = state["last_message"].strip()
    igreja_id = state["igreja_id"]
    
    if step == "SELECIONAR_CELULA":
        celulas_map = state["temp_data"].get("celulas_disponiveis", {})
        if last_message not in celulas_map:
            state["response_text"] = "Opção inválida. Por favor, digite apenas o número da célula desejada:"
            return state
            
        celula_id = celulas_map[last_message]
        # Pega o nome da célula correspondente (precisamos do nome para guiar a conversa)
        # Vamos apenas setar os dados temporários
        state["temp_data"]["celula_id"] = celula_id
        state["step"] = "PERGUNTAR_PRESENTES"
        state["response_text"] = (
            "Célula selecionada com sucesso! \n\n"
            "Digite apenas números: **Quantos membros estavam presentes** na reunião?"
        )
        
    elif step == "PERGUNTAR_PRESENTES":
        try:
            presentes = int("".join(filter(str.isdigit, last_message)))
            state["temp_data"]["presentes"] = presentes
            state["step"] = "PERGUNTAR_VISITANTES"
            state["response_text"] = "Registrado! Agora, **quantos visitantes** estavam presentes?"
        except ValueError:
            state["response_text"] = "Entrada inválida. Digite apenas números inteiros para o total de presentes:"
            
    elif step == "PERGUNTAR_VISITANTES":
        try:
            visitantes = int("".join(filter(str.isdigit, last_message)))
            state["temp_data"]["visitantes"] = visitantes
            state["step"] = "PERGUNTAR_DECISOES"
            state["response_text"] = "Salvo! Houve alguma **decisão de fé (conversão)**? Se sim, quantas? (Caso contrário, digite 0)"
        except ValueError:
            state["response_text"] = "Por favor, envie apenas o número de visitantes:"
            
    elif step == "PERGUNTAR_DECISOES":
        try:
            decisoes = int("".join(filter(str.isdigit, last_message)))
            state["temp_data"]["decisoes_fe"] = decisoes
            state["step"] = "PERGUNTAR_OBSERVACOES"
            state["response_text"] = (
                "Excelente! Para finalizar:\n\n"
                "Envie um **breve resumo** de como foi o encontro ou um pedido de oração (ou digite *nenhuma* para pular):"
            )
        except ValueError:
            state["response_text"] = "Por favor, digite apenas números para o total de decisões:"
            
    elif step == "PERGUNTAR_OBSERVACOES":
        observacoes = last_message
        if last_message.lower() in ["nenhuma", "nenhum", "pular"]:
            observacoes = None
            
        celula_id = state["temp_data"]["celula_id"]
        presentes = state["temp_data"]["presentes"]
        visitantes = state["temp_data"]["visitantes"]
        decisoes_fe = state["temp_data"]["decisoes_fe"]
        
        # Importa para pegar a data atual de reunião (geralmente hoje ou nos últimos dias)
        from datetime import date
        data_reuniao = date.today().isoformat()
        
        # Cria no banco via repositório
        relatorios_repo.create(
            celula_id=celula_id,
            data_reuniao=data_reuniao,
            presentes=presentes,
            visitantes=visitantes,
            decisoes_fe=decisoes_fe,
            observacoes=observacoes,
            igreja_id=igreja_id
        )
        
        # Finaliza
        state["flow"] = None
        state["step"] = "CONCLUIDO"
        state["temp_data"] = {}
        state["response_text"] = (
            "🙌 **Glória a Deus! Relatório recebido com sucesso!**\n\n"
            "Os dados já estão disponíveis para o pastor no painel. Muito obrigado "
            "por sua fidelidade e dedicação à obra do Senhor!"
        )
        
    return state


def routing_condition(state: AgentState) -> str:
    """
    Decide para qual nó o fluxo deve ser direcionado com base no estado conversacional.
    """
    flow = state.get("flow")
    
    # Se o fluxo acabou de ser iniciado nesta rodada, encerramos para aguardar a resposta do usuário
    if state.get("temp_data") and state["temp_data"].get("initiated") is True:
        state["temp_data"]["initiated"] = False
        return END

    if flow == "visitor":
        return "visitor_flow"
    if flow == "report":
        return "report_flow"
    return END


# ====================================================================
# CONSTRUÇÃO DO GRAFO LANGGRAPH
# ====================================================================
workflow = StateGraph(AgentState)

# Adiciona os nós
workflow.add_node("router", router_node)
workflow.add_node("visitor_flow", visitor_node)
workflow.add_node("report_flow", report_node)

# Configura o ponto de entrada
workflow.set_entry_point("router")

# Configura as transições condicionais a partir do router
workflow.add_conditional_edges(
    "router",
    routing_condition,
    {
        "visitor_flow": "visitor_flow",
        "report_flow": "report_flow",
        END: END
    }
)

# Os fluxos de visitantes e relatórios retornam para o router para finalizar ou manter
workflow.add_edge("visitor_flow", END)
workflow.add_edge("report_flow", END)

from langgraph.checkpoint.memory import MemorySaver

# Adiciona o checkpointer em memória para persistência automática das conversas por thread_id (telefone)
memory = MemorySaver()
agent_graph = workflow.compile(checkpointer=memory)

async def run_agent(igreja_id: str, phone: str, message: str, instance_name: str) -> str:
    """
    Executa o agente LangGraph para uma mensagem recebida.
    Carrega automaticamente o histórico conversacional com base no thread_id (phone).
    """
    config = {"configurable": {"thread_id": phone}}
    
    # Prepara o input da rodada atual
    state_input = {
        "phone": phone,
        "igreja_id": igreja_id,
        "instance_name": instance_name,
        "last_message": message,
        "response_text": ""
    }
    
    # Invoca o grafo assincronamente
    result = await agent_graph.ainvoke(state_input, config)
    
    # Retorna o texto gerado para responder ao WhatsApp
    return result.get("response_text", "")
