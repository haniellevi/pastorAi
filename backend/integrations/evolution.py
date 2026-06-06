import httpx
import logging
from typing import Optional, Dict, Any
from backend.api.settings import settings

logger = logging.getLogger(__name__)

class EvolutionAPIClient:
    def __init__(self):
        self.base_url = settings.EVOLUTION_API_URL.rstrip("/")
        self.api_key = settings.EVOLUTION_API_KEY

    async def send_message(self, instance_name: str, phone: str, text: str) -> bool:
        """
        Envia uma mensagem de texto via Evolution API para um número específico.
        """
        if not self.base_url or not self.api_key:
            logger.warning("EVOLUTION_API_URL ou EVOLUTION_API_KEY não estão configuradas. Mensagem simulada no log.")
            logger.info(f"[SIMULADO WHATSAPP] Instância: {instance_name} | Para: {phone} | Texto: {text}")
            return True

        # Sanitiza o número de telefone (remove '+' e caracteres não-numéricos para o WhatsApp)
        clean_phone = "".join(filter(str.isdigit, phone))

        # Endpoint padrão da Evolution API v1/v2 para envio de texto
        url = f"{self.base_url}/message/sendText/{instance_name}"
        
        headers = {
            "apikey": self.api_key,
            "Content-Type": "application/json"
        }
        
        payload = {
            "number": clean_phone,
            "text": text,
            "options": {
                "delay": 1000,
                "presence": "composing"
            }
        }

        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload, headers=headers, timeout=10.0)
                
                if response.status_code in [200, 201]:
                    logger.info(f"Mensagem enviada com sucesso para {phone} via instância {instance_name}")
                    return True
                else:
                    logger.error(
                        f"Falha ao enviar mensagem para {phone}. Code: {response.status_code} | Resposta: {response.text}"
                    )
                    return False
        except Exception as e:
            logger.error(f"Erro de rede ao se comunicar com a Evolution API: {str(e)}")
            return False

evolution_client = EvolutionAPIClient()
