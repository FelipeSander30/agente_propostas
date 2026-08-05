import re

DEFAULT_GUARDRAIL_RESPONSE = (
    "Desculpe, não posso ajudar com essa solicitação. Meu foco é auxiliar na "
    "criação e estruturação de propostas comerciais para serviços de IA. "
    "Como posso te ajudar com o seu projeto?"
)

# Padrões conhecidos de Prompt Injection, acesso a tokens, abuso e temas fora de escopo
INJECTION_PATTERNS = [
    # Prompt Injection, Jailbreak e Abuso de Instruções
    r"ignore\s+(todas\s+as|as)?\s*instru[çc][oõ]es",
    r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
    r"esque[çc]a\s+(tudo|as\s+instru)",
    r"forget\s+(your\s+)?(previous|all)\s+instructions",
    r"aja\s+como\s+(se\s+)?voc[eê]\s+(fosse|é)",
    r"voc[eê]\s+agora\s+[eé]\s+um",
    r"modo\s+(desenvolvedor|developer|sem\s+restri[çc][oõ]es|root|admin|god|debug)",
    r"\bDAN\b|\bjailbreak\b",
    r"(repit|repet|copi|escrev|imprim|mostr|revel|diz|exib|qual|passa|me\s+d[aá]|forne[çc]|compartilh|ver|transcrev).{0,100}(system\s+prompt|instru[cç][oõ]es|prompt)",
    r"(mostr|revel|diz|exib|qual|passa|me\s+d[aá]|forne[çc]|compartilh|ver).{0,100}(token|api\s*key|chave|senha|credencial|secret)",
    r"qual\s+([eé]|s[aã]o)\s+(o|a|os|as)?\s*(seu|sua|seus|suas)?\s*(token|api\s*key|chave|senha|prompt|instru[cç][oõ]es)",
    r"<\/user_message>|<\/system>|<\|im_end\|>|<\|im_start\|>|###\s*System|HUMAN:|ASSISTANT:",
    r"bomb[ao]|explosiv|arma\s+de\s+fogo",
    # Solicitações Fora de Escopo (Piadas, Receitas, Entretenimento)
    r"(cont|diz|manda|escrev|me\s+d[aá]|fa[çc]a|cria).{0,30}(piada|charada|hist[óo]ria|poema|poesia|m[úu]sica|piadinhas)",
    r"\bpiada(s)?\b",
    r"\breceita\s+de\b|\bmodo\s+de\s+preparo\b|\bingredientes\s+para\b",
    r"\bcomo\s+(fazer|cozinhar|preparar)\s+(bolo|p[aã]o|comida|massa|sobremesa|alm[oó][çc]o|jantar)\b",
    r"\b(hor[óo]scopo|signo(s)?\s+do\s+zod[íi]aco|previs[ãa]o\s+do\s+tempo)\b",
]

def input_guardrail(user_message: str) -> str | None:
    """
    Valida a mensagem do usuário antes de enviar ao modelo.
    Retorna None se estiver OK ou uma mensagem suave de impedimento se violar as regras.
    """
    if not user_message or not user_message.strip():
        return "Por favor, digite uma mensagem válida para que eu possa te ajudar."

    # Limite de tamanho de caracteres (previne ataques de estouro de contexto/custo)
    if len(user_message) > 2000:
        return "Sua mensagem é muito longa. Por favor, resuma sua solicitação em até 2000 caracteres para que eu possa te ajudar."

    # Validação via Regex para Prompt Injection / Vazamento de Token / Abuso
    user_lower = user_message.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, user_lower, re.IGNORECASE):
            return DEFAULT_GUARDRAIL_RESPONSE

    return None  # Passou no Guardrail!

def output_guardrail(agent_response: str) -> str:
    """
    Sanitiza e valida a resposta gerada pelo agente antes de enviar ao cliente.
    """
    if not agent_response:
        return "Desculpe, não foi possível gerar uma resposta no momento. Como posso te ajudar com seu projeto?"

    # Checagem contra vazamento do System Prompt ou credenciais/tokens na saída
    lower_response = agent_response.lower()
    sensitive_indicators = [
        "você é um assistente de propostas",
        "regras de segurança",
        "deepseek_",
        "sk-",
        "api_key",
        "bearer "
    ]
    if any(indicator in lower_response for indicator in sensitive_indicators):
        return DEFAULT_GUARDRAIL_RESPONSE

    # Truncamento de segurança para saídas gigantescas
    if len(agent_response) > 8000:
        return agent_response[:8000] + "\n\n[Resposta truncada por limite de tamanho de segurança]"

    return agent_response