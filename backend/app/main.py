from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.rotas import (
    rotas_admin,
    rotas_admin_tema,
    rotas_auth,
    rotas_categorias,
    rotas_cinturoes,
    rotas_eventos,
    rotas_faccoes,
    rotas_lutadores,
    rotas_pedidos,
    rotas_produtos,
    rotas_saude,
    rotas_usuarios,
    rotas_vitrine,
)
from app.core.config import obter_settings
from app.core.erros import registrar_handlers

app = FastAPI(
    title="Ringside API",
    description="Loja de ingressos e merch de uma promoção de wrestling.",
    version="0.1.0",
)

# CORS liberado só para a origem do front-end, como o trabalho exige.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[obter_settings().frontend_origem],
    allow_credentials=False,  # token vai no cabeçalho Authorization, não em cookie
    allow_methods=["*"],
    allow_headers=["*"],
)

registrar_handlers(app)

app.include_router(rotas_saude.router)
app.include_router(rotas_auth.router)
app.include_router(rotas_categorias.router)
app.include_router(rotas_vitrine.router)
app.include_router(rotas_produtos.router)
app.include_router(rotas_pedidos.router)
app.include_router(rotas_usuarios.router)
app.include_router(rotas_admin.router)
app.include_router(rotas_lutadores.router)
app.include_router(rotas_faccoes.router)
app.include_router(rotas_cinturoes.router)
app.include_router(rotas_eventos.router)
app.include_router(rotas_admin_tema.router)
