# Guia de Deploy VPS Hostinger - Evolution API & PastorAI Backend

Este guia orienta o deploy completo do ecossistema do **PastorAI** em uma **VPS Linux (Ubuntu 22.04 LTS ou superior) na Hostinger**, configurando a **Evolution API (WhatsApp)** e o **Backend FastAPI** rodando de forma segura com **SSL (HTTPS)** sob um Proxy Reverso (Nginx).

---

## 1. Acessando e Preparando a VPS Hostinger

Acesse a VPS via terminal SSH usando a chave privada ou senha configurada no painel da Hostinger:
```bash
ssh root@IP_DA_SUA_VPS
```

### Atualizar o sistema operacional:
```bash
apt update && apt upgrade -y
```

### Instalar ferramentas úteis:
```bash
apt install -y git curl wget unzip nano ufw
```

---

## 2. Instalando o Docker & Docker Compose

A melhor forma de rodar tanto a Evolution API quanto o backend FastAPI em produção é utilizando containers isolados via Docker.

### Instalar Docker Engine:
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
```

### Habilitar e testar o Docker:
```bash
systemctl enable docker
systemctl start docker
docker --version
```

### Testar Docker Compose (já vem integrado por padrão na versão moderna do Docker):
```bash
docker compose version
```

---

## 3. Subindo a Evolution API (WhatsApp) com Docker Compose

Recomenda-se rodar a Evolution API com um container **Redis** acoplado. O Redis é responsável por gerenciar sessões e conexões de forma extremamente estável, evitando quedas de sinal ou desconexões do WhatsApp.

### Criar diretório para a Evolution API:
```bash
mkdir -p /app/evolution
cd /app/evolution
```

### Criar o arquivo `docker-compose.yml` da Evolution:
```bash
nano docker-compose.yml
```

Cole o seguinte conteúdo dentro do arquivo:
```yaml
version: '3.8'

services:
  evolution-api:
    image: rhuanpk/evolution-api:2.0.1
    container_name: evolution-api
    restart: always
    ports:
      - "8080:8080"
    environment:
      - SERVER_PORT=8080
      - SERVER_URL=https://evolution.seudominio.com.br
      - SERVER_TYPE=http
      - API_KEY=SuaChaveSecretaDeAPI_MudeAqui
      - CACHE_REDIS_ENABLED=true
      - CACHE_REDIS_URI=redis://redis:6379
      - CACHE_REDIS_PREFIX_KEY=evolution
      - AUTH_LOCAL_TOKEN=SuaChaveSecretaDeAPI_MudeAqui
      - WEBSOCKET_ENABLED=true
      - DATABASE_ENABLED=true
      - DATABASE_PROVIDER=postgresql
      - DATABASE_CONNECTION_URI=postgresql://evolution:evolution_db_pass_129@postgres:5432/evolution?schema=public
      - DATABASE_CONNECTION_CLIENT_NAME=evolution
      # Credenciais do painel de gerenciamento local
      - MANAGER_ENABLED=true
      - MANAGER_USERNAME=admin
      - MANAGER_PASSWORD=pastoraideploy2026
    depends_on:
      - postgres
      - redis
    volumes:
      - evolution_instances:/evolution/instances

  postgres:
    image: postgres:15-alpine
    container_name: evolution-postgres
    restart: always
    environment:
      - POSTGRES_USER=evolution
      - POSTGRES_PASSWORD=evolution_db_pass_129
      - POSTGRES_DB=evolution
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    container_name: evolution-redis
    command: redis-server --appendonly yes
    restart: always
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
  evolution_instances:
