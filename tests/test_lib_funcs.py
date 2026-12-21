import os
from pathlib import Path

from libRunning.config import set_config
from libRunning.model.printing import (
    CellIdentModel,
    CompareModel,
    DashboardModel,
    GradeModel,
    RouteModel,
    SectionsModel,
    TrainingModel, SectionModel,
)
from libRunning.core.lib_func import (
    get_aggregation,
    get_aggregation_grades,
    get_compare,
    get_dashboard,
    get_date,
    get_dates,
    get_routes,
    get_section,
    get_section_grades,
    get_sections,
    get_aggregations,
    get_dashboard_sections,
    get_dashboard_aggregations, get_route_paths,
)
from libRunning.model.aggregation_desc import SortDefinition


def _prepare_config(config_rel_path: str) -> None:
    folder = os.path.dirname(os.path.realpath(__file__))
    new_config_file = str(Path(folder, config_rel_path))
    set_config(new_config_file)


def test_get_routes() -> None:
    _prepare_config("./data/config.toml")
    routes = get_routes()
    assert len(routes) == 1
    assert routes[0].name == "tich"


def test_get_dates() -> None:
    _prepare_config("data/config.toml")
    trainings = get_dates(RouteModel(name="tich", description=""))
    assert len(trainings) == 2
    assert trainings[0] == "2026-02-14"
    assert trainings[1] == "2026-03-03"

def assert_contains_sections(sections: list[str], items: list[SectionModel]) -> None:
    for section in sections:
        found = False
        for item in items:
            if item.name == section:
                found = True
            assert True
        if not found:
            assert False

def test_get_date() -> None:
    _prepare_config("data/config.toml")
    training: TrainingModel = get_date(RouteModel(name="tich", description=""), "2026-02-14")
    assert training.date == "2026-02-14"
    assert len(training.sections["time"]) == 11
    assert_contains_sections(
        ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"],
        training.sections["time"])
    assert len(training.sections["tf"]) == 11
    assert_contains_sections(
        ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"],
        training.sections["tf"])
    assert len(training.sections["tf-level"]) == 5
    assert_contains_sections(
        ["L1", "L2", "L3", "L4", "L5"],
        training.sections["tf-level"])
    assert len(training.aggregations["time"]) == 2
    assert_contains_sections(
        ["ten", "total"],
        training.aggregations["time"])


def test_get_date_extra_kms() -> None:
    _prepare_config("data/config3.toml")
    training: TrainingModel = get_date(RouteModel(name="prok", description=""), "2026-08-08")
    assert training.date == "2026-08-08"
    assert len(training.sections["time"]) == 10
    assert_contains_sections(
        ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km"],
        training.sections["time"])
    assert len(training.sections["tf"]) == 10
    assert_contains_sections(
        ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km"],
        training.sections["tf"])
    assert len(training.aggregations["time"]) == 1
    assert_contains_sections(
        ["total"],
        training.aggregations["time"])


def test_get_section() -> None:
    _prepare_config("data/config.toml")
    result: dict[str, SectionsModel] = get_section(RouteModel(name="tich", description=""), "1.km", mark_date="2026-01-02")
    assert sorted(list(result.keys())) == sorted(["time", "tf"])
    assert result["tf"].mark_date == "2026-01-02"
    assert result["time"].mark_date == "2026-01-02"
    assert sorted(list(result["time"].date_sections.keys())) == [
        "2026-02-14", "2026-03-03"
    ]
    assert sorted(list(result["tf"].date_sections.keys())) == [
        "2026-02-14", "2026-03-03"
    ]


def test_get_section_missing_in_any_training() -> None:
    _prepare_config("data/config3.toml")
    result: dict[str, SectionsModel] = get_section(RouteModel(name="prok", description=""), "10.km", mark_date="")
    assert sorted(list(result.keys())) == sorted(["tf", "time"])


def test_get_sections() -> None:
    _prepare_config("data/config.toml")
    result: dict[str, list[str]] = get_sections(RouteModel(name="tich", description=""))
    assert list(result.keys()) == ["time", "tf", "tf-level"]
    assert result["time"] == ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"]
    assert result["tf"] == ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"]
    assert result["tf-level"] == ["L1", "L2", "L3", "L4", "L5"]


