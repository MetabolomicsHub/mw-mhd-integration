from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from mhd_model.model.v1_0.dataset.profiles.base.graph_nodes import MolecularEntity

from mw2mhd.v1_0.builder import MhdDatasetBuilder_v1_0, metabolite_records_from_json
from mw2mhd.v1_0.definitions import InvalidDatasetInput

SOURCE = Path("ST005363_metabolites.json")
RECORDS = {"1": {"analysis_id": "AN009220", "metabolite_name": "L-Alanine"}}


@pytest.mark.parametrize("document", [RECORDS, {"metabolites": RECORDS}])
def test_flat_and_wrapped_records_produce_a_reported_metabolite(document):
    builder = Mock()
    study = SimpleNamespace(repository_identifier="ST005363")
    assay = object()
    context = SimpleNamespace(
        mw_data={"metabolites": metabolite_records_from_json(document, SOURCE)},
        mhd_builder=builder,
        mhd_study=study,
    )

    MhdDatasetBuilder_v1_0().create_reported_metabolites(context, {"AN009220": assay})

    builder.add.assert_called_once()
    entity = builder.add.call_args.args[0]
    assert isinstance(entity, MolecularEntity)
    assert entity.name == "L-Alanine"
    builder.link.assert_any_call(
        study, "reports", entity, reverse_relationship_name="reported-in"
    )
    builder.link.assert_any_call(
        assay, "reports", entity, reverse_relationship_name="reported-in"
    )


@pytest.mark.parametrize("document", [{}, {"metabolites": {}}, {"metabolites": []}])
def test_empty_metabolites_are_allowed(document):
    assert metabolite_records_from_json(document, SOURCE) == {}


@pytest.mark.parametrize(
    "document", [[], {"metabolites": ["invalid"]}, {"1": "invalid"}]
)
def test_malformed_metabolites_are_not_silently_dropped(document):
    with pytest.raises(InvalidDatasetInput, match=r"ST005363_metabolites\.json"):
        metabolite_records_from_json(document, SOURCE)