```
*Substitua `SuaChaveSecretaDeAPI_MudeAqui` por um hash forte e seguro. Substitua `evolution.seudominio.com.br` pelo subdomínio que você apontará para a VPS.*

### Subir os containers:
```bash
docker compose up -d
```

---

## 4. Subindo o Backend do PastorAI com Docker Compose

Agora, clonaremos e subiremos o backend FastAPI.

### Criar diretório para o Backend:
```bash
mkdir -p /app/pastorai
cd /app/pastorai
```

### Clonar o repositório ou copiar os arquivos:
Se o seu repositório for privado, configure uma chave SSH na VPS ou use token de acesso para clonar.
```bash
git clone https://github.com/haniellevi/pastorAi.git .
```

### Configurar variáveis de ambiente do Backend:
Entre na pasta `backend/` e crie o `.env`:
```bash
cd backend
nano .env
```
Preencha com as credenciais reais do seu Supabase e as chaves da Evolution API que acabamos de configurar:
```ini
SUPABASE_PROJECT_REF="cndmgbnzbbzlhxmotxks"
SUPABASE_SERVICE_ROLE_KEY="sua_chave_service_role"
SUPABASE_DB_PASSWORD="sua_senha_do_banco"
EVOLUTION_API_URL="https://evolution.seudominio.com.br"
EVOLUTION_API_KEY="SuaChaveSecretaDeAPI_MudeAqui"
```

### Subir o backend:
```bash
docker compose up -d --build
```
Isso compilará o Dockerfile leve que criamos e iniciará o backend na porta **8000** da VPS.

---

## 5. Configurando Nginx e SSL (HTTPS) com Let's Encrypt

Para que a Evolution API e o Webhook do backend possam se comunicar com segurança na web, precisamos expor as portas `8080` (Evolution) e `8000` (FastAPI) sob criptografia HTTPS (SSL).

### Instalar Nginx e Certbot:
```bash
apt install -y nginx certbot python3-certbot-nginx
```

### Apontamento de DNS na Hostinger:
No gerenciador de DNS do seu domínio na Hostinger, crie dois apontamentos do tipo **A**:
1.  `evolution.seudominio.com.br` ➔ Apontando para o IP da sua VPS.
2.  `api.seudominio.com.br` ➔ Apontando para o IP da sua VPS.

### Configurar o arquivo Nginx:
```bash
nano /etc/nginx/sites-available/pastorai
```

Cole a seguinte configuração (substitua pelos seus subdomínios):
```nginx
server {
    listen 80;
    server_name evolution.seudominio.com.br;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}

server {
    listen 80;
    server_name api.seudominio.com.br;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Habilitar o site e reiniciar o Nginx:
```bash
ln -s /etc/nginx/sites-available/pastorai /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
```

### Instalar Certificados SSL Gratuitos (HTTPS) com Let's Encrypt:
```bash
certbot --nginx -d evolution.seudominio.com.br -d api.seudominio.com.br
```
*Siga as instruções na tela e escolha a opção para redirecionar todo o tráfego HTTP para HTTPS automaticamente.*

Pronto! Agora seus serviços estão protegidos com SSL:
- **Evolution API:** `https://evolution.seudominio.com.br`
- **PastorAI Backend:** `https://api.seudominio.com.br`

---

## 6. Configurando a Integração (Conectar WhatsApp ao Webhook)

Para ativar a automação pastoral via WhatsApp, você precisa:

1.  **Acessar o Painel da Evolution API:** Use o gerenciador web da Evolution ou envie uma requisição HTTP para criar uma nova instância (ex: `central-sp`).
2.  **Escancear o QR Code:** Use o celular da igreja para escanear o QR Code gerado.
3.  **Configurar o Webhook:**
    Nas configurações da instância, aponte o webhook para o backend PastorAI:
    *   **URL do Webhook:** `https://api.seudominio.com.br/webhooks/evolution`
    *   **Eventos:** Marcar `messages.upsert` (ou `MESSAGES_UPSERT` dependendo da versão).
    *   **Ativar Webhook:** Habilitar envio de webhook.

A partir desse momento, qualquer mensagem enviada para o WhatsApp da igreja será recebida pelo webhook da nossa API, interpretada e respondida instantaneamente pelos agentes de IA!

---

## 7. Deploy do Dashboard (Frontend Next.js)

O frontend Next.js é estático e reativo, o que significa que o melhor e mais simples local para hospedá-lo gratuitamente com performance global é na **Vercel**.

1.  Acesse o site da [Vercel](https://vercel.com) e crie uma conta (integrada ao GitHub).
2.  Clique em **"Add New Project"** e selecione o repositório `pastorAi`.
3.  Na pasta raiz do projeto, selecione o subdiretório `frontend/` como base do projeto.
4.  Configure as **Environment Variables** (Variáveis de Ambiente):
    *   `NEXT_PUBLIC_SUPABASE_URL` ➔ `https://cndmgbnzbbzlhxmotxks.supabase.co`
    *   `NEXT_PUBLIC_SUPABASE_ANON_KEY` ➔ `sua_chave_anonima_do_supabase_dashboard`
5.  Clique em **Deploy**!

A Vercel compilará sua página e disponibilizará um link público seguro (ex: `https://pastorai.vercel.app`) para que o pastor acesse de qualquer computador ou celular.
