from typing import Any, Callable, Dict, List
from functools import wraps

# ==== Tipos básicos ====
Data = Dict[str, Any]
AgentFn = Callable[[Data, Dict[str, Any]], Dict[str, Any]]


# ==== Registro global de agentes ====
agents: Dict[str, AgentFn] = {}


# ==== Decorador de registro de agentes ====
def register_agent(name: str):
    def decorator(func: AgentFn):
        agents[name] = func
        @wraps(func)
        def wrapper(data: Data, memory: Dict[str, Any]):
            print(f"\n🤖 Executando agente: {name}")
            return func(data, memory)
        return wrapper
    return decorator


# ==== Classe de gerenciamento de agentes ====
class AgentManager:
    def __init__(self):
        self.memory: Dict[str, Any] = {"log": []}

    def run(self, agent_name: str, data: Data):
        if agent_name not in agents:
            raise ValueError(f"Agente '{agent_name}' não encontrado.")
        result = agents[agent_name](data, self.memory)
        self._update_memory(agent_name, result)
        return result

    def _update_memory(self, agent_name: str, result: Dict[str, Any]):
        # Atualiza memória com resultado e histórico
        self.memory["last_agent"] = agent_name
        self.memory["log"].append({agent_name: result})
        self.memory.update(result)

    def decide_next(self) -> str:
        """Escolhe o próximo agente com base no estado atual."""
        if "avaliacao" not in self.memory:
            return "avaliador"
        if "texto_final" not in self.memory:
            return "formatador"
        return "finalizador"

    def run_pipeline(self, data: Data):
        while True:
            next_agent = self.decide_next()
            result = self.run(next_agent, data)
            if next_agent == "finalizador":
                break
        print("\n🧠 Memória final:", self.memory)


# ==== Definição dos agentes ====

@register_agent("avaliador")
def agente_avaliador(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    valores = data.get("valores", [])
    if not valores:
        return {"avaliacao": "sem dados"}
    media = sum(valores) / len(valores)
    avaliacao = "positiva" if media > 5 else "negativa"
    return {"media": media, "avaliacao": avaliacao}


@register_agent("formatador")
def agente_formatador(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    avaliacao = memory.get("avaliacao", "indefinida")
    texto = f"A média foi {memory.get('media', 0):.2f}, resultado {avaliacao}."
    return {"texto_final": texto}


@register_agent("finalizador")
def agente_finalizador(data: Data, memory: Dict[str, Any]) -> Dict[str, Any]:
    print("\n📄 Resultado final:", memory["texto_final"])
    return {"status": "concluído"}


# ==== Execução ====
if __name__ == "__main__":
    entrada = {"valores": [6, 7, 5, 8]}
    sistema = AgentManager()
    sistema.run_pipeline(entrada)
