# Usa Python 3.11 como base
FROM python:3.11-slim

# Define o diretório de trabalho dentro do container
WORKDIR /app

# Copia o arquivo de dependências
COPY requirements.txt .

# Instala as dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copia todo o código fonte para dentro do container
COPY . .

# Adiciona o diretório /app ao PYTHONPATH
ENV PYTHONPATH=/app

# Expõe a porta 8000 (onde a API vai rodar)
EXPOSE 8000

# Comando padrão (será sobrescrito pelo docker-compose)
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]