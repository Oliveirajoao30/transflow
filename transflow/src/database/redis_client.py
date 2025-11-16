import redis
import os
from dotenv import load_dotenv

# Carrega variáveis do .env
load_dotenv()

class RedisDB:
    """
    Classe que gerencia a conexão com o Redis.
    Redis é como um cofre super rápido onde guardamos:
    - Saldo dos motoristas
    - Dados que precisamos acessar rapidinho
    """
    
    def __init__(self):
        # Pega configurações do .env
        self.host = os.getenv("REDIS_HOST", "localhost")
        self.port = int(os.getenv("REDIS_PORT", 6379))
        
        # Variável que guardará a conexão
        self.client = None
    
    def connect(self):
        """
        Conecta com o Redis.
        É como abrir o cofre com a chave certa.
        """
        try:
            # Cria a conexão
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                decode_responses=True  # Converte bytes para texto automaticamente
            )
            
            # Testa se funcionou fazendo um PING
            self.client.ping()
            
            print(f"✅ Conectado ao Redis com sucesso! ({self.host}:{self.port})")
            return self.client
            
        except Exception as e:
            print(f"❌ Erro ao conectar no Redis: {e}")
            return None
    
    def set_saldo(self, motorista, valor):
        """
        Define o saldo inicial de um motorista.
        Exemplo: set_saldo("carla", 100)
        """
        if self.client is not None:
            self.client.set(f"saldo:{motorista}", valor)
            print(f"💰 Saldo de {motorista} definido: R$ {valor}")
        else:
            print("❌ Redis não conectado!")
    
    def get_saldo(self, motorista):
        """
        Consulta o saldo de um motorista.
        Retorna o valor ou 0 se não existir.
        """
        if self.client is not None:
            saldo = self.client.get(f"saldo:{motorista}")
            return float(saldo) if saldo else 0.0
        return 0.0
    
    def incrementar_saldo(self, motorista, valor):
        """
        Adiciona dinheiro ao saldo do motorista de forma atômica.
        Atômico = não pode ser interrompido no meio (seguro!)
        
        Exemplo: motorista tinha R$ 100, corrida foi R$ 35.50
                 Novo saldo: R$ 135.50
        """
        if self.client is not None:
            # INCRBYFLOAT é um comando Redis que soma de forma atômica
            novo_saldo = self.client.incrbyfloat(f"saldo:{motorista}", valor)
            print(f"💵 Saldo de {motorista} atualizado: R$ {novo_saldo:.2f}")
            return novo_saldo
        return 0.0
    
    def close(self):
        """
        Fecha a conexão com Redis.
        """
        if self.client is not None:
            self.client.close()
            print("🔒 Conexão com Redis fechada.")

# Instância global
redis_db = RedisDB()