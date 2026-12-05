# -*- coding: utf-8 -*-
"""
TP3 - Assistente Aeroportuario Inteligente
Disciplina: Desenvolvimento de Data-Driven Apps com Python

Problema:
Assistente de terminal para responder perguntas simples sobre voos e servicos
aeroportuarios. Os dados deste prototipo sao SIMULADOS e servem apenas para
demonstrar a integracao de tools, agente ReAct e memoria conversacional.

Tecnologias:
- LangChain (create_agent e @tool)
- ChatOpenAI conectado ao endpoint OpenAI-compatible da Groq
- LangGraph InMemorySaver para memoria de curto prazo
- Interface de linha de comando

Instalacao:
    pip install -r requirements.txt

PowerShell:
    Copy-Item .env.example .env
    # Edite .env e informe sua chave Groq
    python assistente_aeroportuario_tp3.py

Testes das ferramentas (sem chave de API):
    python assistente_aeroportuario_tp3.py --test
"""

import os
import sys

from dotenv import load_dotenv
from langchain_core.tools import tool

# Carrega as variaveis definidas no arquivo .env.
load_dotenv()


# ---------------------------------------------------------------------------
# 1. BASE DE DADOS SIMULADA
# Em um projeto real, estes dados viriam de uma API ou banco de dados.
# ---------------------------------------------------------------------------

VOOS = {
    "LH123": {
        "companhia": "Lufthansa",
        "origem": "Frankfurt",
        "destino": "Lisboa",
        "status": "No horario",
        "terminal": "1",
        "portao": "A12",
    },
    "LX456": {
        "companhia": "SWISS",
        "origem": "Zurique",
        "destino": "Porto",
        "status": "Atrasado - 30 minutos",
        "terminal": "2",
        "portao": "B08",
    },
    "TP789": {
        "companhia": "TAP Air Portugal",
        "origem": "Porto",
        "destino": "Paris",
        "status": "Embarque iniciado",
        "terminal": "1",
        "portao": "C15",
    },
}

SERVICOS = {
    "lisboa": [
        "Balcao de informacoes: Terminal 1, area publica.",
        "Assistencia a mobilidade reduzida: solicite no balcao da companhia.",
        "Farmacia: Terminal 1, apos o controle de seguranca.",
        "Restaurantes: areas de embarque dos Terminais 1 e 2.",
    ],
    "porto": [
        "Balcao de informacoes: piso de partidas.",
        "Assistencia a mobilidade reduzida: solicite no balcao da companhia.",
        "Farmacia: zona publica, piso de partidas.",
        "Restaurantes: zona publica e area de embarque.",
    ],
    "zurique": [
        "Balcao de informacoes: Airport Center.",
        "Assistencia a mobilidade reduzida: solicite com antecedencia a companhia.",
        "Farmacia: Airport Center.",
        "Restaurantes: Airside Center e Airport Center.",
    ],
}


# ---------------------------------------------------------------------------
# 2. TOOLS - funcoes Python disponibilizadas ao agente
# ---------------------------------------------------------------------------

@tool
def consultar_status_voo(codigo_voo: str) -> str:
    """Consulta status, origem, destino, terminal e portao de um voo.
    Use quando o passageiro informar um codigo de voo, por exemplo LH123.
    Os dados retornados sao simulados para fins academicos.
    """
    codigo = codigo_voo.strip().upper()
    voo = VOOS.get(codigo)

    if not voo:
        return (
            f"Voo {codigo} nao encontrado na base demonstrativa. "
            "Consulte a companhia aerea ou os paineis oficiais do aeroporto."
        )

    return (
        f"Voo: {codigo}\n"
        f"Companhia: {voo['companhia']}\n"
        f"Origem: {voo['origem']}\n"
        f"Destino: {voo['destino']}\n"
        f"Status: {voo['status']}\n"
        f"Terminal: {voo['terminal']}\n"
        f"Portao: {voo['portao']}\n"
        "ATENCAO: informacoes simuladas, nao representam operacao em tempo real."
    )


@tool
def consultar_servicos_aeroporto(aeroporto: str, necessidade: str = "") -> str:
    """Consulta servicos disponiveis em Lisboa, Porto ou Zurique.
    Informe o aeroporto e, opcionalmente, a necessidade do passageiro
    (por exemplo farmacia, alimentacao ou mobilidade reduzida).
    Os dados sao simulados para fins academicos.
    """
    local = aeroporto.strip().lower()
    servicos = SERVICOS.get(local)

    if not servicos:
        return (
            f"Nao ha dados demonstrativos para {aeroporto}. "
            "Consulte o site oficial do aeroporto."
        )

    if necessidade.strip():
        termo = necessidade.lower()
        encontrados = [item for item in servicos if termo in item.lower()]
        if encontrados:
            servicos = encontrados

    return (
        f"Servicos em {aeroporto.title()}:\n- "
        + "\n- ".join(servicos)
        + "\nATENCAO: informacoes simuladas; confirme os servicos nos canais oficiais."
    )


