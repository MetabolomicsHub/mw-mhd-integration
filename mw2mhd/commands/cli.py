import sys
import warnings
from pathlib import Path

import click
from mhd_model.commands.create.create import create_group
from mhd_model.commands.mhd_client.mhd_client import mhd_client_group
from mhd_model.commands.validate.validate import validate_group

from mw2mhd import __version__
from mw2mhd.commands.convert.convert import convert_group
from mw2mhd.commands.download.download import download_group
from mw2mhd.logging_utils import configure_logging

warnings.filterwarnings("ignore", category=UserWarning)


@click.group(
    context_settings={
        "help_option_names": ["-h", "--help"],
        "color": True,
    }
)
@click.version_option(__version__)
def cli():
    """Metabomics Workbench - MHD Integration CLI with subcommands."""


cli.add_command(convert_group)
cli.add_command(download_group)
cli.add_command(mhd_client_group)
cli.add_command(validate_group)
cli.add_command(create_group)

if __name__ == "__main__":
    configure_logging()
    sys.path.insert(0, str(Path.cwd()))
    if len(sys.argv) == 1:
        cli(["--help"])
    else:
        cli()
