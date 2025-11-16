from pydantic import BaseModel, Field
from typing import Optional

class Passageiro(BaseModel):
    """
    Modelo que representa os dados de um passageiro.
    BaseModel do Pydantic valida automaticamente os dados!
    """
    nome: str = Field(..., description="Nome do passageiro")
    telefone: str = Field(..., description="Telefone do passageiro")

class Motorista(BaseModel):
    """
    Modelo que representa os dados de um motorista.
    """
    nome: str = Field(..., description="Nome do motorista")
    nota: float = Field(..., ge=0, le=5, description="Nota do motorista (0 a 5)")
    # ge = greater or equal (maior ou igual a 0)
    # le = less or equal (menor ou igual a 5)

class Corrida(BaseModel):
    """
    Modelo completo de uma corrida.
    É como um formulário que DEVE ser preenchido corretamente!
    """
    id_corrida: str = Field(..., description="ID único da corrida")
    passageiro: Passageiro = Field(..., description="Dados do passageiro")
    motorista: Motorista = Field(..., description="Dados do motorista")
    origem: str = Field(..., description="Local de origem")
    destino: str = Field(..., description="Local de destino")
    valor_corrida: float = Field(..., gt=0, description="Valor da corrida em reais")
    forma_pagamento: str = Field(..., description="Forma de pagamento (ex: DigitalCoin, Dinheiro, Cartão)")
    
    class Config:
        # Exemplo de como os dados devem ser
        json_schema_extra = {
            "example": {
                "id_corrida": "abc123",
                "passageiro": {
                    "nome": "João",
                    "telefone": "99999-1111"
                },
                "motorista": {
                    "nome": "Carla",
                    "nota": 4.8
                },
                "origem": "Centro",
                "destino": "Inoã",
                "valor_corrida": 35.50,
                "forma_pagamento": "DigitalCoin"
            }
        }