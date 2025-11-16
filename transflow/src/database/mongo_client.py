from pymongo import MongoClient
import os
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

class MongoDB:
    """
    Classe que gerencia a conexão com o MongoDB.
    Pense nela como um "gerente" que cuida do nosso caderno de corridas.
    """
    
    def __init__(self):
        # Pega as informações de conexão do arquivo .env
        self.host = os.getenv("MONGO_HOST", "localhost")
        self.port = int(os.getenv("MONGO_PORT", 27017))
        self.database_name = os.getenv("MONGO_DB", "transflow_db")
        
        # Cria a conexão (ainda não conectou de verdade)
        self.client = None
        self.db = None
    
    def connect(self):
        """
        Método que realmente conecta com o MongoDB.
        É como abrir o caderno para começar a usar.
        """
        try:
            # Monta o endereço completo do MongoDB
            connection_string = f"mongodb://{self.host}:{self.port}/"
            
            # Conecta de verdade
            self.client = MongoClient(connection_string)
            
            # Seleciona qual "caderno" (database) vamos usar
            self.db = self.client[self.database_name]
            
            # Testa se a conexão funcionou
            self.client.server_info()
            
            print(f"✅ Conectado ao MongoDB com sucesso! Database: {self.database_name}")
            return self.db
            
        except Exception as e:
            print(f"❌ Erro ao conectar no MongoDB: {e}")
            return None
    
    def get_collection(self, collection_name):
        """
        Pega uma "página específica" do caderno.
        Por exemplo: a página de "corridas"
        """
        if self.db is not None:
            return self.db[collection_name]
        else:
            print("❌ Banco de dados não está conectado!")
            return None
    
    def close(self):
        """
        Fecha a conexão com o MongoDB.
        É como fechar o caderno quando terminar de usar.
        """
        if self.client:
            self.client.close()
            print("📕 Conexão com MongoDB fechada.")

# Cria uma instância global que será usada em todo o projeto
mongodb = MongoDB()