from typing import Any, Callable, Dict, List
from functools import wraps
import textwrap

# ==== Estrutura base ====
Data = Dict[str, Any]
agents: Dict[str, Callable[[str, Dict[str, Any]], Dict[str, Any]]] = {}

def register_agent(name: str):
    def decorator(func):
        agents[name] = func
        @wraps(func)
        def wrapper(text: str, memory: Dict[str, Any]):
            print(f"\n🤖 Executando agente: {name}")
            return func(text, memory)
        return wrapper
    return decorator


# ==== Agentes de revisão ====
@register_agent("ortografia")
def agente_ortografia(text: str, memory: Dict[str, Any]) -> Dict[str, Any]:
    erros = []
    if "teh" in text:
        erros.append("Erro ortográfico: 'teh' → 'the'")
    if "vc" in text:
        erros.append("Uso informal: 'vc' → 'você'")
    return {"agente": "ortografia", "erros": erros, "total_erros": len(erros)}

@register_agent("coerencia")
def agente_coerencia(text: str, memory: Dict[str, Any]) -> Dict[str, Any]:
    if "Mas porém" in text:
        return {"agente": "coerencia", "erros": ["Redundância: 'Mas porém'"], "total_erros": 1}
    return {"agente": "coerencia", "erros": [], "total_erros": 0}


# ==== Gerenciador de revisão ====
class RevisaoManager:
    def __init__(self, agentes: List[str]):
        self.agentes = agentes
        self.memory: Dict[str, Any] = {"relatorios": []}

    def dividir_texto(self, texto: str, tamanho: int = 500) -> List[str]:
        """Divide o texto em blocos menores."""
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
                    **resultado
                })
        return self.gerar_relatorio_final()

    def gerar_relatorio_final(self):
        total_erros = sum(r["total_erros"] for r in self.memory["relatorios"])
        return {
            "total_partes": len(self.memory["relatorios"]),
            "total_erros": total_erros,
            "detalhes": self.memory["relatorios"]
        }


# ==== Execução ====
if __name__ == "__main__":
    texto = (
        "Este eh um exemplo de texto com erros. "
        "Teh sistema deve detectar os problemas. "
        "Mas porém, ele também deve ser coerente. "
        "Vc pode testar o agente."
    )

    sistema = RevisaoManager(["ortografia", "coerencia"])
    relatorio = sistema.revisar(texto)

    print("\n=== RELATÓRIO FINAL ===")
    for r in relatorio["detalhes"]:
        if r["total_erros"] > 0:
            print(f"Parte {r['parte']} ({r['agente']}):", r["erros"])
