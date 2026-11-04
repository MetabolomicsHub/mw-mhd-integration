import sys

import click

from mw2mhd.commands.convert.convert_mhd_legacy_file import (
    convert_to_mhd_legacy_profile_task,
)
from mw2mhd.commands.convert.convert_mhd_ms_file import convert_to_mhd_ms_profile_task


@click.group(name="convert", context_settings={"help_option_names": ["-h", "--help"]})
def convert_group():
    """Convert Metabolomics Workbench metadata to MHD file formats."""


convert_group.add_command(convert_to_mhd_legacy_profile_task)
convert_group.add_command(convert_to_mhd_ms_profile_task)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        convert_group(["--help"])
    else:
        convert_group()
