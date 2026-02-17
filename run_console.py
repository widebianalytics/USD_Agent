"""
Versão terminal — Para testar sem Streamlit.
Rode com: python run_console.py
"""

from foundry_agent import DolarAIAgent


def main():
    print("=" * 60)
    print("💹 Dólar AI — Análise USD/BRL com Azure AI Foundry")
    print("=" * 60)
    print("Digite suas perguntas. 'sair' para encerrar.\n")

    agent = DolarAIAgent()

    try:
        while True:
            question = input("\n🧑 Você: ").strip()

            if question.lower() in ("sair", "exit", "quit"):
                break

            if question.lower() == "nova":
                agent.new_conversation()
                print("🔄 Nova conversa iniciada!")
                continue

            if not question:
                continue

            print("\n⏳ Analisando...\n")
            response = agent.ask(question)
            print(f"🤖 Analista:\n{response}")

    except KeyboardInterrupt:
        print("\n\n👋 Encerrando...")
    finally:
        agent.cleanup()
        print("✅ Recursos limpos.")


if __name__ == "__main__":
    main()
