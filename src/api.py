from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.agent import ProposalAgent  # Importamos a classe em vez da instância global
from src.rag import knowledge_base
from src.guardrails import input_guardrail, output_guardrail  # Importação dos Guardrails
from contextlib import asynccontextmanager
import uvicorn

# 1. Gerenciador de ciclo de vida (Lifespan)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Executa no startup da aplicação
    knowledge_base.build_vectorstore()
    yield
    # Código aqui executaria no shutdown (se necessário)

app = FastAPI(title="Agente de Propostas de IA", lifespan=lifespan)

# Origens permitidas para requisições do Frontend
origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
]

# Configuração de CORS atualizada
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    # 🛡️ 1. GUARDRAIL DE INPUT
    # Valida a mensagem antes de buscar sessão ou processar no agente
    input_error = input_guardrail(request.message)
    if input_error:
        # Retorna a mensagem suave diretamente como resposta do assistente
        return MessageResponse(
            response=input_error,
            session_id=request.session_id
        )

    try:
        # Recupera o agente exclusivo daquela sessão/usuário
        session_agent = get_agent_for_session(request.session_id)
        
        # Processa a mensagem com o agente
        raw_response = await session_agent.process_message(request.message)

        # 🛡️ 2. GUARDRAIL DE OUTPUT
        # Sanitiza e valida a resposta antes de enviar ao cliente
        safe_response = output_guardrail(raw_response)

        return MessageResponse(
            response=safe_response,
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)