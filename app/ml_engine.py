import joblib
import os
import numpy as np
from sklearn.ensemble import IsolationForest

class AnomalyDetector:
    def __init__(self):
        self.model_path = "/code/app/model.pkl"
        self.model = None
        self.load_model()

    def train(self, data):
        # Treina um novo modelo com os dados recebidos
        self.model = IsolationForest(n_estimators=100, contamination=0.1, random_state=42)
        self.model.fit(data)
        joblib.dump(self.model, self.model_path)
        print("[SISTEMA] Modelo treinado e salvo!")

    def load_model(self):
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
        else:
            print("[AVISO] Nenhum modelo encontrado. O sistema precisa ser treinado.")

    def predict(self, features):
        if not self.model:
            return 0 # Sem modelo, assume seguro por enquanto
        
        # O Isolation Forest retorna -1 para anomalia e 1 para normal
        prediction = self.model.predict([features])[0]
        return True if prediction == -1 else False