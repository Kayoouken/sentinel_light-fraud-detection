from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from .models import Transaction
import redis
import json
import os

# Cria as tabelas no banco ao iniciar
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sentinel - Detector de Fraude em Tempo Real")

# Conexão com Redis (Fila)
redis_client = redis.Redis(host='redis', port=6379, db=0)

class TransactionInput(BaseModel):
    user_id: int
    amount: float
    location_score: int

@app.post("/transacao/")
def processar_transacao(dados: TransactionInput):
    # Envia para a fila Redis para ser processado pelo Worker
    payload = dados.dict()
    redis_client.lpush("fila_analise", json.dumps(payload))
    
    return {"status": "recebido", "mensagem": "Transação enviada para análise de IA"}

@app.get("/relatorio/")
def ler_transacoes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    transacoes = db.query(Transaction).offset(skip).limit(limit).all()
    return transacoes