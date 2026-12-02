from decimal import Decimal
from typing import Any

from libRunning.core.data_reader import DataReader
from libRunning.core.data_wrapper import DataWrapper
from libRunning.config import get_config
from libRunning.core.functions import prepare_sections, prepare_aggregations
from libRunning.core.index import read_index_routes, read_index_v4
from libRunning.core.read import read_data
from libRunning import RouteModel, DashboardModel, GradeModel, SectionsModel, CompareModel, TrainingModel, SectionModel
from libRunning.core.data_module import data as base_data


def get_routes() -> list[RouteModel]:
    # z indexu
    config = get_config()
    routes = read_index_routes(config.get_index_file_path(), version=4)
    return routes


def get_route_paths(route: RouteModel) -> list[str]:
    # z indexu
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    return index.paths


def get_dates(route: RouteModel) -> list[str]:
    # z indexu a dat (jen read)
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    data: dict[str, Any] = read_data(base_data, index.files)
    return DataReader(data).get_trainings()


def get_dashboard_sections(route: RouteModel, path: str) -> list[str]:
    # z indexu
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    return index.get_path_props(path).dashboard_sections


def get_dashboard_aggregations(route: RouteModel, path: str) -> list[str]:
    # z indexu
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    return index.get_path_props(path).dashboard_aggregations


def get_sections(route: RouteModel) -> dict[str, list[str]]:
    # z indexu, rozdelene po path
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    output: dict[str, list[str]] = {}
    for path in index.paths:
        sessions = index.get_path_props(path).section_keys
        output[path] = sessions
    return output


def get_aggregations(route: RouteModel) -> dict[str, list[str]]:
    # z indexu, rozdelene po path
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    output: dict[str, list[str]] = {}
    for path in index.paths:
        aggregations = index.get_path_props(path).aggregation_keys
        if len(aggregations) > 0:
            output[path] = aggregations
    return output


def _convert_grades(grades: dict[int, tuple[Decimal, Decimal]]) -> list[GradeModel]:
    output = []
    for grade, grade_values in grades.items():
        g = GradeModel(grade=grade, from_=grade_values[0], to_=grade_values[1])
        output.append(g)
    return output

def get_aggregation_grades(route: RouteModel, path: str, aggregation: str) -> list[GradeModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(base_data, index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)
    reader = DataReader(new_data)
    grades: dict[int, tuple[Decimal, Decimal]] = reader.get_aggregation_grades(path, aggregation)
    return _convert_grades(grades)


def get_section_grades(route: RouteModel, path: str, section: str) -> list[GradeModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(base_data, index.files)
    new_data = prepare_sections(new_data, index)
    reader = DataReader(new_data)
    grades: dict[int, tuple[Decimal, Decimal]] = reader.get_section_grades(path, section)
    return _convert_grades(grades)


def get_section(route: RouteModel, section: str, mark_date: str) -> dict[str, SectionsModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(base_data, index.files)
    new_data = prepare_sections(new_data, index)
    reader = DataReader(new_data)
    paths = reader.get_section_paths(section)
    output: dict[str, SectionsModel] = {}
    for path in paths:
        path_sections = reader.get_section_trainings(path, section)
        sections_sorted = dict(sorted(path_sections.items(), key=lambda item: item[1]["order"]))
        date_sections: dict[str, SectionModel] = {}
        for date, date_values in sections_sorted.items():
            date_sections[date] = SectionModel.from_dict(section, date_values)
        output[path] = SectionsModel(date_sections=date_sections, mark_date=mark_date)
    return output


def get_aggregation(route: RouteModel, aggregation: str, mark_date: str) -> dict[str, SectionsModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(base_data, index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)
    reader = DataReader(new_data)
    paths = reader.get_aggregation_paths(aggregation)
    output: dict[str, SectionsModel] = {}
    for path in paths:
        path_aggregations = reader.get_aggregation_trainings(path, aggregation)
        aggregations_sorted = dict(sorted(path_aggregations.items(), key=lambda item: item[1]["order"]))
        date_aggregations: dict[str, SectionModel] = {}
        for date, date_values in aggregations_sorted.items():
            date_aggregations[date] = SectionModel.from_dict(aggregation, date_values)
        output[path] = SectionsModel(date_sections=date_aggregations, mark_date=mark_date)
    return output


def get_dashboard(route: RouteModel, path: str, sections: list[str] | None = None,
                  aggregations: list[str] | None = None) -> DashboardModel:
    return DashboardModel()


def get_compare(route: RouteModel, date_1: str, date_2: str) -> CompareModel:
    return CompareModel()


def get_date(route: RouteModel, date: str) -> TrainingModel:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(base_data, index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)
    reader = DataReader(new_data)
    sections: dict[str, SectionModel] = {}
    aggregations: dict[str, SectionModel] = {}
    for path in reader.get_paths(date):
        reader.

    return TrainingModel()
