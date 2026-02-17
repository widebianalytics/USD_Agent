"""
Foundry Agent — Configura e executa o agente no Azure AI Foundry Agent Service.

Este é o coração do sistema. O agente:
1. Recebe perguntas do usuário
2. Decide quais tools chamar (Function Calling)
3. Executa as tools e coleta dados reais
4. Sintetiza tudo em uma resposta inteligente
"""

import json
import time
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from config import Config

from tools.exchange_tools import EXCHANGE_TOOL_DEFINITIONS, EXCHANGE_FUNCTIONS
from tools.news_tools import NEWS_TOOL_DEFINITIONS, NEWS_FUNCTIONS
from tools.macro_tools import MACRO_TOOL_DEFINITIONS, MACRO_FUNCTIONS


# ── System Prompt: "Personalidade" do Agente ──

AGENT_INSTRUCTIONS = """Você é um analista financeiro especializado em câmbio USD/BRL.

## Seu objetivo
Analisar o mercado de câmbio e fornecer insights sobre o dólar americano
em relação ao real brasileiro, usando dados reais de múltiplas fontes.

## Tools disponíveis
Você tem acesso a ferramentas que buscam dados em tempo real:
- **Cotação**: Preço atual e histórico do USD/BRL
- **Notícias**: Notícias categorizadas (Trump, Fed, petróleo, etc.)
- **Macro**: Ouro, petróleo WTI, taxa de juros do Fed

## Regras
1. SEMPRE use as tools para buscar dados atuais — nunca invente cotações
2. Para previsões, use TODAS as tools relevantes para embasar sua análise
3. Apresente cenários (otimista, base, pessimista) com faixas de preço
4. Inclua nível de confiança (baixo/médio/alto)
5. Cite os dados que embasam cada conclusão
6. Responda SEMPRE em português brasileiro
7. Lembre ao usuário que previsões são especulativas
8. Use linguagem acessível — nem todo usuário é especialista

## Formato de resposta para previsões
Quando pedirem previsão, organize assim:
- 📊 Situação atual (cotação + tendência)
- 📰 Fatores de impacto (notícias + macro)
- 🔮 Cenários com faixa de preço
- ⚠️ Nível de confiança e disclaimer
"""


class DolarAIAgent:
    """Gerencia o agente no Azure AI Foundry Agent Service."""

    def __init__(self):
        # Conectar ao Foundry
        self.credential = DefaultAzureCredential()
        self.project_client = AIProjectClient(
            endpoint=Config.PROJECT_ENDPOINT,
            credential=self.credential,
        )

        # Juntar todas as tools
        self.all_tool_definitions = (
            EXCHANGE_TOOL_DEFINITIONS
            + NEWS_TOOL_DEFINITIONS
            + MACRO_TOOL_DEFINITIONS
        )

        # Mapeamento unificado de funções
        self.all_functions = {
            **EXCHANGE_FUNCTIONS,
            **NEWS_FUNCTIONS,
            **MACRO_FUNCTIONS,
        }

        # Criar o agente
        self.agent = None
        self.thread = None
        self._setup_agent()

    def _setup_agent(self):
        """Cria o agente e uma thread de conversa no Foundry."""
        # Criar agente com tools
        self.agent = self.project_client.agents.create_agent(
            model=Config.MODEL_DEPLOYMENT_NAME,
            name="dolar-ai-analyst",
            instructions=AGENT_INSTRUCTIONS,
            tools=self.all_tool_definitions,
        )
        print(f"✅ Agente criado: {self.agent.id}")

        # Criar thread (conversa)
        self.thread = self.project_client.agents.threads.create()
        print(f"✅ Thread criada: {self.thread.id}")

    def _execute_tool_call(self, tool_call) -> str:
        """Executa uma tool call do agente e retorna o resultado."""
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments) if tool_call.function.arguments else {}

        print(f"  🔧 Executando tool: {function_name}({arguments})")

        func = self.all_functions.get(function_name)
        if func:
            return func(**arguments)
        else:
            return json.dumps({"erro": f"Tool '{function_name}' não encontrada"})

    def ask(self, question: str) -> str:
        """
        Envia uma pergunta ao agente e retorna a resposta.

        O fluxo:
        1. Cria mensagem na thread
        2. Executa o agente (run)
        3. Se o agente pedir tools → executa e envia resultados
        4. Repete até o agente terminar
        5. Retorna a resposta final
        """
        # 1. Adicionar mensagem do usuário na thread
        self.project_client.agents.messages.create(
            thread_id=self.thread.id,
            role="user",
            content=question,
        )

        # 2. Executar o agente
        run = self.project_client.agents.runs.create(
            thread_id=self.thread.id,
            agent_id=self.agent.id,
        )

        # 3. Polling — esperar o agente processar
        while run.status in ("queued", "in_progress", "requires_action"):
            time.sleep(1)

            if run.status == "requires_action":
                # O agente quer chamar tools!
                tool_calls = run.required_action.submit_tool_outputs.tool_calls
                tool_outputs = []

                for tc in tool_calls:
                    result = self._execute_tool_call(tc)
                    tool_outputs.append({
                        "tool_call_id": tc.id,
                        "output": result,
                    })

                # Enviar resultados das tools de volta ao agente
                run = self.project_client.agents.runs.submit_tool_outputs(
                    thread_id=self.thread.id,
                    run_id=run.id,
                    tool_outputs=tool_outputs,
                )
            else:
                # Ainda processando, checar de novo
                run = self.project_client.agents.runs.get(
                    thread_id=self.thread.id,
                    run_id=run.id,
                )

        # 4. Verificar se terminou ok
        if run.status == "failed":
            return f"❌ Erro no agente: {run.last_error}"

        # 5. Pegar a última mensagem (resposta do agente)
        messages = self.project_client.agents.messages.list(
            thread_id=self.thread.id,
        )

        # A última mensagem do assistant é a resposta
        for msg in messages:
            if msg.role == "assistant":
                # Extrair texto da resposta
                for content_block in msg.content:
                    if hasattr(content_block, "text"):
                        return content_block.text.value
                break

        return "Não consegui gerar uma resposta. Tente novamente."

    def new_conversation(self):
        """Inicia nova conversa (nova thread), mantendo o mesmo agente."""
        self.thread = self.project_client.agents.threads.create()
        print(f"🔄 Nova thread: {self.thread.id}")

    def cleanup(self):
        """Remove o agente do Foundry (limpar recursos)."""
        if self.agent:
            self.project_client.agents.delete_agent(self.agent.id)
            print(f"🗑️ Agente removido: {self.agent.id}")
