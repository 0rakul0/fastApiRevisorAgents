from typing import Any, Callable

# define o tipo de dados e função de exportação
type Data = dict[str, Any]
type ExportFn = Callable[[Data], None]


# Define manual export functions
def manual_1_export(data: Data) -> None:
    print("Manual 1 Export:", data)


def manual_2_export(data: Data) -> None:
    print("Manual 2 Export:", data)


def manual_3_export(data: Data) -> None:
    print("Manual 3 Export:", data)


# Função para exportar dados usando o exportador especificado
def export_data(exporter_name: str, data: Data) -> None:
    """ exporta o data de acordo com o manual."""
    if exporter_name in exporters:
        exporters[exporter_name](data)
    else:
        print(f"Exporter '{exporter_name}' not found.")

# mapa de exportadores manuais
exporters: dict[str, ExportFn] = {
    "manual_1": manual_1_export,
    "manual_2": manual_2_export,
    "manual_3": manual_3_export,
}


def main() -> None:
    sample_data: Data = {"key1": "value1", "key2": 42, "key3": [1, 2, 3]}

    # exporta usando diferentes manuais
    export_data("manual_1", sample_data)
    export_data("manual_2", sample_data)
    export_data("manual_3", sample_data)
    export_data("manual_4", sample_data)  # This should show not found message

if __name__ == "__main__":
    main()