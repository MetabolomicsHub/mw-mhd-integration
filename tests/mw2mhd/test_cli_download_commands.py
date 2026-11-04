from pathlib import Path

from click.testing import CliRunner

from mw2mhd.commands.cli import cli


def test_download_group_help_lists_subcommands():
    result = CliRunner().invoke(cli, ["download", "--help"])

    assert result.exit_code == 0
    assert "mhd-converter-input" in result.output
    assert "mhd-file" in result.output
    assert "mhd-announcement-file" in result.output
    assert "--username" in result.output
    assert "--password" in result.output
    assert "--mw-server-url" in result.output


def test_download_subcommand_help_lists_shared_options():
    runner = CliRunner()
    for command in (
        "mhd-converter-input",
        "mhd-file",
        "mhd-announcement-file",
    ):
        result = runner.invoke(cli, ["download", command, "--help"])

        assert result.exit_code == 0, result.output
        assert "--username" in result.output
        assert "--password" in result.output
        assert "--mw-server-url" in result.output
        assert "Download options (place before subcommand)" in result.output


def test_download_input_subcommand_passes_context_and_input_path(
    tmp_path: Path, monkeypatch
):
    from mw2mhd.commands.download import download_mhd_input

    call = {}

    def fake_prepare_input_folder(study_id, **kwargs):
        call["study_id"] = study_id
        call.update(kwargs)
        return True

    monkeypatch.setattr(
        download_mhd_input, "prepare_input_folder", fake_prepare_input_folder
    )
    output_dir = tmp_path / "ST005293"
    result = CliRunner().invoke(
        cli,
        [
            "download",
            "--username",
            "test-user",
            "--password",
            "test-password",
            "--mw-server-url",
            "https://mw.example.test",
            "mhd-converter-input",
            "--mw-study-id",
            "ST005293",
            "--output-dir",
            str(output_dir),
        ],
    )

    assert result.exit_code == 0, result.output
    assert call == {
        "study_id": "ST005293",
        "output_folder_path": output_dir,
        "username": "test-user",
        "password": "test-password",
        "mw_server_url": "https://mw.example.test",
    }


def test_download_mhd_file_subcommand_passes_context(tmp_path: Path, monkeypatch):
    from mw2mhd.commands.download import download_mhd_file as command_module

    call = {}

    def fake_download_mhd_file(mhd_id, **kwargs):
        call["mhd_id"] = mhd_id
        call.update(kwargs)
        return "downloaded"

    monkeypatch.setattr(command_module, "download_mhd_file", fake_download_mhd_file)
    output_path = tmp_path / "MHD000001.json"
    result = CliRunner().invoke(
        cli,
        [
            "download",
            "--username",
            "test-user",
            "--password",
            "test-password",
            "--mw-server-url",
            "https://mw.example.test",
            "mhd-file",
            "--mhd-id",
            "MHD000001",
            "--output-file-path",
            str(output_path),
        ],
    )

    assert result.exit_code == 0, result.output
    assert output_path.parent.exists()
    assert call == {
        "mhd_id": "MHD000001",
        "output_file_path": str(output_path),
        "username": "test-user",
        "password": "test-password",
        "mw_server_url": "https://mw.example.test",
    }


def test_download_announcement_subcommand_passes_context(tmp_path: Path, monkeypatch):
    from mw2mhd.commands.download import download_announcement_file as command_module

    call = {}

    def fake_download_announcement(study_id, **kwargs):
        call["study_id"] = study_id
        call.update(kwargs)
        return "downloaded"

    monkeypatch.setattr(
        command_module,
        "download_mhd_announcement_file",
        fake_download_announcement,
    )
    output_path = tmp_path / "MHD000001.announcement.json"
    result = CliRunner().invoke(
        cli,
        [
            "download",
            "--username",
            "test-user",
            "--password",
            "test-password",
            "--mw-server-url",
            "https://mw.example.test",
            "mhd-announcement-file",
            "--mhd-id",
            "MHD000001",
            "--output-file-path",
            str(output_path),
        ],
    )

    assert result.exit_code == 0, result.output
    assert call == {
        "study_id": "MHD000001",
        "output_file_path": str(output_path),
        "username": "test-user",
        "password": "test-password",
        "mw_server_url": "https://mw.example.test",
    }