def test_get_aggregations() -> None:
    _prepare_config("data/config.toml")
    result: dict[str, list[str]] = get_aggregations(RouteModel(name="tich", description=""))
    assert list(result.keys()) == ["time"]
    assert result["time"] == ["total", "ten"]

def test_get_aggregation() -> None:
    _prepare_config("data/config.toml")
    result: dict[str, SectionsModel] = get_aggregation(RouteModel(name="tich", description=""),
                                                       "ten", mark_date="2026-01-02")
    assert sorted(list(result.keys())) == sorted(["time"])
    assert result["time"].mark_date == "2026-01-02"
    assert sorted(list(result["time"].date_sections.keys())) == [
        "2026-02-14", "2026-03-03"
    ]
    assert result["time"].date_sections["2026-02-14"] == SectionModel(
        name='ten', value=3450, order=1, grade=1, lost=0, time_convertible=True,
        sort_def=SortDefinition.LESS_IS_BEST)
    assert result["time"].date_sections["2026-03-03"] == SectionModel(
        name='ten', value=3991, order=2, grade=5, lost=541, time_convertible=True,
        sort_def=SortDefinition.LESS_IS_BEST)

def test_get_aggregation_missing_in_any_training() -> None:
    _prepare_config("data/config3.toml")
    result: dict[str, SectionsModel] = get_aggregation(RouteModel(name="prok", description=""), "total", mark_date="")
    assert sorted(list(result.keys())) == sorted(["time"])


def test_get_section_grades() -> None:
    _prepare_config("data/config.toml")
    result: list[GradeModel] = get_section_grades(RouteModel(name="tich", description=""), "time", "1.km")
    assert len(result) == 5

def test_get_section_grades_not_time_convertible() -> None:
    _prepare_config("data/config.toml")
    result: list[GradeModel] = get_section_grades(RouteModel(name="tich", description=""), "tf", "1.km")
    assert len(result) == 5
    for idx in range(5):
        assert result[idx].time_convertible is False


def test_get_aggregation_grades() -> None:
    _prepare_config("data/config.toml")
    result: list[GradeModel] = get_aggregation_grades(RouteModel(name="tich", description=""), "time", "total")
    assert len(result) == 5


def test_get_dashboard() -> None:
    _prepare_config("data/config.toml")
    result: DashboardModel = get_dashboard(RouteModel(name="tich", description=""), path="time", sections=["1.km", "2.km", "3.km", "4.km"],
                                           aggregations=["ten"])
    assert result.sections == ["1.km", "2.km", "3.km", "4.km"]
    assert result.aggregations == ["ten"]
    assert len(list(result.data.keys())) == 10
    assert sorted(list(result.data.keys())) == sorted([
        CellIdentModel("2026-02-14", "1.km", True),
        CellIdentModel("2026-02-14", "2.km", True),
        CellIdentModel("2026-02-14", "3.km", True),
        CellIdentModel("2026-02-14", "4.km", True),
        CellIdentModel("2026-02-14", "ten", False),
        CellIdentModel("2026-03-03", "1.km", True),
        CellIdentModel("2026-03-03", "2.km", True),
        CellIdentModel("2026-03-03", "3.km", True),
        CellIdentModel("2026-03-03", "4.km", True),
        CellIdentModel("2026-03-03", "ten", False),
    ])

def test_get_dashboard_missing_sections() -> None:
    _prepare_config("data/config2.toml")
    all_sections = ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"]
    result: DashboardModel = get_dashboard(RouteModel(name="tich", description=""), path="time",
                                           sections=all_sections,
                                           aggregations=["ten"])
    assert result.sections == all_sections
    assert result.aggregations == ["ten"]
    assert len(list(result.data.keys())) == 25
    assert sorted(list(result.data.keys())) == sorted([
        CellIdentModel("2026-01-01", "1.km", True),
        CellIdentModel("2026-01-01", "2.km", True),
        CellIdentModel("2026-01-01", "3.km", True),
        CellIdentModel("2026-01-01", "4.km", True),
        CellIdentModel("2026-01-01", "5.km", True),
        CellIdentModel("2026-01-01", "6.km", True),
        CellIdentModel("2026-02-14", "1.km", True),
        CellIdentModel("2026-02-14", "2.km", True),
        CellIdentModel("2026-02-14", "3.km", True),
        CellIdentModel("2026-02-14", "4.km", True),
        CellIdentModel("2026-02-14", "5.km", True),
        CellIdentModel("2026-02-14", "6.km", True),
        CellIdentModel("2026-02-14", "7.km", True),
        CellIdentModel("2026-03-03", "1.km", True),
        CellIdentModel("2026-03-03", "2.km", True),
        CellIdentModel("2026-03-03", "3.km", True),
        CellIdentModel("2026-03-03", "4.km", True),
        CellIdentModel("2026-03-03", "5.km", True),
        CellIdentModel("2026-03-03", "6.km", True),
        CellIdentModel("2026-03-03", "7.km", True),
        CellIdentModel("2026-03-03", "8.km", True),
        CellIdentModel("2026-03-03", "9.km", True),
        CellIdentModel("2026-03-03", "10.km", True),
        CellIdentModel("2026-03-03", "11.km", True),
        CellIdentModel("2026-03-03", "ten", False),
    ])


