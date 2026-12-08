import copy
from typing import Any

from libRunning.core.aggregation_functions import create_calculate_aggregation
from libRunning.core.grades import calculate_grades
from libRunning.core.sorting import compare_section_or_aggregation_v2
from libRunning.core.updater import update_grades, update_section_data
from libRunning.model.aggregation_desc import SortDefinition, AggregationDesc
from libRunning.model.index_data import ItemDesc, IndexData
from libRunning.model.index_data import IndexDataV2, PathProperties
from libRunning.model.printing import SectionModelV2


def get_sorted_values(data_: dict[str, Any], type_name: str, item_desc: ItemDesc) -> tuple[bool, list[tuple[str, int]]]:
    # name in format path/sections/{section} or path/aggregations/{aggregation}
    # use value field !!!
    name: list[str] = [item_desc.path, type_name, item_desc.name]
    section_times: dict[str, int] = {}
    reverse: bool = item_desc.sort_definition == SortDefinition.MORE_IS_BEST
    for training_key, training_value in data_["trainings"].items():
        tmp = training_value
        found = True
        for name_part in name:
            if name_part in tmp:
                tmp = tmp[name_part]
            else:
                found = False
                break
        if found:
            assert isinstance(tmp, dict)
            assert isinstance(training_key, str)
            section_times[training_key] = tmp["value"]

    if item_desc.sort_definition == SortDefinition.DO_NOT_SORT:
        return False, [(date, value) for date, value in section_times.items()]

    return True, sorted(section_times.items(), key=lambda kv: kv[1], reverse=reverse)


def sort_section(data_: dict[str, Any], section_desc: ItemDesc) -> dict[str, Any]:
    new_data = copy.deepcopy(data_)
    return _sort_item(new_data, section_desc, "sections")

def sort_aggregation(data_: dict[str, Any], aggregation_desc: ItemDesc) -> dict[str, Any]:
    new_data = copy.deepcopy(data_)
    return _sort_item(new_data, aggregation_desc, "aggregations")

def _sort_item(data_: dict[str, Any], item_desc: ItemDesc, type_name: str) -> dict[str, Any]:
    was_sorted, sorted_values = get_sorted_values(data_, type_name, item_desc)
    if was_sorted:
        grades = calculate_grades(sorted_values, item_desc)
        new_data = update_grades(data_, ["grades", item_desc.path, type_name, item_desc.name],
                                 grades.get_section_dict())
        sort_result = compare_section_or_aggregation_v2(sorted_values, grades, item_desc.name)
        new_data = update_section_data(new_data, [item_desc.path, type_name, item_desc.name],
                                       sort_result)
    else:
        new_data = data_
        unsort_result = {}
        for date, _ in sorted_values:
            unsort_result[date] = SectionModelV2.empty(item_desc.name, item_desc.time_convertible)
        new_data = update_section_data(new_data, [item_desc.path, type_name, item_desc.name],
                                       unsort_result)

    return new_data

def sort_sections(data_: dict[str, Any], sections: list[ItemDesc]) -> dict[str, Any]:
    new_data = copy.copy(data_)
    for section in sections:
        new_data = sort_section(new_data, section)
        print(f"section: {section.path}/{section.name} done")
    return new_data


def sort_aggregations(data_: dict[str, Any], aggregations: list[ItemDesc]) -> dict[str, Any]:
    new_data = copy.copy(data_)
    for aggregation in aggregations:
        new_data = sort_aggregation(new_data, aggregation)
    return new_data


def calculate_aggregations(data_: dict[str, Any], aggregation_types: dict[str, AggregationDesc]) -> dict[str, Any]:
    new_data: dict[str, Any] = copy.copy(data_)
    for aggregation in aggregation_types.keys():
        for training_key, training in new_data["trainings"].items():
            path = aggregation_types[aggregation].path
            if "aggregations" not in training[path]:
                training[path]["aggregations"] = {}
            agg_fce = create_calculate_aggregation(aggregation_types)
            aggregation_value: dict[str, Any] | None = agg_fce(new_data, training_key, aggregation)
            if aggregation_value:
                training[path]["aggregations"][aggregation] = aggregation_value
    return new_data


def prepare_sections(data: dict[str, Any], index_data: IndexDataV2) -> dict[str, Any]:
    new_data: dict[str, Any] = copy.copy(data)
    for path in index_data.paths:
        path_obj: PathProperties = index_data.get_path_props(path)
        sections = path_obj.section_keys
        section_objs = [path_obj.get_section_props(section) for section in sections]
        new_data = sort_sections(new_data, section_objs)
    return new_data


def prepare_aggregations(data: dict[str, Any], index_data: IndexDataV2) -> dict[str, Any]:
    new_data: dict[str, Any] = copy.copy(data)
    for path in index_data.paths:
        path_obj: PathProperties = index_data.get_path_props(path)
        new_data = calculate_aggregations(new_data, path_obj.aggregations)
        aggregations = path_obj.aggregation_keys
        aggregation_objs = [path_obj.get_aggregation_props(agg) for agg in aggregations]
        new_data = sort_aggregations(new_data, aggregation_objs)
    return new_data


def prepare_data(index_data: IndexData, from_: str, to_: str) -> dict[str, Any]:
    return {}