import os
import sys

import click

from mw2mhd.commands.download.download_announcement_file import (
    download_mhd_announcement_file_task,
)
from mw2mhd.commands.download.download_mhd_file import download_mhd_file_task
from mw2mhd.commands.download.download_mhd_input import download_mhd_input_task


@click.group(name="download", context_settings={"help_option_names": ["-h", "--help"]})
@click.option(
    "--username",
    default=None,
    help="Metabolomics Workbench REST API username. "
    "If it is not defined, MW_REST_API_USERNAME environment variable will be used.",
)
@click.option(
    "--password",
    default=None,
    help="Metabolomics Workbench REST API password. "
    "If it is not defined, MW_REST_API_PASSWORD environment variable will be used.",
)
@click.option(
    "--mw-server-url",
    default=None,
    help="Metabolomics Workbench server URL to use for downloads. "
    "If it is not defined, MW_REST_API_SERVER_URL environment variable will be used.",
)
@click.pass_context
def download_group(ctx, username, password, mw_server_url):
    """Download study inputs and MHD files from Metabolomics Workbench."""
    ctx.ensure_object(dict)
    if not username:
        username = os.environ.get("MW_REST_API_USERNAME", None)
    if not password:
        password = os.environ.get("MW_REST_API_PASSWORD", None)

    if not mw_server_url:
        mw_server_url = os.environ.get("MW_REST_API_SERVER_URL", None)
        if not mw_server_url:
            mw_server_url = "https://www.metabolomicsworkbench.org"
            click.echo(f"mw-server-url is not defined. '{mw_server_url}' will be used.")
    ctx.obj["username"] = username
    ctx.obj["password"] = password
    ctx.obj["mw_server_url"] = mw_server_url


download_group.add_command(download_mhd_input_task)
download_group.add_command(download_mhd_file_task)
download_group.add_command(download_mhd_announcement_file_task)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        download_group(["--help"])
    else:
        download_group()
