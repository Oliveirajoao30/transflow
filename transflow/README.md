# 🚗 TransFlow - Sistema de Gerenciamento de Corridas

Sistema de backend para gerenciar corridas urbanas com processamento em tempo real, banco de dados não relacional e mensageria assíncrona.

## 🏗️ Arquitetura

- **FastAPI**: API REST para gerenciamento de corridas
- **MongoDB**: Armazenamento de corridas
- **Redis**: Cache de saldos dos motoristas
- **RabbitMQ**: Mensageria assíncrona
- **FastStream**: Framework para processamento de mensagens
- **Docker Compose**: Orquestração de containers

## 📋 Pré-requisitos

- Docker Desktop instalado
- Docker Compose instalado
- Porta 8000, 27017, 6379, 5672 e 15672 livres

## 🚀 Como executar

### 1. Clone ou baixe o projeto
```bash
cd transflow
```

### 2. Inicie todos os serviços
```bash
docker-compose up --build
```

**O que vai acontecer:**
- ✅ MongoDB será iniciado na porta 27017
- ✅ Redis será iniciado na porta 6379
- ✅ RabbitMQ será iniciado na porta 5672 (dashboard: 15672)
- ✅ API será iniciada na porta 8000
- ✅ Consumer ficará escutando mensagens

### 3. Aguarde até ver essas mensagens:
```
✅ Conectado ao MongoDB com sucesso!
✅ Conectado ao Redis com sucesso!
💰 Saldos iniciais configurados!
📚 Coleção 'corridas' carregada!
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 4. Acesse a documentação da API

Abra o navegador em: **http://localhost:8000/docs**

Você verá uma interface interativa (Swagger) para testar todos os endpoints!

## 🧪 Testando a aplicação

### Teste 1: Verificar se está online
```bash
curl http://localhost:8000/
```

**Resposta esperada:**
```json
{
  "mensagem": "🚗 Bem-vindo à TransFlow API!",
  "versao": "1.0.0",
  "status": "online"
}
```

### Teste 2: Criar uma corrida
```bash
curl -X POST http://localhost:8000/corridas \
  -H "Content-Type: application/json" \
  -d '{
    "id_corrida": "corrida001",
    "passageiro": {
      "nome": "João Silva",
      "telefone": "21-99999-1111"
    },
    "motorista": {
      "nome": "Carla",
      "nota": 4.8
    },
    "origem": "Centro",
    "destino": "Inoã",
    "valor_corrida": 35.50,
    "forma_pagamento": "DigitalCoin"
  }'
```

**O que acontece:**
1. Corrida é salva no MongoDB
2. Mensagem é publicada no RabbitMQ
3. Consumer processa a mensagem
4. Saldo da Carla é atualizado no Redis (+R$ 35,50)

### Teste 3: Consultar saldo do motorista
```bash
curl http://localhost:8000/saldo/carla
```

**Resposta esperada:**
```json
{
  "motorista": "carla",
  "saldo": 135.50,
  "moeda": "BRL"
}
```

### Teste 4: Listar todas as corridas
```bash
curl http://localhost:8000/corridas
```

### Teste 5: Filtrar por forma de pagamento
```bash
curl http://localhost:8000/corridas/DigitalCoin
```

## 🎯 Endpoints disponíveis

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/` | Página inicial |
| GET | `/health` | Verifica status dos serviços |
| POST | `/corridas` | Cria nova corrida |
| GET | `/corridas` | Lista todas as corridas |
| GET | `/corridas/{forma_pagamento}` | Filtra por pagamento |
| GET | `/saldo/{motorista}` | Consulta saldo |

## 🖥️ Acessar dashboards

- **API Docs**: http://localhost:8000/docs
- **RabbitMQ Management**: http://localhost:15672 (user: guest, pass: guest)

## 📊 Variáveis de ambiente (.env)
```env
MONGO_HOST=mongo
MONGO_PORT=27017
MONGO_DB=transflow_db

REDIS_HOST=redis
REDIS_PORT=6379

RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_USER=guest
RABBITMQ_PASS=guest
```

## 🛑 Parar a aplicação
```bash
docker-compose down
```

Para remover volumes também (apaga dados):
```bash
docker-compose down -v
```

## 📁 Estrutura do projeto
```
transflow/
├── src/
│   ├── main.py              # API FastAPI
│   ├── producer.py          # Publicador de mensagens
│   ├── consumer.py          # Consumidor de mensagens
│   ├── database/
│   │   ├── mongo_client.py  # Conexão MongoDB
│   │   └── redis_client.py  # Conexão Redis
│   └── models/
│       └── corrida_model.py # Modelo de dados
├── docker-compose.yml       # Orquestração
├── Dockerfile              # Imagem da aplicação
├── requirements.txt        # Dependências
├── .env                   # Variáveis de ambiente
└── README.md             # Este arquivo
```

## 🐛 Troubleshooting

### Porta já em uso
```bash
# Verificar o que está usando a porta 8000
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Matar o processo ou mudar a porta no docker-compose.yml
```

### Container não inicia
```bash
# Ver logs
docker-compose logs app
docker-compose logs consumer

# Reiniciar containers
docker-compose restart
```

### Banco de dados não conecta
```bash
# Verificar se containers estão rodando
docker-compose ps

# Verificar saúde dos serviços
docker-compose exec mongo mongosh --eval "db.adminCommand('ping')"
docker-compose exec redis redis-cli ping
```

## 👨‍💻 Desenvolvido por

João Victor Oliveira da Silva
Yago Ferreira Correa 
Projeto acadêmico - Engenharia de Software
```

---

## 🎯 **ETAPA 13: Verificação Final da Estrutura**

Antes de rodar, vamos verificar se está tudo no lugar! Sua estrutura deve estar assim:
```
transflow/
│
├── src/
│   ├── main.py
│   ├── producer.py
│   ├── consumer.py
│   ├── database/
│   │   ├── mongo_client.py
│   │   └── redis_client.py
│   └── models/
│       └── corrida_model.py
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env
└── README.md