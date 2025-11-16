from fastapi import FastAPI, HTTPException, status
from typing import List
import os
from datetime import datetime

# Importa nossas conexões e modelos
from src.database.mongo_client import mongodb
from src.database.redis_client import redis_db
from src.models.corrida_model import Corrida

# Importa o producer (vamos criar depois)
from src.producer import publicar_corrida_finalizada

# Cria a aplicação FastAPI
app = FastAPI(
    title="TransFlow API",
    description="API para gerenciamento de corridas urbanas",
    version="1.0.0"
)

# Variável que guardará a coleção de corridas do MongoDB
corridas_collection = None

@app.on_event("startup")
async def startup_event():
    """
    Função que executa ANTES da API começar a funcionar.
    É como "ligar os aparelhos" antes de abrir a loja.
    """
    global corridas_collection
    
    # Conecta no MongoDB
    db = mongodb.connect()
    if db is not None:
        corridas_collection = mongodb.get_collection("corridas")
        print("📚 Coleção 'corridas' carregada!")
    else:
        print("❌ Falha ao conectar MongoDB!")
    
    # Conecta no Redis
    redis_client = redis_db.connect()
    if redis_client:
        # Inicializa saldos de exemplo para alguns motoristas
        # (em produção real, isso viria de um cadastro)
        redis_db.set_saldo("carla", 100.0)
        redis_db.set_saldo("joao", 200.0)
        redis_db.set_saldo("maria", 150.0)
        print("💰 Saldos iniciais configurados!")

@app.on_event("startup")
async def startup_event():
    """
    Função que executa ANTES da API começar a funcionar.
    É como "ligar os aparelhos" antes de abrir a loja.
    """
    global corridas_collection
    
    # Conecta no MongoDB
    db = mongodb.connect()
    if db is not None:
        corridas_collection = mongodb.get_collection("corridas")
        print("📚 Coleção 'corridas' carregada!")
    else:
        print("❌ Falha ao conectar MongoDB!")
    
    # Conecta no Redis
    redis_client = redis_db.connect()
    if redis_client is not None:
        # Inicializa saldos de exemplo para alguns motoristas
        # (em produção real, isso viria de um cadastro)
        redis_db.set_saldo("carla", 100.0)
        redis_db.set_saldo("joao", 200.0)
        redis_db.set_saldo("maria", 150.0)
        print("💰 Saldos iniciais configurados!")

# ========================================
# ENDPOINT 1: Página inicial
# ========================================
@app.get("/")
async def root():
    """
    Endpoint raiz - apenas para testar se a API está funcionando.
    Acesse: http://localhost:8000/
    """
    return {
        "mensagem": "🚗 Bem-vindo à TransFlow API!",
        "versao": "1.0.0",
        "status": "online"
    }

# ========================================
# ENDPOINT 2: Criar nova corrida (POST)
# ========================================
@app.post("/corridas", status_code=status.HTTP_201_CREATED)
async def criar_corrida(corrida: Corrida):
    """
    Cria uma nova corrida e publica evento no RabbitMQ.
    
    Como funciona:
    1. Recebe os dados da corrida
    2. Salva no MongoDB
    3. Publica mensagem no RabbitMQ para processamento assíncrono
    4. O Consumer vai receber e atualizar o saldo do motorista
    
    Exemplo de uso (com curl):
    curl -X POST http://localhost:8000/corridas \
      -H "Content-Type: application/json" \
      -d '{"id_corrida": "abc123", ...}'
    """
    try:
        # Verifica se o MongoDB está conectado
        if corridas_collection is None:
            raise HTTPException(
                status_code=500,
                detail="Banco de dados não está disponível"
            )
        
        # Converte o objeto Corrida para dicionário
        corrida_dict = corrida.model_dump()
        
        # Adiciona timestamp (data/hora) de quando foi criada
        corrida_dict["criada_em"] = datetime.now().isoformat()
        
        # Insere no MongoDB
        resultado = corridas_collection.insert_one(corrida_dict)

        print(f"✅ Corrida {corrida.id_corrida} inserida no MongoDB!")

        # Remove o _id do MongoDB antes de enviar para o RabbitMQ
        # (ObjectId não é serializável para JSON)
        corrida_para_publicar = corrida_dict.copy()
        if "_id" in corrida_para_publicar:
            corrida_para_publicar["_id"] = str(corrida_para_publicar["_id"])

        # Publica evento no RabbitMQ para processamento assíncrono
        # O consumer vai pegar essa mensagem e atualizar o saldo
        await publicar_corrida_finalizada(corrida_para_publicar)
        
        return {
            "mensagem": "Corrida criada com sucesso!",
            "id_corrida": corrida.id_corrida,
            "mongodb_id": str(resultado.inserted_id),
            "status": "processando_pagamento"
        }
        
    except Exception as e:
        print(f"❌ Erro ao criar corrida: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao processar corrida: {str(e)}"
        )

