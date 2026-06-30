from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.agent import ProposalAgent  # Importamos a classe em vez da instância global
from src.rag import knowledge_base
from contextlib import asynccontextmanager
import uvicorn

# 1. Gerenciador de ciclo de vida (Lifespan) substituindo o on_event antigo
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Executa no startup da aplicação
    knowledge_base.build_vectorstore()
    yield
    # Código aqui executaria no shutdown (se necessário)

app = FastAPI(title="Agente de Propostas de IA", lifespan=lifespan)

# Dicionário em memória para isolar o histórico de cada cliente/sessão
sessions = {}

def get_agent_for_session(session_id: str) -> ProposalAgent:
    """Retorna ou cria uma instância isolada do agente para o ID da sessão informado"""
    if session_id not in sessions:
        sessions[session_id] = ProposalAgent()
    return sessions[session_id]

class MessageRequest(BaseModel):
    message: str
    session_id: str = "default"

class MessageResponse(BaseModel):
    response: str
    session_id: str

@app.post("/chat", response_model=MessageResponse)
async def chat(request: MessageRequest):
    try:
        # Recupera o agente exclusivo daquela sessão/usuário
        session_agent = get_agent_for_session(request.session_id)
        
        response = await session_agent.process_message(request.message)
        return MessageResponse(
            response=response,
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)