# ---------------------------------------------------------------------------
# 3. CONFIGURACAO DO LLM E DO AGENTE REACT
# ---------------------------------------------------------------------------

def criar_agente():
    """Cria o agente LangChain e ativa memoria em RAM por conversa."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "A variavel GROQ_API_KEY nao foi encontrada. "
            "Configure sua chave no arquivo .env."
        )

    from langchain_openai import ChatOpenAI
    from langchain.agents import create_agent
    from langgraph.checkpoint.memory import InMemorySaver

    modelo = ChatOpenAI(
        model="openai/gpt-oss-20b",
        temperature=0,
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    memoria = InMemorySaver()

    agente = create_agent(
        model=modelo,
        tools=[consultar_status_voo, consultar_servicos_aeroporto],
        system_prompt=(
            "Voce e um assistente virtual de informacoes aeroportuarias. "
            "Responda sempre em portugues, com clareza e cordialidade. "
            "Use as ferramentas quando a pergunta exigir consultar voos ou "
            "servicos. Explique o resultado com base na observacao retornada "
            "pela ferramenta. Nunca invente status, portoes ou servicos. "
            "Os dados das ferramentas sao simulados: informe isso sempre que "
            "apresentar dados consultados. Se nao souber, oriente o passageiro "
            "a confirmar nos canais oficiais do aeroporto ou da companhia. "
            "Use o historico da conversa para compreender referencias como "
            "'meu voo', 'esse aeroporto' ou 'e la?'. Nao solicite nem exponha "
            "dados pessoais sensiveis."
        ),
        checkpointer=memoria,
    )
    return agente


# ---------------------------------------------------------------------------
# 4. INTERFACE DE LINHA DE COMANDO E MEMORIA CONVERSACIONAL
# ---------------------------------------------------------------------------

def executar_chat():
    print("=" * 64)
    print("ASSISTENTE AEROPORTUARIO INTELIGENTE - TP3")
    print("Consulte voos e servicos (base demonstrativa/simulada).")
    print("Digite 'sair' para encerrar ou 'limpar' para reiniciar a conversa.")
    print("=" * 64)

    try:
        agente = criar_agente()
    except (EnvironmentError, ImportError) as erro:
        print(f"Erro na configuracao: {erro}")
        return

    config = {"configurable": {"thread_id": "conversa-passageiro-1"}}

    while True:
        try:
            pergunta = input("\nPassageiro: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAtendimento encerrado.")
            break

        if not pergunta:
            continue
        if pergunta.lower() in {"sair", "exit", "quit"}:
            print("Assistente: Obrigado por utilizar o assistente. Boa viagem!")
            break
        if pergunta.lower() == "limpar":
            config = {
                "configurable": {
                    "thread_id": "conversa-passageiro-" + os.urandom(4).hex()
                }
            }
            print("Assistente: Historico reiniciado. Como posso ajudar?")
            continue

        try:
            resultado = agente.invoke(
                {"messages": [{"role": "user", "content": pergunta}]},
                config=config,
            )
            resposta = resultado["messages"][-1].content
            print(f"\nAssistente: {resposta}")
        except Exception as erro:
            print(
                "\nNao foi possivel obter uma resposta do agente. "
                f"Verifique a conexao, a chave da API e tente novamente. Detalhe: {erro}"
            )


# ---------------------------------------------------------------------------
# 5. TESTES SIMPLES DAS TOOLS - independentes do LLM
# ---------------------------------------------------------------------------

def executar_testes():
    """Valida as duas ferramentas sem consumir chamadas da API."""
    print("Executando testes locais das ferramentas...")

    resultado_voo = consultar_status_voo.invoke({"codigo_voo": "LH123"})
    assert "Frankfurt" in resultado_voo
    assert "Lisboa" in resultado_voo
    assert "simuladas" in resultado_voo.lower()
    print("[OK] consulta de voo conhecido")

    resultado_inexistente = consultar_status_voo.invoke({"codigo_voo": "XX000"})
    assert "nao encontrado" in resultado_inexistente.lower()
    print("[OK] tratamento de voo inexistente")

    resultado_servico = consultar_servicos_aeroporto.invoke(
        {"aeroporto": "Porto", "necessidade": "farmacia"}
    )
    assert "Farmacia" in resultado_servico
    print("[OK] consulta de servico por aeroporto e necessidade")

    resultado_aeroporto = consultar_servicos_aeroporto.invoke(
        {"aeroporto": "Aeroporto Desconhecido", "necessidade": ""}
    )
    assert "Nao ha dados" in resultado_aeroporto
    print("[OK] tratamento de aeroporto sem dados")

    print("\nTodos os testes locais passaram.")


def main():
    if "--test" in sys.argv:
        executar_testes()
    else:
        executar_chat()


if __name__ == "__main__":
    main()
