# Assistente Aeroportuário Inteligente — TP3

Projeto acadêmico da disciplina **Desenvolvimento de Data-Driven Apps com Python**.

## 1. Problema e objetivo

Passageiros precisam consultar informações como status de voos e serviços disponíveis no aeroporto. O objetivo deste protótipo é demonstrar como um agente com LLM pode interpretar perguntas em linguagem natural, selecionar ferramentas Python e utilizar o histórico da conversa para responder de forma contextualizada.

**Público-alvo:** passageiros e profissionais de atendimento aeroportuário, em um cenário demonstrativo.

> Aviso: todas as informações de voos e serviços presentes neste protótipo são simuladas. Não utilize o programa para decisões reais de viagem.

## 2. Funcionalidades

- Consulta de status, origem, destino, terminal e portão por código de voo.
- Consulta de serviços em Lisboa, Porto e Zurique.
- Agente LangChain com ciclo de decisão, ação e observação (ReAct).
- Memória de curto prazo da conversa com `InMemorySaver`.
- Interface simples de linha de comando.
- Testes locais das ferramentas sem necessidade de chamar o LLM.

## 3. Ferramentas (tools)

1. `consultar_status_voo(codigo_voo)`: pesquisa a base demonstrativa de voos.
2. `consultar_servicos_aeroporto(aeroporto, necessidade)`: pesquisa serviços por aeroporto e necessidade.

O agente utiliza as descrições das ferramentas para decidir quando acioná-las. O resultado retornado pela ferramenta é a observação usada para formular a resposta.

## 4. Tecnologias

- Python
- LangChain (`create_agent` e `@tool`)
- LangChain OpenAI (`ChatOpenAI`) com endpoint compatível da Groq
- LangGraph (`InMemorySaver`) para memória de curto prazo
- python-dotenv para carregar a variável de ambiente

## 5. Instalação e execução

Recomendado: Python 3.10 ou superior.

### Windows / PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edite o arquivo `.env` e substitua o valor de exemplo pela sua chave Groq:

```env
GROQ_API_KEY=SUA_CHAVE_GROQ
```

Execute:

```powershell
python assistente_aeroportuario_tp3.py
```

Para encerrar, digite `sair`. Para reiniciar o histórico da conversa, digite `limpar`.

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edite `.env` com sua chave Groq e execute:

```bash
python assistente_aeroportuario_tp3.py
```

## 6. Testes e casos de uso

Execute os testes das ferramentas sem consumir chamadas do modelo:

```bash
python assistente_aeroportuario_tp3.py --test
```

Casos cobertos pelos testes locais:

| Caso | Resultado esperado |
|---|---|
| Consultar LH123 | Dados simulados do voo encontrados |
| Consultar XX000 | Mensagem de voo não encontrado |
| Consultar farmácia no Porto | Serviço correspondente encontrado |
| Consultar aeroporto sem cadastro | Mensagem informando ausência de dados |

### Teste conversacional sugerido

1. Pergunte: “Qual é o status do voo LH123?”
2. Em seguida: “Qual é o portão desse voo?”

A segunda pergunta permite observar o uso do contexto da conversa. Outros exemplos: “Quais serviços existem no aeroporto do Porto?” e “Tem farmácia nesse aeroporto?”.

Os testes automatizados verificam diretamente as ferramentas. A conversa real depende de uma chave Groq válida, conexão com a internet e disponibilidade do modelo.

## 7. Como o agente facilita o trabalho

Sem o agente, o atendente precisaria identificar manualmente a intenção, localizar a informação na tabela adequada, interpretar o resultado e relacioná-lo às perguntas anteriores. Com o agente, o usuário pode perguntar em linguagem natural; o modelo escolhe uma ferramenta, recebe a observação e formula uma resposta contextualizada. A memória permite que perguntas subsequentes usem o contexto anterior.

## 8. Limitações e melhorias futuras

- Dados totalmente simulados e limitados a poucos voos e aeroportos.
- Memória mantida apenas em RAM durante a execução; é perdida ao encerrar o programa.
- Uma versão futura poderia consultar APIs oficiais e utilizar persistência de histórico.
- As respostas do LLM devem ser verificadas; não substituem informações oficiais.

## 9. Segurança

- Nunca publique o arquivo `.env` ou sua chave Groq.
- O arquivo `.env` está incluído no `.gitignore`.
- O arquivo `.env.example` contém somente um valor ilustrativo.

## 10. Referências

- Material didático da disciplina: Etapa 4 — Introdução ao framework LangChain.
- Material didático da disciplina: Etapa 5 — Tarefas complexas com Chains e LLMs.
- Material didático da disciplina: Etapa 6 — ReAct e memória conversacional com LangChain.
- Material didático da disciplina: Etapa 7 — Aplicações em ciência de dados I.
- OpenAI / ChatGPT: apoio à elaboração e revisão do código e da documentação.

