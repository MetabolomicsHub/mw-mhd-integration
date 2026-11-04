from pathlib import Path

import pytest
from click.testing import CliRunner
from mhd_model.model.definitions import (
    MHD_MODEL_V1_0_DEFAULT_SCHEMA_NAME,
    MHD_MODEL_V1_0_LEGACY_PROFILE_NAME,
    MHD_MODEL_V1_0_MS_PROFILE_NAME,
)

from mw2mhd.commands.cli import cli

TEST_DATA = Path(__file__).parents[1] / "data" / "ST005293"


@pytest.mark.parametrize(
    ("command_name", "profile_uri", "mhd_id"),
    [
        ("to-mhd-legacy-file", MHD_MODEL_V1_0_LEGACY_PROFILE_NAME, None),
        ("to-mhd-ms-file", MHD_MODEL_V1_0_MS_PROFILE_NAME, "MHD000001"),
    ],
)
def test_convert_subcommands_use_study_input_fixture(
    command_name, profile_uri, mhd_id, tmp_path: Path, monkeypatch
):
    from mw2mhd.commands.convert import convert_mhd_legacy_file, convert_mhd_ms_file

    command_module = (
        convert_mhd_legacy_file
        if command_name == "to-mhd-legacy-file"
        else convert_mhd_ms_file
    )
    assert (TEST_DATA / "ST005293_AN009067.json").is_file()
    assert (TEST_DATA / "ST005293_metabolites.json").is_file()
    assert (TEST_DATA / "ST005293_files.json").is_file()
    captured = {}

    class FakeConvertor:
        def convert(self, **kwargs):
            captured["convert_args"] = kwargs

    class FakeFactory:
        def get_convertor(self, **kwargs):
            captured["factory_args"] = kwargs
            return FakeConvertor()

    monkeypatch.setattr(command_module, "Mw2MhdConvertorFactory", FakeFactory)
    monkeypatch.setattr(command_module, "configure_logging", lambda **kwargs: None)

    output_dir = tmp_path / "output"
    args = [
        "convert",
        command_name,
        "--mw-study-id",
        "ST005293",
        "--input-dir",
        str(TEST_DATA),
        "--output-dir",
        str(output_dir),
    ]
    if mhd_id:
        args.extend(["--mhd-id", mhd_id])

    result = CliRunner().invoke(cli, args)

    assert result.exit_code == 0, result.output
    assert "ST005293 is converted successfully." in result.output
    assert captured["factory_args"] == {
        "target_mhd_model_schema_uri": MHD_MODEL_V1_0_DEFAULT_SCHEMA_NAME,
        "target_mhd_model_profile_uri": profile_uri,
    }
    assert captured["convert_args"]["repository_identifier"] == "ST005293"
    assert captured["convert_args"]["mw_tab_input_folder_path"] == str(TEST_DATA)
    assert captured["convert_args"]["mhd_identifier"] == mhd_id
    assert output_dir.is_dir()


def test_convert_group_help_lists_both_profiles():
    result = CliRunner().invoke(cli, ["convert", "--help"])

    assert result.exit_code == 0
    assert "to-mhd-legacy-file" in result.output
    assert "to-mhd-ms-file" in result.output
