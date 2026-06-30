# config/prompts.py ou src/prompts.py

INITIAL_QUESTION_PROMPT = """
Faça uma pergunta estratégica para entender melhor as necessidades do cliente sobre serviços de IA.

Considere perguntar sobre:
- Qual problema o cliente quer resolver
- Qual o volume de dados disponível
- Qual o orçamento estimado
- Qual o prazo esperado
- Se já possui infraestrutura de dados

Seja profissional e demonstre interesse genuíno em ajudar.
"""

PROPOSAL_STRUCTURE_PROMPT = """
Gere uma proposta comercial estruturada contendo:

1. **Resumo Executivo**: Visão geral do projeto e benefícios
2. **Escopo do Projeto**: Detalhamento dos serviços
3. **Cronograma**: Etapas e prazos
4. **Investimento**: Valores detalhados
5. **Equipe Envolvida**: Recursos necessários
6. **Próximos Passos**: Como proceder para aceitação

Use linguagem profissional e persuasiva.
"""

BUDGET_JUSTIFICATION_PROMPT = """
Justifique o orçamento proposto com base em:
- Complexidade técnica do projeto
- Tempo estimado de desenvolvimento
- Especialização necessária
- Valor entregue para o negócio do cliente
- Comparação com mercado
"""