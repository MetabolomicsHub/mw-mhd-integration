import sys
from pathlib import Path

import click

from mw2mhd.commands.download.subcommand import DownloadSubcommand
from mw2mhd.v1_0.mw_utils import download_mhd_announcement_file


@click.command(
    name="mhd-announcement-file", no_args_is_help=True, cls=DownloadSubcommand
)
@click.option(
    "--mhd-id",
    required=True,
    help="MHD accession",
)
@click.option(
    "--output-file-path",
    required=True,
    type=click.Path(path_type=str, dir_okay=False, writable=True),
    help="Path for the downloaded MHD announcement JSON file",
)
@click.pass_context
def download_mhd_announcement_file_task(
    ctx: click.Context,
    mhd_id: str,
    output_file_path: str,
):
    """Download an MHD announcement file by accession."""
    context = ctx.parent.obj
    Path(output_file_path).parent.mkdir(parents=True, exist_ok=True)
    url = context.get("mw_server_url")
    data = download_mhd_announcement_file(
        mhd_id,
        output_file_path=output_file_path,
        username=context.get("username"),
        password=context.get("password"),
        mw_server_url=context.get("mw_server_url"),
    )
    if not data:
        click.echo(f"{mhd_id} failed.")
        sys.exit(1)
    click.echo(f"{mhd_id} is downloaded from {url} and saved to {output_file_path}.")
