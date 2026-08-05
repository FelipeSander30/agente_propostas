import asyncio
import sys
import os
from src.agent import agent
from src.rag import knowledge_base
from src.guardrails import input_guardrail, output_guardrail

# CORREÇÃO: Garante que o terminal trate a saída como UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

async def main():
    print("🤖 Agente de Propostas Comerciais de IA")
    print("=" * 50)
    print("Comandos disponíveis:")
    print("  - 'sair'  : Encerrar a conversa")
    print("  - 'reset' : Reiniciar a conversa")
    print("  - 'help'  : Mostrar ajuda")
    print("=" * 50)
    
    # Inicializa a base de conhecimento
    print("\n📚 Carregando base de conhecimento...")
    knowledge_base.build_vectorstore()
    print("✅ Base de conhecimento carregada!\n")
    
    while True:
        user_input = input("\n💬 Você: ").strip()
        
        if not user_input:
            continue
            
        if user_input.lower() == 'sair':
            print("\n👋 Até logo!")
            break
        elif user_input.lower() == 'reset':
            agent.reset_conversation()
            print("\n🔄 Conversa reiniciada!")
            continue
        elif user_input.lower() == 'help':
            print("\n📋 Comandos disponíveis:")
            print("  - 'sair'  : Encerra a conversa")
            print("  - 'reset' : Reiniciar a conversa")
            print("  - 'help'  : Mostra esta ajuda")
            continue
        
        # 🛡️ 1. GUARDRAIL DE INPUT
        input_error = input_guardrail(user_input)
        if input_error:
            print(f"\n🤖 Agente:\n{input_error}")
            continue

        print("\n🤔 Processando...")
        raw_response = await agent.process_message(user_input)
        
        # 🛡️ 2. GUARDRAIL DE OUTPUT
        safe_response = output_guardrail(raw_response)
        
        print(f"\n🤖 Agente:\n{safe_response}")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Encerrado pelo usuário.")
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)