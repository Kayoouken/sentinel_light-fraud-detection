import redis
import json
import time
from sqlalchemy.orm import Session
from .database import SessionLocal
from .models import Transaction
from .ml_engine import AnomalyDetector

# Conecta ao Redis e carrega a IA
redis_client = redis.Redis(host='redis', port=6379, db=0)
ai_engine = AnomalyDetector()

# Dados falsos para treinar a IA na primeira vez (para não começar vazia)
dados_iniciais = [[10.0, 1], [20.0, 1], [15.0, 2], [10.5, 1], [5000.0, 100]]
print("🧠 Treinando modelo inicial...")
ai_engine.train(dados_iniciais)

def processar_fila():
    db = SessionLocal()
    print("🚀 Worker iniciado! Aguardando transações...")
    
    while True:
        # Pega item da fila (bloqueia até chegar algo)
        _, mensagem = redis_client.brpop("fila_analise")
        dados = json.loads(mensagem)
        
        # Prepara dados para a IA (Valor e Score de Localização)
        features = [dados['amount'], dados['location_score']]
        
        # IA decide
        eh_anomalia = ai_engine.predict(features)
        
        # Salva no banco
        nova_transacao = Transaction(
            user_id=dados['user_id'],
            amount=dados['amount'],
            location_score=dados['location_score'],
            is_anomaly=eh_anomalia
        )
        db.add(nova_transacao)
        db.commit()
        
        resultado = "🚨 FRAUDE DETECTADA" if eh_anomalia else "✅ Transação Segura"
        print(f"Processado: R$ {dados['amount']} -> {resultado}")

if __name__ == "__main__":
    processar_fila()