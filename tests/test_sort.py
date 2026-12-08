import copy

import pytest

from libRunning.core.functions import sort_section, get_sorted_values, sort_aggregation, sort_sections
from libRunning.core.data_reader import DataReader
from libRunning.model.aggregation_desc import SortDefinition
from libRunning.model.index_data import ItemDesc

data = {
        "trainings": {
            "2026-01-01": {
                "time": {
                    "sections": {
                        "1.km": {"value": 100}
                    },
                    "aggregations": {
                        "total": {"value": 600}
                    }
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 120}
                    },
                    "aggregations": {
                        "avg": {"value": 135}
                    }
                }
            },
            "2026-02-02": {
                "time": {
                    "sections": {
                        "1.km": {"value": 200}
                    },
                    "aggregations": {
                        "total": {"value": 550}
                    }
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 140}
                    },
                    "aggregations": {
                        "avg": {"value": 139}
                    }
                }
            },
            "2026-03-03": {
                "time": {
                    "sections": {
                        "1.km": {"value": 150}
                    },
                    "aggregations": {
                        "total": {"value": 575}
                    }
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 130}
                    },
                    "aggregations": {
                        "avg": {"value": 141}
                    }
                }
            },
            "2026-04-04": {
                "time": {
                    "sections": {
                        "1.km": {"value": 190}
                    },
                    "aggregations": {
                        "total": {"value": 590}
                    }
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 150}
                    },
                    "aggregations": {
                        "avg": {"value": 140}
                    }
                }
            },
        }
    }

@pytest.mark.parametrize(
    "section_desc, expected_ok, expected_data",
    (
        (
            ItemDesc(name="1.km", path="time", sort_definition=SortDefinition.LESS_IS_BEST, time_convertible=True),
            True,
            [("2026-01-01", 100), ("2026-03-03", 150), ("2026-04-04", 190), ("2026-02-02", 200)]
        ),
        (
            ItemDesc(name="1.km", path="time", sort_definition=SortDefinition.MORE_IS_BEST, time_convertible=True),
            True,
            [("2026-02-02", 200), ("2026-04-04", 190), ("2026-03-03", 150), ("2026-01-01", 100)]
        ),
        (
            ItemDesc(name="1.km", path="time", sort_definition=SortDefinition.DO_NOT_SORT, time_convertible=True),
            False,
            [('2026-01-01', 100), ('2026-02-02', 200), ('2026-03-03', 150), ('2026-04-04', 190),]
        ),
        (
            ItemDesc(name="1.km", path="tf", sort_definition=SortDefinition.LESS_IS_BEST, time_convertible=False),
            True,
            [("2026-01-01", 120), ("2026-03-03", 130), ("2026-02-02", 140), ("2026-04-04", 150)]
        ),
    )
)
def test_get_sorted_values(section_desc: ItemDesc, expected_ok: bool, expected_data: list[tuple[str, int]]) -> None:
    ok, sorted_data = get_sorted_values(data, "sections", section_desc)
    assert ok == expected_ok
    assert sorted_data == expected_data


