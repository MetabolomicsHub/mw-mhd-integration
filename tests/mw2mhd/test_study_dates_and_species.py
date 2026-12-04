import datetime
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from mw2mhd.v1_0.builder import MhdDatasetBuilder_v1_0

SUMMARY = {"submission_date": "2018-07-09", "release_date": "2019-04-17"}


def test_dates_come_from_summary_when_mwtab_has_none():
    submission, release = MhdDatasetBuilder_v1_0().resolve_study_dates({}, {}, SUMMARY)
    assert submission.date() == datetime.date(2018, 7, 9)
    assert release.date() == datetime.date(2019, 4, 17)


def test_mwtab_dates_are_preferred_over_summary():
    submission, release = MhdDatasetBuilder_v1_0().resolve_study_dates(
        {"SUBMISSION_DATE": "2020-01-02"}, {"RELEASE_DATE": "2021-03-04"}, SUMMARY
    )
    assert submission.date() == datetime.date(2020, 1, 2)
    assert release.date() == datetime.date(2021, 3, 4)


def test_missing_dates_are_none_and_warn():
    with patch("mw2mhd.v1_0.builder.logger") as log:
        result = MhdDatasetBuilder_v1_0().resolve_study_dates(
            {}, {}, {"release_date": "-"}
        )
    assert result == (None, None)
    assert log.warning.call_count == 2


def test_create_study_uses_summary_dates():
    graph = Mock(objects={})
    study = MhdDatasetBuilder_v1_0().create_study(
        graph,
        {"STUDY_TITLE": "t"},
        {},
        "ST001000",
        SimpleNamespace(
            id_="cv-value:data-provider:00000000-0000-0000-0000-000000000000"
        ),
        summary=SUMMARY,
    )
    assert study.submission_date.date() == datetime.date(2018, 7, 9)
    assert study.public_release_date.date() == datetime.date(2019, 4, 17)


def _link_values(subject_section, factors, definitions):
    graph = Mock(objects={})
    context = SimpleNamespace(
        mw_data={"analysis": {"AN1": {}}},
        mhd_builder=graph,
        mhd_study=object(),
        mw_study_id="ST1",
        first_analysis={
            "SUBJECT": subject_section,
            "SUBJECT_SAMPLE_FACTORS": [{"Sample ID": "s1", "Factors": factors}],
        },
    )
    MhdDatasetBuilder_v1_0().process_study_design(
        context, {"AN1": object()}, definitions, {}
    )
    return [
        call.args[2]
        for call in graph.link.call_args_list
        if call.args[1] == "has-characteristic-value"
    ]


@pytest.mark.parametrize("species", ["Homo sapiens", " Homo sapiens "])
def test_subject_gets_study_species_when_factors_have_no_organism(species):
    value = object()
    linked = _link_values(
        {"SUBJECT_SPECIES": species},
        {"Diagnosis": "CD"},
        {"organism": {"homo sapiens": (object(), object(), value)}},
    )
    assert linked == [value]


def test_no_species_means_no_invented_characteristic():
    assert (
        _link_values(
            {}, {"Diagnosis": "CD"}, {"organism": {"not available": (1, 2, 3)}}
        )
        == []
    )


def test_factor_organism_wins_over_study_species():
    human, mouse = object(), object()
    linked = _link_values(
        {"SUBJECT_SPECIES": "Homo sapiens"},
        {"Species": "Mus musculus"},
        {
            "organism": {
                "homo sapiens": (object(), object(), human),
                "mus musculus": (object(), object(), mouse),
            }
        },
    )
    assert linked == [mouse]
