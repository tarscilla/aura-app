from fastapi import FastAPI
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware

from recomendacoes import recomendar_produtos

app = FastAPI(
    title="AURA API",
    description="API de recomendações do AURA",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class PerfilRecomendacao(BaseModel):
    tipo_pele: str = ""
    tipo_cabelo: str = ""
    produtos_comprados: list[str] = Field(default_factory=list)


@app.get("/")
def inicio():
    return {
        "mensagem": "API do AURA funcionando!"
    }


@app.post("/recomendacoes")
def obter_recomendacoes(perfil: PerfilRecomendacao):
    return recomendar_produtos(
        tipo_pele=perfil.tipo_pele,
        tipo_cabelo=perfil.tipo_cabelo,
        produtos_comprados=perfil.produtos_comprados
    )