# 🛡️ Proteção defensiva para o SQLite3
# Se estiver no Linux/Codespaces ele usa pysqlite3. No Antigravity/Windows ele ignora sem dar erro.
try:
    import sys
    import pysqlite3
    sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except ImportError:
    pass

import os
from typing import List, Dict
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma

# Atualizado para o pacote oficial recente do LangChain
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

from config.settings import settings

class KnowledgeBase:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL
        )
        self.vectorstore_path = os.path.join(settings.DATA_PATH, "vectorstore")
        self.vectorstore = None
        
    def load_documents(self, directory_path: str = None):
        """Carrega documentos da pasta de conhecimento"""
        if not directory_path:
            directory_path = settings.KNOWLEDGE_PATH
            
        # Garante que a pasta existe antes de tentar ler dela
        os.makedirs(directory_path, exist_ok=True)
            
        # Carrega todos os arquivos .txt da pasta
        loader = DirectoryLoader(
            directory_path,
            glob="**/*.txt",
            loader_cls=TextLoader
        )
        documents = loader.load()
        
        # Se a pasta estiver vazia, evita que o splitter quebre
        if not documents:
            return []
        
        # Divide em chunks menores
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks = text_splitter.split_documents(documents)
        return chunks
    
    def build_vectorstore(self, force_rebuild: bool = False):
        """Constrói ou carrega o banco de dados vetorial"""
        if not force_rebuild and os.path.exists(self.vectorstore_path):
            # Carrega existente
            self.vectorstore = Chroma(
                persist_directory=self.vectorstore_path,
                embedding_function=self.embeddings
            )
            return self.vectorstore
        
        # Constrói novo
        chunks = self.load_documents()
        
        # Caso não haja documentos iniciais, cria um banco vazio seguro
        if not chunks:
            self.vectorstore = Chroma(
                persist_directory=self.vectorstore_path,
                embedding_function=self.embeddings
            )
            return self.vectorstore

        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            persist_directory=self.vectorstore_path
        )
        return self.vectorstore
    
    def search(self, query: str, k: int = 3) -> List[Dict]:
        """Busca documentos relevantes para a consulta"""
        if not self.vectorstore:
            self.build_vectorstore()
            
        # Evita quebrar se o banco foi iniciado totalmente vazio
        try:
            results = self.vectorstore.similarity_search(query, k=k)
        except Exception:
            return []
            
        return [{"content": doc.page_content, "metadata": doc.metadata} for doc in results]
    
    def add_document(self, content: str, metadata: Dict = None):
        """Adiciona um novo documento à base de conhecimento"""
        if not self.vectorstore:
            self.build_vectorstore()
            
        from langchain.schema import Document
        doc = Document(page_content=content, metadata=metadata or {})
        self.vectorstore.add_documents([doc])

# Instância global
knowledge_base = KnowledgeBase()