# ========================================
# ENDPOINT 3: Listar todas as corridas (GET)
# ========================================
@app.get("/corridas", response_model=List[dict])
async def listar_corridas():
    """
    Lista TODAS as corridas cadastradas no sistema.
    
    Retorna uma lista com todas as corridas.
    Acesse: http://localhost:8000/corridas
    """
    try:
        if corridas_collection is None:
            raise HTTPException(
                status_code=500,
                detail="Banco de dados não disponível"
            )
        
        # Busca todas as corridas no MongoDB
        # list() converte o cursor do MongoDB em lista Python
        corridas = list(corridas_collection.find())
        
        # Remove o campo _id do MongoDB (não é serializável para JSON)
        for corrida in corridas:
            corrida["_id"] = str(corrida["_id"])
        
        print(f"📋 Retornando {len(corridas)} corridas")
        
        return corridas
        
    except Exception as e:
        print(f"❌ Erro ao listar corridas: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao buscar corridas: {str(e)}"
        )

# ========================================
# ENDPOINT 4: Filtrar corridas por forma de pagamento (GET)
# ========================================
@app.get("/corridas/{forma_pagamento}", response_model=List[dict])
async def filtrar_corridas_por_pagamento(forma_pagamento: str):
    """
    Filtra corridas por tipo de pagamento.
    
    Exemplos:
    - http://localhost:8000/corridas/DigitalCoin
    - http://localhost:8000/corridas/Dinheiro
    - http://localhost:8000/corridas/Cartão
    """
    try:
        if corridas_collection is None:
            raise HTTPException(
                status_code=500,
                detail="Banco de dados não disponível"
            )
        
        # Busca no MongoDB apenas corridas com a forma de pagamento especificada
        corridas = list(corridas_collection.find({"forma_pagamento": forma_pagamento}))
        
        # Converte _id para string
        for corrida in corridas:
            corrida["_id"] = str(corrida["_id"])
        
        print(f"💳 Encontradas {len(corridas)} corridas com pagamento: {forma_pagamento}")
        
        if len(corridas) == 0:
            return {
                "mensagem": f"Nenhuma corrida encontrada com pagamento '{forma_pagamento}'"
            }
        
        return corridas
        
    except Exception as e:
        print(f"❌ Erro ao filtrar corridas: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao filtrar corridas: {str(e)}"
        )

# ========================================
# ENDPOINT 5: Consultar saldo de motorista (GET)
# ========================================
@app.get("/saldo/{motorista}")
async def consultar_saldo(motorista: str):
    """
    Consulta o saldo atual de um motorista no Redis.
    
    Exemplo: http://localhost:8000/saldo/carla
    """
    try:
        # Busca o saldo no Redis
        saldo = redis_db.get_saldo(motorista)
        
        print(f"💰 Saldo de {motorista}: R$ {saldo:.2f}")
        
        return {
            "motorista": motorista,
            "saldo": saldo,
            "moeda": "BRL"
        }
        
    except Exception as e:
        print(f"❌ Erro ao consultar saldo: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao consultar saldo: {str(e)}"
        )

# ========================================
# ENDPOINT EXTRA: Health Check
# ========================================
@app.get("/health")
async def health_check():
    """
    Verifica se todos os serviços estão funcionando.
    Útil para monitoramento!
    """
    mongo_ok = corridas_collection is not None
    redis_ok = redis_db.client is not None
    
    return {
        "status": "healthy" if (mongo_ok and redis_ok) else "unhealthy",
        "servicos": {
            "mongodb": "✅ online" if mongo_ok else "❌ offline",
            "redis": "✅ online" if redis_ok else "❌ offline"
        }
    }