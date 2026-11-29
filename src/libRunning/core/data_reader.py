from typing import Any


class DataReader:
    def __init__(self, data: dict[str, Any]) -> None:
        self.data = data

    def get_time_section_node(self, training: str, section: str) -> dict[str, Any]:
        return self.data["trainings"][training]["time"]["sections"][section]

    def get_section_node(self, training: str, path: str, section: str) -> dict[str, Any]:
        return self.data["trainings"][training][path]["sections"][section]

    def get_sections(self, training: str, path: str) -> list[str]:
        return list(self.data["trainings"][training][path]["sections"].keys())

    def get_aggregations(self, training: str, path: str) -> list[str]:
        return list(self.data["trainings"][training][path]["aggregations"].keys())

    def get_aggregation_node(self, training: str, path: str, aggregation: str) -> dict[str, Any]:
        if aggregation in self.data["trainings"][training][path]["aggregations"]:
            return self.data["trainings"][training][path]["aggregations"][aggregation]
        return {}

    def get_trainings(self) -> list[str]:
        return list(self.data["trainings"].keys())

    def get_paths(self, training: str) -> list[str]:
        paths = []
        for path in list(self.data["trainings"][training].keys()):
            if path not in {"constants", "note"}:
                paths.append(path)
        return paths

    def get_note(self, training: str) -> str | None:
        if "note" in self.data["trainings"][training]:
            return self.data["trainings"][training]["note"]
        return None