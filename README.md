# 💹 Dólar AI — Sistema Multi-Agente com Azure AI Foundry

## Arquitetura

```
┌──────────────────────────────────────────────────────────────┐
│                    INTERFACE (Streamlit)                      │
│                Chat conversacional + Dashboards               │
└────────────────────────────┬─────────────────────────────────┘
                             │
┌────────────────────────────▼─────────────────────────────────┐
│              AZURE AI FOUNDRY AGENT SERVICE                   │
│         Agente com Function Calling (Tools)                   │
│         Modelo: GPT-4.1 / GPT-4.1-mini                       │
└──┬──────────┬──────────┬──────────┬──────────────────────────┘
   │          │          │          │
   ▼          ▼          ▼          ▼
┌──────┐ ┌──────┐ ┌──────┐ ┌──────────┐
│ Tool │ │ Tool │ │ Tool │ │   Tool   │
│Câmbio│ │Notíc.│ │Macro │ │  Bing    │
│ API  │ │ API  │ │ API  │ │ Grounding│
└──┬───┘ └──┬───┘ └──┬───┘ └────┬─────┘
   │        │        │           │
   ▼        ▼        ▼           ▼
┌──────────────────────────────────────────────────────────────┐
│                    FONTES DE DADOS                            │
│  AwesomeAPI │ NewsAPI │ Alpha Vantage │ Bing Search (Azure)  │
└──────────────────────────────────────────────────────────────┘
```

## Por que Azure AI Foundry?

O **Foundry Agent Service** é a plataforma da Microsoft para construir agentes AI.
Vantagens sobre montar tudo manualmente:

- **Function Calling nativo**: O agente decide QUANDO chamar cada tool
- **Gerenciamento de threads**: Histórico de conversa gerenciado pelo serviço
- **Bing Grounding**: Busca em tempo real integrada (notícias atuais)
- **Tracing/Observabilidade**: Logs e traces via Application Insights
- **Escalabilidade**: Serviço gerenciado, sem se preocupar com infra
- **Modelos atualizados**: GPT-4.1, GPT-4.1-mini, o4-mini disponíveis

## Modelos Disponíveis no Foundry (2025)

| Modelo | Uso Recomendado | Custo Relativo |
|---|---|---|
| **GPT-4.1** | Análise complexa, síntese | Médio-alto |
| **GPT-4.1-mini** | Uso geral, bom custo-benefício | Baixo |
| **o4-mini** | Raciocínio avançado (reasoning) | Médio |
| **GPT-4o** | Multimodal (se quiser gráficos) | Médio |

> **Nota sobre "GPT-5"**: A OpenAI lançou a família GPT-4.1 e os modelos
> "o-series" (o3, o4-mini) como evolução. No Azure Foundry, os modelos mais
> recentes disponíveis são GPT-4.1 e o4-mini. Use `gpt-4.1-mini` para
> melhor custo-benefício neste projeto.

## Pré-requisitos

### 1. Conta Azure (gratuita para começar)
```
https://azure.microsoft.com/free/
```
Crédito de US$200 grátis por 30 dias.

### 2. Criar projeto no Azure AI Foundry
1. Acesse https://ai.azure.com
2. Clique "Create project"
3. Escolha uma região (ex: East US)
4. Deploy do modelo `gpt-4.1-mini` em "Models + Endpoints"
5. Copie o **Project Endpoint** (formato: `https://<resource>.services.ai.azure.com/api/projects/<project>`)

### 3. APIs de dados (gratuitas)
| API | Onde obter | Chave? |
|---|---|---|
| AwesomeAPI | economia.awesomeapi.com.br | Não precisa |
| NewsAPI | newsapi.org/register | Sim (grátis) |
| Alpha Vantage | alphavantage.co/support/#api-key | Sim (grátis) |

### 4. (Opcional) Bing Grounding
Se quiser busca de notícias em tempo real via Bing:
- Crie recurso "Bing Search" no Azure Portal
- Conecte ao projeto no Foundry Management Center

## Setup

```bash
# 1. Clonar o projeto
git clone <repo> && cd dolar-ai-agents

# 2. Criar ambiente virtual
python -m venv venv
source venv/bin/activate     # Linux/Mac
# venv\Scripts\activate      # Windows

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Login no Azure
az login

# 5. Configurar variáveis
cp .env.example .env
# Editar .env com seu endpoint e chaves

# 6. Rodar
streamlit run app.py
```

## Estrutura do Projeto

```
dolar-ai-agents/
├── .env.example
├── requirements.txt
├── app.py                     # Interface Streamlit
├── config.py                  # Configurações
├── foundry_agent.py           # Setup do agente no Foundry
├── tools/
│   ├── __init__.py
│   ├── exchange_tools.py      # Tool: cotação USD/BRL
│   ├── news_tools.py          # Tool: notícias
│   └── macro_tools.py         # Tool: commodities e juros
├── data_sources/
│   ├── __init__.py
│   ├── awesome_api.py         # Client: AwesomeAPI
│   ├── news_api.py            # Client: NewsAPI
│   └── alpha_vantage.py       # Client: Alpha Vantage
└── run_console.py             # Versão terminal (sem Streamlit)
```

## Como Funciona

1. Você faz uma pergunta: *"Dólar vai subir até o fim do mês?"*
2. O **Foundry Agent Service** recebe e analisa a intenção
3. O modelo decide quais **tools** chamar (pode chamar várias!)
4. As tools executam e retornam dados reais das APIs
5. O modelo sintetiza tudo e responde em português
6. Interface mostra resposta + gráficos

A mágica é que o agente **decide sozinho** quais tools usar.
Se você perguntar "quanto tá o dólar?", ele chama só o exchange_tool.
Se perguntar "qual a previsão?", ele chama TODAS as tools.
