from typing import Any, Dict, Callable, List
from functools import wraps
import os
import textwrap
from langchain_ollama import ChatOllama


# ==== Inicialização do modelo LLM ====
modelo = ChatOllama(model="llama3.1", base_url="http://localhost:11434")


# ==== Tipos ====
Data = Dict[str, Any]
AgentFn = Callable[[Data, Dict[str, Any]], Dict[str, Any]]
agents: Dict[str, AgentFn] = {}


# ==== Decorador para registrar agentes ====
def register_agent(name: str):
    """Registra um agente na pipeline."""
    def decorator(func: AgentFn):
        agents[name] = func
        @wraps(func)
        def wrapper(data: Data, memory: Dict[str, Any]):
            print(f"\n🤖 Executando agente: {name}")
            return func(data, memory)
        return wrapper
    return decorator


# ==== Funções auxiliares ====
def load_manual(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Manual não encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def avaliar_texto_llm(texto: str, instrucoes: str, historico: List[str] = None) -> str:
    """Chama o modelo Llama3.1 para revisar o texto segundo o manual."""
    historico_texto = "\n".join(historico or [])
    prompt = f"""
    Você é um revisor editorial experiente.
    Analise o texto de forma técnica e neutra — o conteúdo é fictício e sem risco de ofensa.

    Histórico de revisões anteriores:
    {historico_texto}

    MANUAL DE REFERÊNCIA:
    {instrucoes}

    TEXTO A SER AVALIADO:
    \"\"\"{texto}\"\"\"

    Retorne de forma organizada:
    - Lista de erros detectados
    - Sugestões de correção
    - Trecho revisado conforme o manual
    """

    resposta = modelo.invoke(prompt)
    return resposta.content.strip()


# ==== Classe Gerenciadora de Agentes ====
class AgentManager:
    def __init__(self, agentes: List[str]):
        self.agentes = agentes
        self.memory: Dict[str, Any] = {"historico": [], "relatorios": []}

    def dividir_texto(self, texto: str, tamanho: int = 2000) -> List[str]:
        return textwrap.wrap(texto, tamanho)

    def run_pipeline(self, texto: str):
        partes = self.dividir_texto(texto)
        for i, parte in enumerate(partes, start=1):
            print(f"\n📄 Revisando parte {i}/{len(partes)}")
            for nome in self.agentes:
                agente = agents[nome]
                data = {"texto": parte}
                resultado = agente(data, self.memory)
                self.memory["relatorios"].append({
                    "parte": i,
                    "agente": nome,
                    "resultado": resultado["resultado"]
                })
                self.memory["historico"].append(f"[{nome.upper()}] {resultado['resultado']}")
        return self.memory

    def gerar_relatorio_final(self):
        print("\n=== RELATÓRIO FINAL ===")
        for r in self.memory["relatorios"]:
            print(f"\n--- Parte {r['parte']} ({r['agente']}) ---\n")
            print(r["resultado"])


# ==== Definição dos agentes LLM ====
@register_agent("ortografia")
def agente_ortografia(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_ortografia.txt")
    resultado = avaliar_texto_llm(data["texto"], manual, memory.get("historico"))
    return {"agente": "ortografia", "resultado": resultado}


@register_agent("coerencia")
def agente_coerencia(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_coerencia.txt")
    resultado = avaliar_texto_llm(data["texto"], manual, memory.get("historico"))
    return {"agente": "coerencia", "resultado": resultado}


@register_agent("estilo")
def agente_estilo(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_estilo.txt")
    resultado = avaliar_texto_llm(data["texto"], manual, memory.get("historico"))
    return {"agente": "estilo", "resultado": resultado}


@register_agent("pontuacao")
def agente_pontuacao(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_pontuacao.txt")
    resultado = avaliar_texto_llm(data["texto"], manual, memory.get("historico"))
    return {"agente": "pontuacao", "resultado": resultado}


# ==== Execução ====
if __name__ == "__main__":
    texto = (
        "Esse eh um texto de teste. Ele contem erros de ortografia e tambem problemas de coerência. "
        "Mas porém, tenta manter um estilo informal e confuso pra testar o sistema. "
        "O autor escreveu sem seguir nenhuma regra clara, e às vezes repete palavras desnecessariamente, como teste teste teste. "
        "Algumas frases são muito longas sem pontuação adequada, por exemplo esta frase que continua sem parar e deixa o leitor confuso. "
        "Além disso, a sequência de ideias não é clara, primeiro fala de ortografia, depois de estilo, mas nao conecta com coerência. "
        "Pra piorar, ele mistura tempos verbais errados, como ontem ele vai no mercado e amanhã ele foi visitar a amiga. "
        "Também existem problemas com acentuação: esta palavra esta errada, e aquela outra tambem. "
        "No fim, o texto tenta ser formal mas usa expressões informais como 'tipo assim' ou 'massa demais', criando inconsistência de estilo."
    )

    sistema = AgentManager(["ortografia", "coerencia", "estilo", "pontuacao"])
    sistema.run_pipeline(texto)
    sistema.gerar_relatorio_final()
