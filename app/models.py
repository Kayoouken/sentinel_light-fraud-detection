from sqlalchemy import Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.sql import func
from .database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    amount = Column(Float)
    location_score = Column(Integer)  # Pontuação de risco do local (1-100)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    is_anomaly = Column(Boolean, default=False)  # O resultado da IA