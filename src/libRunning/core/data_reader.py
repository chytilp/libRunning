from decimal import Decimal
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
            if section in self.data["trainings"][training][path]["sections"]:
                output[training] = self.data["trainings"][training][path]["sections"][section]
        return output

    def get_aggregation_trainings(self, path: str, aggregation: str) -> dict[str, dict]:
        output = {}
        for training in self.data["trainings"]:
            if aggregation in self.data["trainings"][training][path]["aggregations"]:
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

    def get_training_path_sections(self, training: str, path: str) -> dict[str, dict]:
        output = {}
        for section_name, section_value in self.data["trainings"][training][path]["sections"].items():
            output[section_name] = self.data["trainings"][training][path]["sections"][section_name]
        return output

    def get_training_path_aggregations(self, training: str, path: str) -> dict[str, dict]:
        output = {}
        for agg_name, agg_value in self.data["trainings"][training][path]["aggregations"].items():
            output[agg_name] = self.data["trainings"][training][path]["aggregations"][agg_name]
        return output

    def get_path_sections(self, path: str) -> list[str]:
        output: set[str] = set()
        trainings: list[str] = self.get_trainings()
        for training in trainings:
            sections = list(self.data["trainings"][training][path]["sections"].keys())
            for section in sections:
                output.add(section)
        return list(output)

    def get_path_aggregations(self, path: str) -> list[str]:
        output: set[str] = set()
        trainings: list[str] = self.get_trainings()
        for training in trainings:
            aggregations = list(self.data["trainings"][training][path]["aggregations"].keys())
            for agg in aggregations:
                output.add(agg)
        return list(output)

    def get_path_sections_data(self, path: str) -> dict[tuple[str, str], dict[str, Any]]:
        output: dict[tuple[str, str], dict[str, Any]] = {}
        trainings: list[str] = self.get_trainings()
        sections = self.get_path_sections(path)
        for training in trainings:
            for section in sections:
                if section in self.data["trainings"][training][path]["sections"]:
                    output[(training, section)] = self.data["trainings"][training][path]["sections"][section]
                else:
                    output[(training, section)] = {}

        return output


    def get_path_aggregations_data(self, path: str) -> dict[tuple[str, str], dict[str, Any]]:
        output: dict[tuple[str, str], dict[str, Any]] = {}
        trainings: list[str] = self.get_trainings()
        aggregations = self.get_path_aggregations(path)
        for training in trainings:
            for agg in aggregations:
                if agg in self.data["trainings"][training][path]["aggregations"]:
                    output[(training, agg)] = self.data["trainings"][training][path]["aggregations"][agg]
                else:
                    output[(training, agg)] = {}

        return output