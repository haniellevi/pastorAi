from typing import TypedDict, Dict, Any, List, Optional

class AgentState(TypedDict):
    # Identificadores
    phone: str
    igreja_id: str
    instance_name: str
    
    # Informações de perfil
    user_type: str  # "visitante_novo", "visitante", "membro", "lider", "pastor"
    user_id: Optional[str]
    user_name: Optional[str]
    
    # Controle de fluxo/estado conversacional
    step: Optional[str]  # e.g., "PERGUNTAR_NOME", "PERGUNTAR_PRESENTES", etc.
    flow: Optional[str]  # "visitor" ou "report"
    temp_data: Dict[str, Any]  # Dados parciais da entrevista sendo coletados
    
    # Histórico de mensagens na rodada atual
    last_message: str
    response_text: str
