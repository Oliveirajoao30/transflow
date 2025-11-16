from faststream import FastStream
from faststream.rabbit import RabbitBroker
import os
from dotenv import load_dotenv
import asyncio

# Importa nossas conexões
from src.database.mongo_client import mongodb
from src.database.redis_client import redis_db

load_dotenv()

# Configuração do RabbitMQ (mesma do producer)
RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "localhost")
RABBITMQ_PORT = int(os.getenv("RABBITMQ_PORT", 5672))
RABBITMQ_USER = os.getenv("RABBITMQ_USER", "guest")
RABBITMQ_PASS = os.getenv("RABBITMQ_PASS", "guest")

RABBITMQ_URL = f"amqp://{RABBITMQ_USER}:{RABBITMQ_PASS}@{RABBITMQ_HOST}:{RABBITMQ_PORT}/"

# Cria o broker
broker = RabbitBroker(RABBITMQ_URL)

# Cria a aplicação FastStream
app = FastStream(broker)

@app.on_startup
async def on_startup():
    """
    Executa quando o consumer inicia.
    Conecta nos bancos de dados.
    """
    print("🚀 Consumer iniciando...")
    
    # Conecta no MongoDB
    db = mongodb.connect()
    if db is not None:  # ← CORRIGIDO!
        print("✅ Consumer conectado ao MongoDB")
    
    # Conecta no Redis
    redis_client = redis_db.connect()
    if redis_client is not None:  # ← CORRIGIDO!
        print("✅ Consumer conectado ao Redis")

@broker.subscriber("corridas_finalizadas")
async def processar_corrida_finalizada(corrida_data: dict):
    """
    Função que PROCESSA cada corrida que chega na fila.
    
    O que ela faz:
    1. Recebe os dados da corrida
    2. Extrai o nome do motorista e valor
    3. Atualiza o saldo no Redis (adiciona o dinheiro)
    4. Atualiza o documento no MongoDB marcando como "processado"
    
    Essa função roda automaticamente sempre que chega uma mensagem!
    """
    try:
        print(f"\n📨 Nova mensagem recebida!")
        print(f"   Corrida ID: {corrida_data.get('id_corrida')}")
        
        # Extrai informações importantes
        motorista_nome = corrida_data.get("motorista", {}).get("nome", "").lower()
        valor_corrida = corrida_data.get("valor_corrida", 0.0)
        id_corrida = corrida_data.get("id_corrida")
        
        print(f"   Motorista: {motorista_nome}")
        print(f"   Valor: R$ {valor_corrida:.2f}")
        
        # ==================================
        # 1. ATUALIZA O SALDO NO REDIS
        # ==================================
        if motorista_nome and valor_corrida > 0:
            novo_saldo = redis_db.incrementar_saldo(motorista_nome, valor_corrida)
            print(f"   💰 Novo saldo de {motorista_nome}: R$ {novo_saldo:.2f}")
        else:
            print(f"   ⚠️  Dados inválidos para atualizar saldo")
        
        # ==================================
        # 2. ATUALIZA O STATUS NO MONGODB
        # ==================================
        corridas_collection = mongodb.get_collection("corridas")
        if corridas_collection:
            resultado = corridas_collection.update_one(
                {"id_corrida": id_corrida},  # Busca pela corrida
                {"$set": {
                    "status": "pagamento_processado",
                    "saldo_atualizado": True
                }}
            )
            
            if resultado.modified_count > 0:
                print(f"   ✅ Status atualizado no MongoDB")
            else:
                print(f"   ⚠️  Corrida não encontrada no MongoDB para atualizar")
        
        print(f"   🎉 Processamento concluído!\n")
        
    except Exception as e:
        print(f"   ❌ Erro ao processar corrida: {e}\n")

@app.on_shutdown
async def on_shutdown():
    """
    Executa quando o consumer vai desligar.
    """
    mongodb.close()
    redis_db.close()
    print("👋 Consumer finalizado")