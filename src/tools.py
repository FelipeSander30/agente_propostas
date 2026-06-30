from typing import Dict, List, Any
from datetime import datetime
from src.rag import knowledge_base

class AgentTools:
    @staticmethod
    def search_knowledge(query: str) -> List[Dict]:
        """Busca informações na base de conhecimento da empresa"""
        results = knowledge_base.search(query, k=3)
        return results
    
    @staticmethod
    def calculate_budget(project_type: str, complexity: str, duration_weeks: int) -> Dict:
        """Calcula orçamento baseado no tipo de projeto"""
        # Tabela de preços base
        price_table = {
            "chatbot": {"baixo": 5000, "medio": 15000, "alto": 40000},
            "analise_dados": {"baixo": 10000, "medio": 30000, "alto": 80000},
            "automacao": {"baixo": 8000, "medio": 25000, "alto": 60000},
            "llm_fine_tuning": {"baixo": 20000, "medio": 50000, "alto": 120000},
            "visao_computacional": {"baixo": 15000, "medio": 40000, "alto": 90000}
        }
        
        base_price = price_table.get(project_type, {}).get(complexity, 20000)
        
        # Ajuste por duração
        duration_factor = 1 + (duration_weeks - 4) * 0.05 if duration_weeks > 4 else 1
        total = base_price * duration_factor
        
        return {
            "base_price": base_price,
            "duration_weeks": duration_weeks,
            "total": round(total, 2),
            "breakdown": {
                "desenvolvimento": round(total * 0.6, 2),
                "implantacao": round(total * 0.2, 2),
                "treinamento": round(total * 0.1, 2),
                "suporte": round(total * 0.1, 2)
            }
        }
    
    @staticmethod
    def generate_proposal(client_name: str, project_description: str, 
                          selected_services: List[str], budget: Dict) -> str:
        """Gera uma proposta comercial formatada"""
        today = datetime.now().strftime("%d/%m/%Y")
        
        # CORREÇÃO: Cria a lista formatada fora da f-string para evitar o SyntaxError
        services_list = "\n".join(f"- {service}" for service in selected_services)
        
        proposal = f"""
# PROPOSTA COMERCIAL - {client_name}

**Data:** {today}

## 1. Resumo Executivo
{project_description}

## 2. Escopo do Projeto
Serviços selecionados:
{services_list}

## 3. Investimento
Valor Total: **R$ {budget['total']:,.2f}**

### Detalhamento:
- Desenvolvimento: R$ {budget['breakdown']['desenvolvimento']:,.2f}
- Implantação: R$ {budget['breakdown']['implantacao']:,.2f}
- Treinamento: R$ {budget['breakdown']['treinamento']:,.2f}
- Suporte: R$ {budget['breakdown']['suporte']:,.2f}

## 4. Cronograma
Duração estimada: {budget['duration_weeks']} semanas

## 5. Próximos Passos
Para aceitar esta proposta, entre em contato conosco.

---
*Esta proposta é válida por 15 dias.*
"""
        return proposal

# Instância global para uso no agente
tools = AgentTools()