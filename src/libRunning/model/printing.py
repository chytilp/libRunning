from __future__ import annotations

import logging
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any

from libRunning.model.aggregation_desc import SortDefinition


@dataclass
class RouteModel:
    name: str
    description: str = ""

    def __hash__(self) -> int:
        return hash(f"{self.name},{self.description}")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, RouteModel):
            return False
        return hash(self) == hash(other)


@dataclass
class TrainingsModel:
    dates: list[str] = field(default_factory=list)


@dataclass
class SectionModel:
    name: str
    value: int
    order: int
    grade: int
    lost: int
    time_convertible: bool
    sort_def: str

    @staticmethod
    def from_dict(name: str, data: dict[str, Any]) -> SectionModel:
        if "sort_def" in data:
            sort_def = data.pop("sort_def")
            time_convertible = data.pop("time_convertible")
        else:
            logging.warning(f"sort_def is missing, name: {name}, data: {data}")
            raise ValueError(f"sort_def is missing, name: {name}, data: {data}")

        return SectionModel(
            name=name,
            sort_def=sort_def.value,
            time_convertible=time_convertible,
            **data
        )


@dataclass
class SectionModelV2:
    name: str
    order: int
    grade: int
    lost: int
    time_convertible: bool
    sort_def: SortDefinition
    value: int | None = None

    def to_dict(self) -> dict[str, Any]:
        d = {
            "order": self.order,
            "grade": self.grade,
            "lost": self.lost,
            "time_convertible": self.time_convertible,
            "sort_def": self.sort_def,
        }
        if self.value is not None:
            d["value"] = self.value
        return d

    @staticmethod
    def empty(name: str, time_convertible: bool) -> SectionModelV2:
        return SectionModelV2(
            name=name,
            value=0,
            time_convertible=time_convertible,
            sort_def=SortDefinition.DO_NOT_SORT,
            grade=-1,
            lost=-1,
            order=-1,
        )

    @staticmethod
    def from_dict(data: dict[str, Any]) -> SectionModelV2:
        obj = SectionModelV2(
            name="",
            order=data["order"],
            grade=data["grade"],
            lost=data["lost"],
            time_convertible=data["time_convertible"],
            sort_def=data["sort_def"],
        )
        if "value" in data:
            obj.value = data["value"]
        return obj


@dataclass
class TrainingModel:
    date: str
    note: str | None
    sections: dict[str, list[SectionModel]]
    aggregations: dict[str, list[SectionModel]]

    def get_section_paths(self) -> list[str]:
        return list(self.sections.keys())

    def get_aggregation_paths(self) -> list[str]:
        return list(self.aggregations.keys())

    def get_path_sections(self, path: str) -> list[str]:
        return [sec.name for sec in self.sections[path]]

    def get_path_aggregations(self, path: str) -> list[str]:
        return [agg.name for agg in self.aggregations[path]]


@dataclass
class SectionsModel:
    # various dates(trainings) , same section
    date_sections: dict[str, SectionModel]
    mark_date: str | None


@dataclass
class GradeModel:
    grade: int
    from_: Decimal
    to_: Decimal
    time_convertible: bool = True


@dataclass
class CellIdentModel:
    date: str
    section: str
    is_section: bool = False

    def __hash__(self) -> int:
        return hash(self.date + "," + self.section)

    def __eq__(self, other: Any) -> bool:
        return hash(self) == hash(other)

    def __lt__(self, other: Any) -> bool:
        return f"{self.date},{self.is_section!s},{self.section}" <= f"{other.date},{other.is_section!s},{other.section}"


@dataclass
class DashboardModel:
    data: dict[CellIdentModel, SectionModel] = field(default_factory=dict)
    sections: list[str] = field(default_factory=list)
    aggregations: list[str] = field(default_factory=list)

    def get_dates(self) -> list[str]:
        dates: set[str] = set()
        for ident in self.data.keys():
            dates.add(ident.date)
        return sorted(list(dates), reverse=True)

    def exists_key(self, date: str, section: str) -> bool:
        ident = CellIdentModel(date=date, section=section)
        return ident in self.data.keys()

    def get_data(self, date: str, section: str) -> SectionModel | None:
        ident = CellIdentModel(date=date, section=section)
        return self.data.get(ident)


@dataclass
class CompareModel:
    data_1: TrainingModel
    data_2: TrainingModel

    def _find_in_list(self, name: str, arr: list[SectionModel]) -> SectionModel | None:
        for section in arr:
            if section.name == name:
                return section
        return None

    def get_sections(self, section_name: str) -> tuple[SectionModel | None, SectionModel | None]:
        first: SectionModel | None = self._find_in_list(section_name, self.data_1.sections)
        second: SectionModel | None = self._find_in_list(section_name, self.data_2.sections)
        return first, second

    def get_aggregations(self, aggregation_name: str) -> tuple[SectionModel | None, SectionModel | None]:
        first: SectionModel | None = self._find_in_list(aggregation_name, self.data_1.aggregations)
        second: SectionModel | None = self._find_in_list(aggregation_name, self.data_2.aggregations)
        return first, second
