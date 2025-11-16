from faststream.rabbit import RabbitBroker
import json
import os
from dotenv import load_dotenv

load_dotenv()

# Configuração do RabbitMQ
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.getenv("RABBITMQ_PASS", "guest")

# URL de conexão do RabbitMQ
RABBITMQ_URL = f"amqp://{RABBITMQ_USER}:{RABBITMQ_PASS}@{RABBITMQ_HOST}:{RABBITMQ_PORT}/"

# Cria o broker (o "carteiro")
broker = RabbitBroker(RABBITMQ_URL)

async def publicar_corrida_finalizada(corrida_data: dict):
    """
    Publica uma mensagem no RabbitMQ informando que uma corrida foi finalizada.
    
    Pensa assim:
    - Corrida aconteceu → API salvou no MongoDB
    - Agora precisamos avisar: "Ó, paga o motorista!"
    - O Producer manda essa mensagem pro RabbitMQ
    - O Consumer vai receber e processar
    
    Args:
        corrida_data: Dicionário com todos os dados da corrida
    """
    try:
        # Conecta no RabbitMQ (se ainda não estiver conectado)
        await broker.connect()
        
        # Publica a mensagem na fila "corridas_finalizadas"
        await broker.publish(
            message=corrida_data,  # A mensagem (dados da corrida)
            queue="corridas_finalizadas",  # Nome da fila
        )
        
        print(f"📮 Mensagem publicada no RabbitMQ: Corrida {corrida_data['id_corrida']}")
        
    except Exception as e:
        print(f"❌ Erro ao publicar mensagem: {e}")
        raise