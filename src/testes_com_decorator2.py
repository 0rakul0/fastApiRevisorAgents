from typing import Any, Callable, Dict
from functools import wraps

# Tipo de dado base
Data = Dict[str, Any]

# Registro global de agentes
agents: Dict[str, Callable[[Data], Any]] = {}

def register_agent(name: str):
    def decorator(func: Callable[[Data], Any]):
        agents[name] = func
        @wraps(func)
        def wrapper(data: Data):
            print(f"🔹 Executando agente: {name}")
            return func(data)
        return wrapper
    return decorator

# Agentes especializados
@register_agent("avaliador")
def agente_avaliador(data: Data):
    score = sum(data.get("valores", [])) / len(data["valores"])
    return {"avaliacao": "positiva" if score > 5 else "negativa"}

@register_agent("formatador")
def agente_formatador(data: Data):
    return {"texto": f"O resultado foi {data.get('avaliacao', 'indefinido')}."}

# Coordenador dos agentes
def executar_agente(name: str, data: Data):
    if name not in agents:
        raise ValueError(f"Agente '{name}' não encontrado.")
    return agents[name](data)

def pipeline(data: Data):
    resultado = executar_agente("avaliador", data)
    data.update(resultado)
    resultado_final = executar_agente("formatador", data)
    print(resultado_final)

if __name__ == "__main__":
    entrada = {"valores": [4, 7, 6, 8]}
    pipeline(entrada)
