import logging
from pathlib import Path

import click
from mhd_model.model.definitions import (
    MHD_MODEL_V1_0_DEFAULT_SCHEMA_NAME,
    MHD_MODEL_V1_0_MS_PROFILE_NAME,
)

from mw2mhd.config import Mw2MhdConfiguration
from mw2mhd.convertor_factory import Mw2MhdConvertorFactory
from mw2mhd.logging_utils import configure_logging

logger = logging.getLogger(__name__)


@click.command(name="to-mhd-ms-file", no_args_is_help=True)
@click.option(
    "--mw-study-id",
    required=True,
    help="Metabolomics Workbench Study Id.",
)
@click.option(
    "--input-dir",
    required=True,
    help="Input directory that contains analysis, metabolites, and files json files.",
)
@click.option(
    "--output-dir",
    default="outputs",
    show_default=True,
    help="Output directory for MHD file",
)
@click.option(
    "--mhd-id",
    help="MHD Accession.",
    required=True,
)
@click.option(
    "--output-filename",
    default=None,
    help="MHD filename (e.g., MHD000001_mhd.json, ST000001_mhd.json)",
)
@click.option(
    "--ontology-lookup-db-path",
    help="Ontology lookup database path",
)
@click.option(
    "--log-file",
    default=None,
    help=("Path to write a conversion log. Defaults to <output-dir>/conversion.log."),
)
@click.option(
    "--verbose",
    is_flag=True,
    help="Write DEBUG logs and full exception tracebacks.",
)
def convert_to_mhd_ms_profile_task(
    mw_study_id: str,
    mhd_id: str,
    input_dir: str,
    output_dir: str,
    output_filename: str | None,
    log_file: str | None,
    verbose: bool,
    ontology_lookup_db_path: None | str = None,
):
    """Convert a study to the MHD mass-spectrometry profile."""

    mhd_identifier = mhd_id
    target_mhd_model_schema_uri = MHD_MODEL_V1_0_DEFAULT_SCHEMA_NAME
    target_mhd_model_profile_uri = MHD_MODEL_V1_0_MS_PROFILE_NAME
    repository_name = "Metabolomics Workbench"

    factory = Mw2MhdConvertorFactory()
    convertor = factory.get_convertor(
        target_mhd_model_schema_uri=target_mhd_model_schema_uri,
        target_mhd_model_profile_uri=target_mhd_model_profile_uri,
    )
    mhd_output_root_path = Path(output_dir)
    mhd_output_root_path.mkdir(exist_ok=True, parents=True)
    log_file_path = (
        Path(log_file) if log_file else mhd_output_root_path / "conversion.log"
    )
    configure_logging(log_file_path=log_file_path, verbose=verbose)
    logger.info("Writing conversion log to %s", log_file_path)
    try:
        config = Mw2MhdConfiguration()
        convertor.convert(
            repository_name=repository_name,
            repository_identifier=mw_study_id,
            mhd_identifier=mhd_identifier,
            mhd_output_folder_path=mhd_output_root_path,
            mw_tab_input_folder_path=input_dir,
            mhd_output_filename=output_filename,
            config=config,
            ontology_lookup_db_path=ontology_lookup_db_path,
        )

        click.echo(f"{mw_study_id} is converted successfully.")
    except Exception as ex:
        if verbose:
            logger.exception("Error converting study %s", mw_study_id)
        else:
            logger.error("Error converting study %s: %s", mw_study_id, ex)
        raise click.ClickException(f"{mw_study_id} conversion failed: {ex!s}") from ex
