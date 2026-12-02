from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from mw2mhd.v1_0.builder import MhdDatasetBuilder_v1_0


@pytest.mark.parametrize("column", ["Sample source", "Sample_source", "Tissue"])
def test_each_sample_uses_its_own_characteristic_value(column):
    graph = Mock(objects={})
    values = {name: object() for name in ("a172", "u87")}
    context = SimpleNamespace(
        mw_data={"analysis": {"AN1": {}}},
        mhd_builder=graph,
        mhd_study=object(),
        mw_study_id="ST005401",
        first_analysis={
            "SUBJECT_SAMPLE_FACTORS": [
                {"Sample ID": "first", "Factors": {column: "A172"}},
                {"Sample ID": "second", "Factors": {column: "U87"}},
                {"Sample ID": "missing", "Factors": {}},
            ]
        },
    )
    definitions = {
        "organism part": {
            name: (object(), object(), value) for name, value in values.items()
        }
    }
    MhdDatasetBuilder_v1_0().process_study_design(
        context, {"AN1": object()}, definitions, {}
    )
    assigned = {
        call.args[0].name: call.args[2]
        for call in graph.link.call_args_list
        if call.args[1] == "has-characteristic-value"
    }
    assert assigned == {"first": values["a172"], "second": values["u87"]}


def test_characteristic_column_can_first_appear_in_a_later_row():
    graph = Mock(objects={})
    value = object()
    context = SimpleNamespace(
        mw_data={"analysis": {"AN1": {}}},
        mhd_builder=graph,
        mhd_study=object(),
        mw_study_id="ST1",
        first_analysis={
            "SUBJECT_SAMPLE_FACTORS": [
                {"Sample ID": "first", "Factors": {}},
                {"Sample ID": "second", "Factors": {"Species": "Human"}},
            ]
        },
    )
    MhdDatasetBuilder_v1_0().process_study_design(
        context,
        {"AN1": object()},
        {"organism": {"human": (object(), object(), value)}},
        {},
    )
    assigned = [
        call.args[0].name
        for call in graph.link.call_args_list
        if call.args[1] == "has-characteristic-value"
    ]
    assert assigned == ["second"]
