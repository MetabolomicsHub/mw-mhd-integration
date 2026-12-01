import sys
from pathlib import Path

import click

from mw2mhd.commands.download.subcommand import DownloadSubcommand
from mw2mhd.v1_0.mw_utils import prepare_input_folder


@click.command(name="mhd-converter-input", no_args_is_help=True, cls=DownloadSubcommand)
@click.option(
    "--mw-study-id",
    required=True,
    help="MW study id",
)
@click.option(
    "--output-dir",
    default="outputs",
    show_default=True,
    help="Output directory for MW study",
)
@click.pass_context
def download_mhd_input_task(
    ctx: click.Context,
    mw_study_id: str,
    output_dir: str,
):
    """Download a study's input files for conversion to MHD."""
    context = ctx.parent.obj
    url = context.get("mw_server_url")
    data = prepare_input_folder(
        mw_study_id,
        output_folder_path=Path(output_dir),
        username=context.get("username"),
        password=context.get("password"),
        mw_server_url=context.get("mw_server_url"),
    )
    if not data:
        click.echo(f"{mw_study_id} failed.")
        sys.exit(1)
    click.echo(f"{mw_study_id} is downloaded from {url} and saved to {output_dir}.")
