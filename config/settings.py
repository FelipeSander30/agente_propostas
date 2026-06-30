import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # API DeepSeek
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
    MODEL_NAME = os.getenv("MODEL_NAME", "deepseek-chat")
    
    # Embeddings
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-mpnet-base-v2")
    
    # Paths
    DATA_PATH = "data/"
    KNOWLEDGE_PATH = "data/conhecimento/"
    OUTPUTS_PATH = "outputs/"
    
    # Configurações do Agente
    TEMPERATURE = 0.7
    MAX_TOKENS = 4000
    
    # Ferramentas disponíveis
    AVAILABLE_TOOLS = ["search_knowledge", "calculate_budget", "generate_proposal"]

settings = Settings()