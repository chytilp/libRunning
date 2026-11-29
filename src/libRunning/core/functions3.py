import copy
from typing import Any

from libRunning.core.aggregation_functions import create_calculate_aggregation
from libRunning.core.grades2 import calculate_grades
from libRunning.core.sorting import compare_section_or_aggregation_v2
from libRunning.core.updater import update_grades, update_section_data
from libRunning.model.aggregation_desc import SortDefinition, AggregationDesc
from libRunning.model.index_data import ItemDesc


def get_sorted_values(data: dict[str, Any], type_name: str, item_desc: ItemDesc) -> tuple[bool, list[tuple[str, int]]]:
    # name in format path/sections/{section} or path/aggregations/{aggregation}
    # use value field !!!
    if item_desc.sort_definition == SortDefinition.DO_NOT_SORT:
        return False, []

    name: list[str] = [item_desc.path, type_name, item_desc.name]
    section_times: dict[str, int] = {}
    reverse: bool = item_desc.sort_definition == SortDefinition.MORE_IS_BEST
    for training_key, training_value in data["trainings"].items():
        tmp = training_value
        for name_part in name:
            tmp = tmp[name_part]
        assert isinstance(tmp, dict)
        assert isinstance(training_key, str)
        section_times[training_key] = tmp["value"]
    return True, sorted(section_times.items(), key=lambda kv: kv[1], reverse=reverse)


def sort_section(data: dict[str, Any], section_desc: ItemDesc) -> dict[str, Any]:
    return _sort_item(data, section_desc, "sections")

def sort_aggregation(data: dict[str, Any], aggregation_desc: ItemDesc) -> dict[str, Any]:
    return _sort_item(data, aggregation_desc, "aggregations")

def _sort_item(data: dict[str, Any], item_desc: ItemDesc, type_name: str) -> dict[str, Any]:
    was_sorted, sorted_values = get_sorted_values(data, type_name, item_desc)
    if was_sorted:
        grades = calculate_grades(sorted_values, item_desc)
        new_data = update_grades(data, ["grades", item_desc.path, type_name, item_desc.name],
                                 grades.get_section_dict())
        sort_result = compare_section_or_aggregation_v2(sorted_values, grades, item_desc.name)
        new_data = update_section_data(new_data, [item_desc.path, type_name, item_desc.name],
                                       sort_result)
    else:
        new_data = data
    return new_data

def sort_sections(data: dict[str, Any], sections: list[ItemDesc]) -> dict[str, Any]:
    new_data = copy.copy(data)
    for section in sections:
        new_data = sort_section(new_data, section)
    return new_data


def sort_aggregations(data: dict[str, Any], aggregations: list[ItemDesc]) -> dict[str, Any]:
    new_data = copy.copy(data)
    for aggregation in aggregations:
        new_data = sort_aggregation(new_data, aggregation)
    return new_data


def calculate_aggregations(data: dict[str, Any], aggregation_types: dict[str, AggregationDesc]) -> dict[str, Any]:
    new_data: dict[str, Any] = copy.copy(data)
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