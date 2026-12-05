# TP3 — Assistente Aeroportuário Inteligente

## Problema e objetivo
Aplicação simples de linha de comando que demonstra como um agente com LLM pode apoiar passageiros na consulta de informações aeroportuárias. O público-alvo são passageiros que precisam consultar informações básicas sobre voos e serviços.

**Importante:** todos os registros de voos e serviços incluídos no protótipo são simulados. A aplicação não consulta operações em tempo real e não deve ser utilizada para decisões reais de viagem.

## Funcionalidades
- Consulta demonstrativa de status, origem, destino, terminal e portão de voos.
- Consulta demonstrativa de serviços em Lisboa, Porto e Zurique.
- Agente LangChain com ferramentas (`@tool`) e execução ReAct via `create_agent`.
- Memória conversacional de curto prazo com `InMemorySaver`.
- Interface de linha de comando.

## Tecnologias
Python, LangChain, LangChain Core, LangChain OpenAI, LangGraph e endpoint OpenAI-compatible da Groq.

## Instalação
No terminal integrado do VS Code:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -U langchain langchain-core langchain-openai langgraph
$env:GROQ_API_KEY="SUA_CHAVE_GROQ"
python assistente_aeroportuario_tp3.py
```

A chave deve ser configurada como variável de ambiente. Não a coloque no código nem a envie ao GitHub.

## Casos de teste
Execute `python assistente_aeroportuario_tp3.py --test`. Os testes verificam:
1. Consulta de voo existente (`LH123`).
2. Tratamento de código de voo inexistente.
3. Consulta de serviço por aeroporto e necessidade (farmácia no Porto).
4. Tratamento de aeroporto sem dados.

Os testes locais das ferramentas não exigem chave da Groq. A conversa com o agente exige conexão à internet, chave válida e dependências instaladas.

## Exemplos para testar a conversa
- `Qual é o status do voo LH123?`
- `E qual é o portão desse voo?` (avalia o uso do histórico)
- `Quais serviços existem no aeroporto do Porto?`
- `Tem farmácia nesse aeroporto?` (avalia o uso do histórico)

## ReAct, memória e comparação com processo manual
O agente recebe a pergunta, decide se precisa consultar uma ferramenta, executa a função Python, observa o resultado e formula a resposta. Esse ciclo de decisão, ação e observação caracteriza o padrão ReAct. O `InMemorySaver` mantém as mensagens associadas ao mesmo `thread_id` durante a execução do programa.

Sem o agente, o atendente precisaria identificar manualmente qual consulta realizar, pesquisar a informação, relacioná-la à pergunta e manter o contexto da conversa. A aplicação reúne essas etapas em uma interface única. O protótipo, entretanto, usa dados fictícios e não substitui sistemas oficiais.

## Uso de IA e referências
- OpenAI. ChatGPT (GPT-6), utilizado como apoio à estruturação e revisão do código e da documentação, em 05/12/2026.
- Materiais didáticos da disciplina *Desenvolvimento de Data-Driven Apps com Python*: Etapa 4 (LangChain), Etapa 5 (Chains e Tools), Etapa 6 (ReAct e memória conversacional) e Etapa 7 (aplicações com agentes).
- Documentação oficial do LangChain: https://docs.langchain.com/
- Documentação da Groq: https://console.groq.com/docs/