def test_get_compare() -> None:
    _prepare_config("data/config.toml")
    result: CompareModel = get_compare(RouteModel(name="tich", description=""), date_1="2026-02-14",
                                       date_2="2026-03-03")
    assert len(result.data_1.get_section_paths()) == len(result.data_2.get_section_paths()) == 3
    assert (result.data_1.get_path_sections("time") == result.data_2.get_path_sections("time")
            == ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"])
    assert len(result.data_1.get_aggregation_paths()) == len(result.data_2.get_aggregation_paths()) == 3
    assert result.data_1.get_path_aggregations("time") == result.data_2.get_path_aggregations("time") == ["total", "ten"]


def test_get_dashboard_sections() -> None:
    _prepare_config("data/config.toml")
    all_sections = ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"]
    time_sections = get_dashboard_sections(RouteModel(name="tich", description=""), "time")
    assert time_sections == all_sections
    tf_sections = get_dashboard_sections(RouteModel(name="tich", description=""), "tf")
    assert tf_sections == all_sections


def test_get_dashboard_aggregations() -> None:
    _prepare_config("data/config.toml")
    time_aggregations = get_dashboard_aggregations(RouteModel(name="tich", description=""), "time")
    assert time_aggregations == ["total", "ten"]
    tf_aggregations = get_dashboard_aggregations(RouteModel(name="tich", description=""), "tf")
    assert tf_aggregations == []


def test_get_route_paths() -> None:
    _prepare_config("data/config.toml")
    paths: list[str] = get_route_paths(RouteModel(name="tich", description=""))
    assert paths == ["time", "tf", "tf-level"]


def test_get_dashboard_more_routes_index() -> None:
    _prepare_config("data/config3.toml")
    all_sections = ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km", "11.km"]
    result: DashboardModel = get_dashboard(RouteModel(name="tich", description=""), path="time",
                                           sections=all_sections,
                                           aggregations=["ten"])
    assert result.sections == all_sections
    assert result.aggregations == ["ten"]
    assert len(list(result.data.keys())) == 25
    all_sections = ["1.km", "2.km", "3.km", "4.km", "5.km", "6.km", "7.km", "8.km", "9.km", "10.km"]
    result2: DashboardModel = get_dashboard(RouteModel(name="prok", description=""), path="time",
                                            sections=all_sections,
                                            aggregations=["total"])
    assert result2.sections == all_sections
    assert result2.aggregations == ["total"]
    assert len(list(result2.data.keys())) == 17
    assert sorted(list(result2.data.keys())) == sorted([
        CellIdentModel("2026-07-07", "1.km", True),
        CellIdentModel("2026-07-07", "2.km", True),
        CellIdentModel("2026-07-07", "3.km", True),
        CellIdentModel("2026-07-07", "4.km", True),
        CellIdentModel("2026-07-07", "5.km", True),
        CellIdentModel("2026-07-07", "6.km", True),
        CellIdentModel("2026-08-08", "1.km", True),
        CellIdentModel("2026-08-08", "2.km", True),
        CellIdentModel("2026-08-08", "3.km", True),
        CellIdentModel("2026-08-08", "4.km", True),
        CellIdentModel("2026-08-08", "5.km", True),
        CellIdentModel("2026-08-08", "6.km", True),
        CellIdentModel("2026-08-08", "7.km", True),
        CellIdentModel("2026-08-08", "8.km", True),
        CellIdentModel("2026-08-08", "9.km", True),
        CellIdentModel("2026-08-08", "10.km", True),
        CellIdentModel("2026-08-08", "total", False),
    ])