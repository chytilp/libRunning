from decimal import Decimal
from typing import Any

from libRunning.core.data_reader import DataReader
from libRunning.config import get_config
from libRunning.core.functions import prepare_sections, prepare_aggregations
from libRunning.core.index import read_index_routes, read_index_v4
from libRunning.core.read import read_data
from libRunning.model.index_data import IndexDataV2, ItemDesc
from libRunning.model.printing import RouteModel, DashboardModel, GradeModel, SectionsModel, CompareModel, TrainingModel, SectionModel, \
    CellIdentModel
from libRunning.core.data_module import create_clean_data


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
    data: dict[str, Any] = read_data(create_clean_data(), index.files)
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


def _convert_grades(grades: dict[int, tuple[Decimal, Decimal]], time_convertible: bool) -> list[GradeModel]:
    output = []
    for grade, grade_values in grades.items():
        g = GradeModel(grade=grade, from_=grade_values[0], to_=grade_values[1], time_convertible=time_convertible)
        output.append(g)
    return output

def get_aggregation_grades(route: RouteModel, path: str, aggregation: str) -> list[GradeModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    agg_prop: ItemDesc = index.get_path_props(path).get_aggregation_props(aggregation)
    new_data = read_data(create_clean_data(), index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)
    reader = DataReader(new_data)
    grades: dict[int, tuple[Decimal, Decimal]] = reader.get_aggregation_grades(path, aggregation)
    return _convert_grades(grades, agg_prop.time_convertible)


def get_section_grades(route: RouteModel, path: str, section: str) -> list[GradeModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    section_prop: ItemDesc = index.get_path_props(path).get_section_props(section)
    new_data = read_data(create_clean_data(), index.files)
    new_data = prepare_sections(new_data, index)
    reader = DataReader(new_data)
    grades: dict[int, tuple[Decimal, Decimal]] = reader.get_section_grades(path, section)
    return _convert_grades(grades, section_prop.time_convertible)


def get_section(route: RouteModel, section: str, mark_date: str) -> dict[str, SectionsModel]:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(create_clean_data(), index.files)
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
    new_data = read_data(create_clean_data(), index.files)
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


def _merge(data_1: dict[tuple[str, str], dict[str, Any]], data_2: dict[tuple[str, str], dict[str, Any]]
           ) -> dict[tuple[str, str], dict[str, Any]]:
    output: dict[tuple[str, str], dict[str, Any]] = data_1
    for (key_1, key_2), value in data_2.items():
        output[key_1, key_2] = value
    return output


def get_dashboard(route: RouteModel, path: str, sections: list[str] | None = None,
                  aggregations: list[str] | None = None) -> DashboardModel:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(create_clean_data(), index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)
    reader = DataReader(new_data)
    # --
    sections_data: dict[tuple[str, str], dict[str, Any]] = reader.get_path_sections_data(path)
    print(f"sections_data: {sections_data.keys()}")
    aggregations_data: dict[tuple[str, str], dict[str, Any]] = reader.get_path_aggregations_data(path)
    print(f"aggregations_data: {aggregations_data.keys()}")
    all_sections: list[str] = reader.get_path_sections(path)
    all_aggregations: list[str] = reader.get_path_aggregations(path)

    def _is_section(section_name: str) -> bool:
        if section_name in all_sections:
            return True
        if section_name in all_aggregations:
            return False
        raise Exception(f"Invalid section name: {section_name}, It's not a section nor aggregation.")

    data_for_print: dict[tuple[str, str], dict[str, Any]] = _merge(sections_data, aggregations_data)
    output_data: dict[CellIdentModel, SectionModel] = {}
    for (date, section), value in data_for_print.items():
        if (_is_section(section) and section in sections) or (not _is_section(section) and section in aggregations):
            ident = CellIdentModel(date=date, section=section, is_section=_is_section(section))
            if value == {}:
                continue
            output_data[ident] = SectionModel.from_dict(section, value)
    return DashboardModel(data=output_data, sections=sections, aggregations=aggregations)

def _get_training_data(data: dict[str, Any], date: str, index: IndexDataV2) -> TrainingModel:
    reader = DataReader(data)
    sections: dict[str, list[SectionModel]] = {}
    aggregations: dict[str, list[SectionModel]] = {}
    for path in reader.get_paths(date):
        section_dict = reader.get_training_path_sections(date, path)
        sections_ = []
        for name, value in section_dict.items():
            if name not in index.skip_sections:
                sections_.append(SectionModel.from_dict(name, value))
        sections[path] = sections_
        aggregations_dict = reader.get_training_path_aggregations(date, path)
        aggregations_ = []
        for name, value in aggregations_dict.items():
            aggregations_.append(SectionModel.from_dict(name, value))
        aggregations[path] = aggregations_
    note = reader.get_note(date)

    return TrainingModel(date=date, sections=sections, aggregations=aggregations, note=note)


def get_compare(route: RouteModel, date_1: str, date_2: str) -> CompareModel:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(create_clean_data(), index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)
    date1_obj: TrainingModel = _get_training_data(data=new_data, date=date_1, index=index)
    date2_obj: TrainingModel = _get_training_data(data=new_data, date=date_2, index=index)
    return CompareModel(
        data_1=date1_obj,
        data_2=date2_obj,
    )


def get_date(route: RouteModel, date: str) -> TrainingModel:
    config = get_config()
    index = read_index_v4(config.get_index_file_path(), route=route)
    new_data = read_data(create_clean_data(), index.files)
    new_data = prepare_sections(new_data, index)
    new_data = prepare_aggregations(new_data, index)

    return _get_training_data(data=new_data, date=date, index=index)
