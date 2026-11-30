import json
import shutil
import uuid
from pathlib import Path

import pytest
from click.testing import CliRunner

from mw2mhd.commands.cli import cli


@pytest.fixture
def output_dir():
    path = Path(f".test-output/{uuid.uuid4().hex}")
    path.mkdir(parents=True, exist_ok=True)
    yield path
    shutil.rmtree(path)


@pytest.fixture
def input_dir():
    path = Path(f".test-output/{uuid.uuid4().hex}")
    path.mkdir(parents=True, exist_ok=True)
    yield path
    shutil.rmtree(path)


def test_cli_help_01():
    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    result = runner.invoke(cli, ["convert", "to-mhd-legacy-file", "--help"])
    assert result.exit_code == 0
    assert "--log-file" in result.output
    assert "--verbose" in result.output
    result = runner.invoke(cli, ["convert", "to-mhd-ms-file", "--help"])
    assert result.exit_code == 0
    assert "--log-file" in result.output
    assert "--verbose" in result.output
    result = runner.invoke(cli)
    assert result.exit_code == 2
    assert result.output.startswith("Usage")


@pytest.mark.parametrize(
    "study_id", ["ST000253", "ST002238", "ST004083", "ST004122", "ST004186"]
)
def test_download_studies(study_id: str, output_dir: Path):
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "download",
            "mhd-converter-input",
            "--mw-study-id",
            study_id,
            f"--output-dir={output_dir}",
        ],
    )
    assert result.exit_code == 0


@pytest.mark.parametrize(
    "study_id", ["ST000253", "ST002238", "ST004083", "ST004122", "ST004186"]
)
def test_create_mhd_files_01(study_id: str, output_dir: Path, input_dir: Path):
    runner = CliRunner()
    result = runner.invoke(cli, ["convert", "to-mhd-legacy-file", "--help"])
    assert result.exit_code == 0
    mhd_file_path = output_dir / f"{study_id}.mhd.json"

    result = runner.invoke(
        cli,
        [
            "download",
            "mhd-converter-input",
            "--mw-study-id",
            study_id,
            "--output-dir",
            str(input_dir),
        ],
    )

    result = runner.invoke(
        cli,
        [
            "convert",
            "to-mhd-legacy-file",
            "--mw-study-id",
            study_id,
            "--input-dir",
            str(input_dir),
            "--output-dir",
            str(output_dir),
            "--output-filename",
            mhd_file_path.name,
        ],
    )
    assert result.exit_code == 0
    assert mhd_file_path.exists()

    result = runner.invoke(cli, ["create", "announcement", "--help"])
    assert result.exit_code == 0

    # TODO: target_mhd_model_file_url should be updated
    target_mhd_model_file_url = (
        "https://www.metabolomicsworkbench.org/data/MHDMetadata.php?StudyID=" + study_id
    )
    announcement_file_path = output_dir / f"{study_id}.announcement.json"
    result = runner.invoke(
        cli,
        [
            "create",
            "announcement",
            "--mhd-id",
            study_id,
            "--mhd-common-data-file-path",
            str(mhd_file_path),
            "--target-mhd-common-data-file-url",
            target_mhd_model_file_url,
            f"--output-dir={output_dir}",
            "--output-filename=" + announcement_file_path.name,
        ],
    )

    assert result.exit_code == 0
    assert announcement_file_path.exists()

    result = runner.invoke(cli, ["validate", "mhd", "--help"])
    assert result.exit_code == 0
    output_path = output_dir / Path(f"{study_id}.mhd.validation.json")
    result = runner.invoke(
        cli,
        [
            "validate",
            "mhd",
            "--mhd-id",
            study_id,
            "--output-file-path",
            str(output_path),
            str(mhd_file_path),
        ],
    )
    assert result.exit_code == 0
    try:
        validation = json.loads(output_path.read_text())
        assert validation.get("success")
    except Exception as ex:
        pytest.fail(f"MHD validation file is not valid JSON: {ex}")

    result = runner.invoke(cli, ["validate", "announcement", "--help"])
    assert result.exit_code == 0

    output_path = output_dir / Path(f"{study_id}.announcement.validation.json")

    result = runner.invoke(
        cli,
        [
            "validate",
            "announcement",
            "--mhd-id",
            study_id,
            "--output-file-path",
            str(output_path),
            str(announcement_file_path),
        ],
    )
    try:
        validation = json.loads(output_path.read_text())
        assert validation.get("success")
    except Exception as ex:
        pytest.fail(f"MHD validation file is not valid JSON: {ex}")
    assert result.exit_code == 0
