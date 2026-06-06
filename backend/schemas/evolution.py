from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class MessageKey(BaseModel):
    id: str
    remoteJid: str
    fromMe: bool

class ExtendedTextMessage(BaseModel):
    text: str

class MessageContent(BaseModel):
    conversation: Optional[str] = None
    extendedTextMessage: Optional[ExtendedTextMessage] = None

class WebhookData(BaseModel):
    key: MessageKey
    message: Optional[MessageContent] = None
    messageType: Optional[str] = None
    pushName: Optional[str] = None
    messageTimestamp: Optional[int] = None

class EvolutionWebhookPayload(BaseModel):
    event: str
    instance: str
    data: WebhookData

    @property
    def sender_phone(self) -> str:
        """
        Extrai e higieniza o telefone para o formato de banco internacional (+5511999999999).
        """
        jid = self.data.key.remoteJid
        phone_part = jid.split("@")[0]
        clean_phone = "".join(filter(str.isdigit, phone_part))
        return f"+{clean_phone}"

    @property
    def message_text(self) -> str:
        """
        Extrai o texto contido na mensagem, tratando formatos conversation e extendedTextMessage.
        """
        if not self.data.message:
            return ""
        if self.data.message.conversation:
            return self.data.message.conversation
        if self.data.message.extendedTextMessage:
            return self.data.message.extendedTextMessage.text
        return ""

    @property
    def is_from_me(self) -> bool:
        """
        Retorna True se a mensagem foi enviada pelo próprio número da igreja (deve ser ignorada).
        """
        return self.data.key.fromMe

    @property
    def message_id(self) -> str:
        """
        ID único da mensagem, usado para garantir idempotência.
        """
        return self.data.key.id
