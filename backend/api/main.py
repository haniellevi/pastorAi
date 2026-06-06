
from fastapi import FastAPI, Request, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
import uuid

app = FastAPI(
    title="PastorAI Backend API",
    description="API para webhooks da Evolution API e orquestração de agentes de IA."
)

# Modelo de dados para o webhook de mensagem (exemplo, a ser ajustado conforme a Evolution API)
class EvolutionMessageWebhook(BaseModel):
    event: str
    instanceId: str
    data: dict # Conteúdo completo da mensagem, incluindo remetente, texto, etc.

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "PastorAI API está online."}

@app.post("/webhooks/evolution")
async def evolution_webhook(
    webhook_data: EvolutionMessageWebhook,
    x_igreja_id: Optional[uuid.UUID] = Header(None) # Assumindo igreja_id vem no cabeçalho
):
    if not x_igreja_id:
        raise HTTPException(status_code=400, detail="Cabeçalho X-Igreja-ID é obrigatório.")

    # TODO: No futuro, validar x_igreja_id contra o banco de dados se necessário
    # e injetar no contexto da request para uso com RLS do Supabase.

    print(f"Webhook da Evolution API recebido para Igreja ID: {x_igreja_id}")
    print(f"Evento: {webhook_data.event}")
    print(f"Dados: {webhook_data.data}")

    # Aqui você orquestraria os agentes LangGraph
    # Exemplo: Se for uma mensagem recebida do WhatsApp
    if webhook_data.event == "message:in:new":
        sender = webhook_data.data.get("from")
        message_text = webhook_data.data.get("body")

        if sender and message_text:
            print(f"Mensagem de {sender}: {message_text}")
            # TODO: Chamar o agente LangGraph para processar a mensagem
            # Por exemplo: agent_response = await call_langgraph_agent(x_igreja_id, sender, message_text)
            # E então, enviar a resposta de volta via Evolution API
            # Exemplo: await send_whatsapp_message(webhook_data.instanceId, sender, agent_response)

    return {"status": "success", "message": "Webhook processado."}

