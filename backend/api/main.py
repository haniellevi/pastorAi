from fastapi import FastAPI
from backend.api.routers import health, webhooks

app = FastAPI(
    title="PastorAI Backend API",
    description="API de orquestração pastoral via WhatsApp (Evolution API) e Dashboard Web.",
    version="0.1.0"
)

# Registra os roteadores modulares
app.include_router(health.router)
app.include_router(webhooks.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.api.main:app", host="0.0.0.0", port=8000, reload=True)
