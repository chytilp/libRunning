from decimal import Decimal
from typing import Any

from libRunning import GradeModel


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

    def get_aggregation_grades(self, path: str, aggregation: str) -> dict[int, tuple[Decimal, Decimal]]:
        root = self.data["grades"][path]["aggregations"]
        if aggregation in root:
            return root[aggregation]
        return {}

    def get_section_grades(self, path: str, section: str) -> dict[int, tuple[Decimal, Decimal]]:
        root = self.data["grades"][path]["sections"]
        if section in root:
            return root[section]
        return {}

    def get_section_trainings(self, path: str, section: str) -> dict[str, dict]:
        output = {}
        for training in self.data["trainings"]:
            output[training] = self.data["trainings"][training][path]["sections"][section]
        return output

    def get_aggregation_trainings(self, path: str, aggregation: str) -> dict[str, dict]:
        output = {}
        for training in self.data["trainings"]:
            output[training] = self.data["trainings"][training][path]["aggregations"][aggregation]
        return output

    def get_section_paths(self, section: str) -> list[str]:
        paths: set[str] = set()
        for training in self.data["trainings"]:
            tr_paths = self.get_paths(training)
            for path in tr_paths:
                if section in self.data["trainings"][training][path]["sections"]:
                    paths.add(path)
        return list(paths)

    def get_aggregation_paths(self, aggregation: str) -> list[str]:
        paths: set[str] = set()
        for training in self.data["trainings"]:
            tr_paths = self.get_paths(training)
            for path in tr_paths:
                if aggregation in self.data["trainings"][training][path]["aggregations"]:
                    paths.add(path)
        return list(paths)