from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.exception_handlers import register_exception_handlers
from app.core.logger import setup_logging
from app.modules.zones.router import router as zones_router
from app.modules.clients.router import router as clients_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.colis.router import router as colis_router
from app.modules.colis.router_livreur import router as colis_livreur_router
from app.modules.colis.router_client import router as colis_client_router
from app.modules.suivi.router import router as suivi_router
from app.modules.auth.router import router as auth_router
from app.modules.utilisateurs.router import router as utilisateurs_router
from app.modules.chatbot.router import router as chatbot_router


setup_logging()

app = FastAPI(
    title="ColiTrace",
    description="SmartLogi SDMS: Smart Delivery Management System",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PUT", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

register_exception_handlers(app)
app.include_router(zones_router)   
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(livreurs_router)
app.include_router(colis_router)
app.include_router(colis_livreur_router)
app.include_router(colis_client_router)
app.include_router(suivi_router)
app.include_router(auth_router)
app.include_router(utilisateurs_router)
app.include_router(chatbot_router)

@app.get("/", tags=["root"])
def root():
    return {"name": "ColiTrace", "message": "SDMS API is running", "docs": "/docs"}


@app.get("/health", tags=["root"])
def health():
    return {"status": "ok"}