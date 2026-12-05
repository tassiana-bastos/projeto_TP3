# -*- coding: utf-8 -*-
"""
TP3 - Assistente Aeroportuario Inteligente
Disciplina: Desenvolvimento de Data-Driven Apps com Python

Problema: assistente de terminal para responder perguntas sobre voos e servicos.
Os dados sao simulados e servem apenas para demonstracao academica.

Instalacao:
    pip install -U langchain langchain-core langchain-openai langgraph

PowerShell:
    $env:GROQ_API_KEY="SUA_CHAVE_GROQ"
    python assistente_aeroportuario_tp3.py

Testes locais das ferramentas (sem chave de API):
    python assistente_aeroportuario_tp3.py --test
"""

import os
import sys
from dotenv import load_dotenv

from langchain_core.tools import tool

load_dotenv()  # Carrega variaveis de ambiente do arquivo .env, se existir.
# Permite executar os testes das funcoes mesmo antes de instalar LangChain.
# Quando LangChain estiver instalado, utiliza-se o decorator oficial.



try:
    from langchain_core.tools import tool
except ImportError:
    class FerramentaLocal:
        def __init__(self, func):
            self.func = func
            self.name = func.__name__
            self.description = func.__doc__ or ""

        def invoke(self, argumentos):
            return self.func(**argumentos)

        def __call__(self, *args, **kwargs):
            return self.func(*args, **kwargs)

    def tool(func):
        return FerramentaLocal(func)

# Base demonstrativa. Em producao, os dados viriam de APIs ou banco de dados.
VOOS = {
    "LH123": {"companhia": "Lufthansa", "origem": "Frankfurt", "destino": "Lisboa",
              "status": "No horario", "terminal": "1", "portao": "A12"},
    "LX456": {"companhia": "SWISS", "origem": "Zurique", "destino": "Porto",
              "status": "Atrasado - 30 minutos", "terminal": "2", "portao": "B08"},
    "TP789": {"companhia": "TAP Air Portugal", "origem": "Porto", "destino": "Paris",
              "status": "Embarque iniciado", "terminal": "1", "portao": "C15"},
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


@tool
def consultar_status_voo(codigo_voo: str) -> str:
    """Consulta status, origem, destino, terminal e portao de um voo.
    Use quando o passageiro informar um codigo, por exemplo LH123.
    Os dados retornados sao simulados para fins academicos.
    """
    codigo = codigo_voo.strip().upper()
    voo = VOOS.get(codigo)
    if not voo:
        return (f"Voo {codigo} nao encontrado na base demonstrativa. "
                "Consulte a companhia aerea ou os paineis oficiais do aeroporto.")
    return (
        f"Voo: {codigo}\nCompanhia: {voo['companhia']}\n"
        f"Origem: {voo['origem']}\nDestino: {voo['destino']}\n"
        f"Status: {voo['status']}\nTerminal: {voo['terminal']}\n"
        f"Portao: {voo['portao']}\n"
        "ATENCAO: informacoes simuladas, nao representam operacao em tempo real."
    )


@tool
def consultar_servicos_aeroporto(aeroporto: str, necessidade: str = "") -> str:
    """Consulta servicos em Lisboa, Porto ou Zurique.
    Informe o aeroporto e, opcionalmente, a necessidade: farmacia,
    alimentacao ou mobilidade reduzida. Dados simulados para fins academicos.
    """
    local = aeroporto.strip().lower()
    servicos = SERVICOS.get(local)
    if not servicos:
        return (f"Nao ha dados demonstrativos para {aeroporto}. "
                "Consulte o site oficial do aeroporto.")
    if necessidade.strip():
        encontrados = [item for item in servicos if necessidade.lower() in item.lower()]
        if encontrados:
            servicos = encontrados
    return (f"Servicos em {aeroporto.title()}:\n- " + "\n- ".join(servicos)
            + "\nATENCAO: informacoes simuladas; confirme nos canais oficiais.")


def criar_agente():
    """Configura o LLM, as ferramentas, o agente ReAct e a memoria em RAM."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY nao encontrada. Configure sua chave no terminal."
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
            "Responda em portugues, com clareza e cordialidade. Use as ferramentas "
            "quando a pergunta exigir consultar voos ou servicos. Baseie a resposta "
            "nas observacoes das ferramentas e nunca invente status, portoes ou "
            "servicos. Informe sempre que os dados consultados sao simulados. "
            "Se nao souber, oriente a confirmar nos canais oficiais. Use o historico "
            "para compreender referencias como 'meu voo' e 'esse aeroporto'."
        ),
        checkpointer=memoria,
    )
    return agente


def executar_chat():
    print("=" * 62)
    print("ASSISTENTE AEROPORTUARIO INTELIGENTE - TP3")
    print("Consulte voos e servicos (base demonstrativa/simulada).")
    print("Digite 'sair' para encerrar ou 'limpar' para reiniciar a memoria.")
    print("=" * 62)
    try:
        agente = criar_agente()
    except (EnvironmentError, ImportError) as erro:
        print(f"Erro na configuracao: {erro}")
        return

    # O thread_id identifica a conversa; InMemorySaver guarda o historico em RAM.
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
            config = {"configurable": {"thread_id": os.urandom(8).hex()}}
            print("Assistente: Historico reiniciado. Como posso ajudar?")
            continue
        try:
            resultado = agente.invoke(
                {"messages": [{"role": "user", "content": pergunta}]},
                config=config,
            )
            print("\nAssistente:", resultado["messages"][-1].content)
        except Exception as erro:
            print("\nFalha ao consultar o agente. Verifique a conexao e a chave da API.")
            print("Detalhe tecnico:", erro)


def executar_testes():
    """Testes das ferramentas sem chamada ao LLM ou consumo de API."""
    print("Executando testes locais das ferramentas...")
    voo = consultar_status_voo.invoke({"codigo_voo": "LH123"})
    assert "Frankfurt" in voo and "Lisboa" in voo and "simuladas" in voo.lower()
    print("[OK] consulta de voo conhecido")

    inexistente = consultar_status_voo.invoke({"codigo_voo": "XX000"})
    assert "nao encontrado" in inexistente.lower()
    print("[OK] tratamento de voo inexistente")

    servico = consultar_servicos_aeroporto.invoke(
        {"aeroporto": "Porto", "necessidade": "Farmacia"}
    )
    assert "Farmacia" in servico
    print("[OK] consulta de servico por aeroporto e necessidade")

    desconhecido = consultar_servicos_aeroporto.invoke(
        {"aeroporto": "Aeroporto Desconhecido", "necessidade": ""}
    )
    assert "Nao ha dados" in desconhecido
    print("[OK] tratamento de aeroporto sem dados")
    print("\nTodos os testes locais passaram.")


def main():
    if "--test" in sys.argv:
        executar_testes()
    else:
        executar_chat()


if __name__ == "__main__":
    main()