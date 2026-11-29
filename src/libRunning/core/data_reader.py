from typing import Any


class DataReader:
    def __init__(self, data: dict[str, Any]) -> None:
        self.data = data

    def get_time_section_node(self, training: str, section: str) -> dict[str, Any]:
        return self.data["trainings"][training]["time"]["sections"][section]

    def get_section_node(self, training: str, path: str, section: str) -> dict[str, Any]:
        return self.data["trainings"][training][path]["sections"][section]

    def get_aggregation_node(self, training: str, path: str, aggregation: str) -> dict[str, Any]:
        return self.data["trainings"][training][path]["aggregations"][aggregation]