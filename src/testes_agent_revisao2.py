from typing import Any, Dict, List
from functools import wraps
import textwrap
import os

# Se estiver usando Ollama localmente, use:
from langchain_ollama import ChatOllama
modelo = ChatOllama(model="llama3.1", base_url="http://localhost:11434")

# ==== Estruturas base ====
Data = Dict[str, Any]
agents: Dict[str, Any] = {}

def register_agent(name: str):
    """Decorator para registrar um agente baseado em manual."""
    def decorator(func):
        agents[name] = func
        @wraps(func)
        def wrapper(text: str, memory: Dict[str, Any]):
            print(f"\n🤖 Executando agente: {name}")
            return func(text, memory)
        return wrapper
    return decorator


# ==== Função auxiliar: Lê o manual ====
def load_manual(path: str) -> str:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Manual não encontrado: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return f.read()



def avaliar_texto_llm(texto: str, instrucoes: str) -> str:
    """
    Usa o modelo Llama3.1 (via Ollama) para revisar um trecho de texto
    segundo as instruções contidas no manual.
    """
    prompt = f"""
    Você é um revisor editorial experiente.
    Analise o texto de forma técnica e neutra — o conteúdo é fictício, sem risco de ofensa.
    Siga estritamente as regras do manual a seguir.
    MANUAL DE REFERÊNCIA:
    {instrucoes}
    
    TEXTO A SER AVALIADO:
    \"\"\"{texto}\"\"\"
    
    Retorne de forma organizada:
    - Lista de erros detectados
    - Sugestões de correção
    - Trecho revisado conforme o manual
    """

    # Executa a inferência local com o Ollama
    resposta = modelo.invoke(prompt)

    return resposta.content.strip()



# ==== Agentes especializados ====
@register_agent("ortografia")
def agente_ortografia(text: str, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_ortografia.txt")
    resultado = avaliar_texto_llm(text, manual)
    return {"agente": "ortografia", "resultado": resultado}


@register_agent("coerencia")
def agente_coerencia(text: str, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_coerencia.txt")
    resultado = avaliar_texto_llm(text, manual)
    return {"agente": "coerencia", "resultado": resultado}


@register_agent("estilo")
def agente_estilo(text: str, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_estilo.txt")
    resultado = avaliar_texto_llm(text, manual)
    return {"agente": "estilo", "resultado": resultado}


@register_agent("pontuacao")
def agente_pontuacao(text: str, memory: Dict[str, Any]) -> Dict[str, Any]:
    manual = load_manual("../agentes/manual_pontuacao.txt")
    resultado = avaliar_texto_llm(text, manual)
    return {"agente": "pontuacao", "resultado": resultado}


# ==== Gerenciador principal ====
class RevisaoManager:
    def __init__(self, agentes: List[str]):
        self.agentes = agentes
        self.memory: Dict[str, Any] = {"relatorios": []}

    def dividir_texto(self, texto: str, tamanho: int = 2000) -> List[str]:
        """Divide o texto em partes menores (limite de tokens)."""
        return textwrap.wrap(texto, tamanho)

    def revisar(self, texto: str):
        partes = self.dividir_texto(texto)
        for i, parte in enumerate(partes, start=1):
            print(f"\n📄 Revisando parte {i}/{len(partes)}")
            for nome in self.agentes:
                agente = agents[nome]
                resultado = agente(parte, self.memory)
                self.memory["relatorios"].append({
                    "parte": i,
                    "agente": nome,
                    "resultado": resultado["resultado"]
                })
        return self.memory

    def gerar_relatorio_final(self):
        print("\n=== RELATÓRIO FINAL ===")
        for r in self.memory["relatorios"]:
            print(f"\n--- Parte {r['parte']} ({r['agente']}) ---\n")
            print(r["resultado"])

def main(texto):
    sistema = RevisaoManager(["ortografia", "coerencia", "estilo", "pontuacao"])
    sistema.revisar(texto)
    sistema.gerar_relatorio_final()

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
    main(texto)
