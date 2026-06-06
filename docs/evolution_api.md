# Contrato e Payload da Evolution API - PastorAI

Este documento documenta os payloads reais de webhooks enviados pela **Evolution API** (v1/v2) para receber mensagens de texto no WhatsApp, permitindo que o nosso backend as processe com precisão e idempotência.

---

## 1. Payload de Mensagem Recebida (`messages.upsert`)

Este é o payload padrão enviado pela Evolution API quando um usuário envia uma nova mensagem para o número conectado.

```json
{
  "event": "messages.upsert",
  "instance": "central-sp",
  "data": {
    "key": {
      "remoteJid": "5511999990002@s.whatsapp.net",
      "fromMe": false,
      "id": "3A8D9B4C5E6F7G8H9I0J"
    },
    "message": {
      "conversation": "Olá, bom dia! Gostaria de enviar o relatório da minha célula."
    },
    "messageType": "conversation",
    "pushName": "Lucas Santos",
    "messageTimestamp": 1717688400
  }
}
```

### Campos Chave Usados pelo Nosso Backend:
1.  **`instance`**: O nome da instância (ex: `central-sp`). Usamos este campo para buscar a igreja associada (`igreja_id`) em nossa tabela `igrejas`.
2.  **`data.key.id`**: O ID exclusivo da mensagem (ex: `3A8D9B4C5E6F7G8H9I0J`). Usamos este campo como `message_id` para garantir **idempotência** (ignorar webhooks duplicados).
3.  **`data.key.remoteJid`**: O telefone do remetente no WhatsApp (ex: `5511999990002@s.whatsapp.net`). Nós limpamos esse campo para extrair o telefone puro com DDI e DDD (ex: `+5511999990002`).
4.  **`data.message.conversation`**: O texto da mensagem enviado pelo usuário.
5.  **`data.pushName`**: O nome de perfil do WhatsApp do usuário. Usado caso precisemos cadastrá-lo como visitante inicial.

---

## 2. Como Limpar o Número do WhatsApp (Sanitização)

A Evolution API envia o remetente no formato `remoteJid` (ex: `5511999990002@s.whatsapp.net`).
O nosso banco de dados armazena o telefone no formato internacional com o sinal de `+` (ex: `+5511999990002`).

### Algoritmo de Sanitização:
1.  Pegar a parte antes do `@` (ex: `5511999990002`).
2.  Remover qualquer caractere que não seja número.
3.  Adicionar o prefixo `+` na frente (ex: `+5511999990002`).

---

## 3. Resposta de Erro / Formatos Alternativos

Se o usuário enviar uma mensagem de áudio, imagem ou contato, o campo `message` virá em formatos diferentes (ex: `audioMessage`, `imageMessage`).
Para a versão v1.0 do MVP, daremos suporte apenas a mensagens de **texto simples** (`conversation` ou `extendedTextMessage`).

### Exemplo de Extended Text Message (Mensagem com link ou resposta/quote):
```json
{
  "event": "messages.upsert",
  "instance": "central-sp",
  "data": {
    "key": {
      "remoteJid": "5511999990002@s.whatsapp.net",
      "fromMe": false,
      "id": "4B9E0C5D6E7F8G9H0I1J"
    },
    "message": {
      "extendedTextMessage": {
        "text": "Sim, foram 10 presentes."
      }
    },
    "messageType": "extendedTextMessage",
    "pushName": "Lucas Santos",
    "messageTimestamp": 1717688500
  }
}
```
Our schemas will automatically parse both `conversation` and `extendedTextMessage` text fields!
