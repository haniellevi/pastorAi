from fastapi import APIRouter, HTTPException, BackgroundTasks
from backend.schemas.evolution import EvolutionWebhookPayload
from backend.database.repositories import IgrejasRepository, IdempotencyRepository
from backend.agents import run_agent
from backend.integrations.evolution import evolution_client
import logging

# Configuração simples de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])

# Instancia os repositórios usando o cliente padrão
igrejas_repo = IgrejasRepository()
idempotency_repo = IdempotencyRepository()

async def process_whatsapp_message_with_agent(igreja_id: str, phone: str, message: str, instance_name: str):
    """
    Processa a mensagem do WhatsApp rodando o agente LangGraph e enviando a resposta via Evolution API.
    Executado em segundo plano para não travar a resposta do webhook.
    """
    try:
        response_text = await run_agent(igreja_id, phone, message, instance_name)
        if response_text:
            await evolution_client.send_message(instance_name, phone, response_text)
    except Exception as e:
        logger.error(f"Erro ao rodar agente para {phone} em segundo plano: {str(e)}")

@router.post("/evolution")
async def evolution_webhook(payload: EvolutionWebhookPayload, background_tasks: BackgroundTasks):
    # 1. Ignora mensagens enviadas pelo próprio número da igreja para evitar loops de IA
    if payload.is_from_me:
        return {"status": "ignored", "reason": "Mensagem enviada pela própria instância (loop evitado)."}

    # 2. Resolve o Tenant (igreja_id) com base no nome da instância da Evolution API
    igreja = igrejas_repo.get_by_instance(payload.instance)
    if not igreja:
        logger.error(f"Instância '{payload.instance}' da Evolution API não está cadastrada ou ativa no banco.")
        raise HTTPException(
            status_code=400,
            detail=f"Instância '{payload.instance}' não está vinculada a nenhuma igreja ativa."
        )

    igreja_id = igreja["id"]
    message_id = payload.message_id

    # 3. Garante Idempotência: Se a mensagem já foi processada, retorna sucesso sem reprocessar
    if idempotency_repo.is_already_processed(message_id, igreja_id):
        logger.info(f"Mensagem duplicada detectada e ignorada: {message_id} para igreja {igreja_id}")
        return {"status": "success", "message": "Mensagem já processada anteriormente (idempotência)."}

    # 4. Registra a mensagem como processada para futuras verificações de idempotência
    idempotency_repo.register_processed(message_id, igreja_id)

    # 5. Extrai informações sanitizadas
    sender_phone = payload.sender_phone
    message_text = payload.message_text
    push_name = payload.data.pushName or "Visitante"

    logger.info(f"Webhook recebido com sucesso!")
    logger.info(f"Igreja: {igreja['nome_fantasia']} | ID: {igreja_id}")
    logger.info(f"Remetente: {sender_phone} ({push_name}) | Texto: {message_text}")

    # Iniciar fluxo do agente de IA via LangGraph de forma assíncrona
    background_tasks.add_task(
        process_whatsapp_message_with_agent, 
        igreja_id, 
        sender_phone, 
        message_text, 
        payload.instance
    )

    return {"status": "success", "message": "Webhook processado e enfileirado com sucesso."}
