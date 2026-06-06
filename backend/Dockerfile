# Stage 1: Build dependencies and run tests (optional)
FROM python:3.13-slim AS builder

WORKDIR /app

# Instala ferramentas do sistema necessárias para compilação (se houver dependências nativas)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copia e instala as dependências do Python
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt


# Stage 2: Final lightweight image
FROM python:3.13-slim AS runner

WORKDIR /app

# Copia as dependências instaladas no builder stage
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copia o código da aplicação para a subpasta backend/
COPY . ./backend/

# Expõe a porta usada pelo FastAPI (8000)
EXPOSE 8000

# Variáveis de ambiente padrão para otimização do Python
ENV PYTHONTDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Comando para iniciar o servidor de produção com Uvicorn
CMD ["uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