@pytest.mark.parametrize(
    "section_desc, expected",
    (
        (ItemDesc(name="1.km", path="time", sort_definition=SortDefinition.LESS_IS_BEST, time_convertible=True),
         {"2026-01-01": {"value": 100, "order": 1, "grade": 1, "lost": 0, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-02-02": {"value": 200, "order": 4, "grade": 5, "lost": 100, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-03-03": {"value": 150, "order": 2, "grade": 3, "lost": 50, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-04-04": {"value": 190, "order": 3, "grade": 5, "lost": 90, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST}
          }),
        (ItemDesc(name="1.km", path="tf", sort_definition=SortDefinition.LESS_IS_BEST, time_convertible=False),
         {"2026-01-01": {"value": 120, "order": 1, "grade": 1, "lost": 0, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-02-02": {"value": 140, "order": 3, "grade": 4, "lost": 20, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-03-03": {"value": 130, "order": 2, "grade": 2, "lost": 10, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-04-04": {"value": 150, "order": 4, "grade": 5, "lost": 30, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST}
          }),
        (ItemDesc(name="1.km", path="time", sort_definition=SortDefinition.DO_NOT_SORT, time_convertible=True),
          {"2026-01-01": {"value": 100, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT},
          "2026-02-02": {"value": 200, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT},
          "2026-03-03": {"value": 150, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT},
          "2026-04-04": {"value": 190, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT}
          }),
    )
)
def test_sort_section(section_desc: ItemDesc, expected: dict[str, dict]) -> None:
    new_data = sort_section(data, section_desc)
    reader = DataReader(new_data)

    for date in expected.keys():
        assert reader.get_section_node(date, section_desc.path, section_desc.name) == expected[date]



@pytest.mark.parametrize(
    "aggregation_desc, expected",
    (
        (ItemDesc(name="total", path="time", sort_definition=SortDefinition.LESS_IS_BEST, time_convertible=True),
         {"2026-01-01": {"value": 600, "order": 4, "grade": 5, "lost": 50, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-02-02": {"value": 550, "order": 1, "grade": 1, "lost": 0, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-03-03": {"value": 575, "order": 2, "grade": 3, "lost": 25, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-04-04": {"value": 590, "order": 3, "grade": 5, "lost": 40, "time_convertible": True,
                         "sort_def": SortDefinition.LESS_IS_BEST}
          }),
        (ItemDesc(name="avg", path="tf", sort_definition=SortDefinition.LESS_IS_BEST, time_convertible=False),
         {"2026-01-01": {"value": 135, "order": 1, "grade": 1, "lost": 0, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-02-02": {"value": 139, "order": 2, "grade": 4, "lost": 4, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-03-03": {"value": 141, "order": 4, "grade": 5, "lost": 6, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST},
          "2026-04-04": {"value": 140, "order": 3, "grade": 5, "lost": 5, "time_convertible": False,
                         "sort_def": SortDefinition.LESS_IS_BEST}
          }),
        (ItemDesc(name="total", path="time", sort_definition=SortDefinition.DO_NOT_SORT, time_convertible=True),
         {"2026-01-01": {"value": 600, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT},
          "2026-02-02": {"value": 550, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT},
          "2026-03-03": {"value": 575, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT},
          "2026-04-04": {"value": 590, "order": -1, "grade": -1, "lost": -1, "time_convertible": True,
                         "sort_def": SortDefinition.DO_NOT_SORT}
          }),
    )
)
def test_sort_aggregation(aggregation_desc: ItemDesc, expected: dict[str, dict]) -> None:
    new_data = sort_aggregation(data, aggregation_desc)
    reader = DataReader(new_data)

    for date in expected.keys():
        assert reader.get_aggregation_node(date, aggregation_desc.path, aggregation_desc.name) == expected[date]


data_2 = {
        "trainings": {
            "2026-01-01": {
                "time": {
                    "sections": {
                        "1.km": {"value": 100},
                        "2.km": {"value": 200},
                        "3.km": {"value": 300}
                    },
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 120},
                        "2.km": {"value": 140},
                        "3.km": {"value": 160}
                    },
                }
            },
            "2026-02-02": {
                "time": {
                    "sections": {
                        "1.km": {"value": 200},
                        "2.km": {"value": 210}
                    },
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 140},
                        "2.km": {"value": 150}
                    },
                }
            },
            "2026-03-03": {
                "time": {
                    "sections": {
                        "1.km": {"value": 150},
                        "2.km": {"value": 150}
                    },
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 130},
                        "2.km": {"value": 130}
                    },
                }
            },
            "2026-04-04": {
                "time": {
                    "sections": {
                        "1.km": {"value": 190}
                    },
                },
                "tf": {
                    "sections": {
                        "1.km": {"value": 150}
                    },
                }
            },
        }
    }

def test_sort_missing_sections() -> None:
    items_desc: list[ItemDesc] = [
        ItemDesc(name="1.km", path="time", time_convertible=True, sort_definition=SortDefinition.LESS_IS_BEST),
        ItemDesc(name="2.km", path="time", time_convertible=True, sort_definition=SortDefinition.LESS_IS_BEST),
        ItemDesc(name="3.km", path="time", time_convertible=True, sort_definition=SortDefinition.LESS_IS_BEST),
        ItemDesc(name="1.km", path="tf", time_convertible=True, sort_definition=SortDefinition.LESS_IS_BEST),
        ItemDesc(name="2.km", path="tf", time_convertible=True, sort_definition=SortDefinition.LESS_IS_BEST),
        ItemDesc(name="3.km", path="tf", time_convertible=True, sort_definition=SortDefinition.LESS_IS_BEST),
    ]
    new_data = sort_sections(data_2, items_desc)
    reader = DataReader(new_data)
    time_sections = reader.get_path_sections("time")
    assert sorted(time_sections) == sorted(["1.km", "2.km", "3.km"])
    tf_sections = reader.get_path_sections("tf")
    assert sorted(tf_sections) == sorted(["1.km", "2.km", "3.km"])