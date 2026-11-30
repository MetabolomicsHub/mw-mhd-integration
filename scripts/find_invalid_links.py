import logging
import os
import pathlib

import dotenv

from mw2mhd.logging_utils import configure_logging
from mw2mhd.v1_0.mw_utils import (
    download_mhd_file,
    fetch_all_available_mw_studies,
    fetch_mw_analysis,
    fetch_mw_metabolites,
    fetch_mw_study_files,
    fetch_mw_study_summary,
)

logger = logging.getLogger(__name__)


def find_invalid_urls():
    configure_logging()
    dotenv.load_dotenv(dotenv_path=".env")
    username = os.environ.get("MW_REST_API_USERNAME", None)
    password = os.environ.get("MW_REST_API_PASSWORD", None)
    mw_server_url = os.environ.get("MW_REST_API_SERVER_URL", None)
    studies = fetch_all_available_mw_studies(reversed=False)
    force = True
    mw_tab_input_root_folder = pathlib.Path(".inputs2")
    mhd_files_root_path = pathlib.Path(".outputs/mhd")
    mw_mhd_file_root_folder = pathlib.Path(".outputs/mw_mhd_files")
    mw_mhd_file_root_folder.mkdir(parents=True, exist_ok=True)
    with pathlib.Path("invalid_urls.tsv").open("w") as f:
        for idx, study_id in enumerate(studies):
            if idx % 10 == 0:
                f.flush()
            logger.info(study_id)
            input_success = False
            output_folder_path = mw_tab_input_root_folder / study_id
            try:
                fetch_mw_analysis(
                    study_id=study_id,
                    output_folder_path=output_folder_path,
                    suffix="mwtab",
                    force=force,
                )
                input_success = True
            except TypeError as ex:
                if len(ex.args) > 0:
                    f.write(f"{study_id}\t{ex.args[0]}\n")
            # try:
            #     fetch_mw_analysis(
            #         study_id=study_id,
            #         output_folder_path=output_folder_path,
            #         suffix="mwtab2",
            #         force=force,
            #         username=username,
            #         password=password,
            #         mw_server_url=mw_server_url,
            #     )
            # except TypeError as ex:
            #     if len(ex.args) > 0:
            #         f.write(f"{study_id}\t{ex.args[0]}\n")
            try:
                fetch_mw_metabolites(
                    study_id=study_id,
                    output_folder_path=output_folder_path,
                    force=force,
                )
            except TypeError as ex:
                if len(ex.args) > 0:
                    f.write(f"{study_id}\t{ex.args[0]}\n")
            try:
                fetch_mw_study_files(
                    study_id=study_id,
                    output_folder_path=output_folder_path,
                    force=force,
                )
            except TypeError as ex:
                if len(ex.args) > 0:
                    f.write(f"{study_id}\t{ex.args[0]}\n")
            try:
                fetch_mw_study_summary(
                    study_id=study_id,
                    output_folder_path=output_folder_path,
                    force=force,
                    username=username,
                    password=password,
                    mw_server_url=mw_server_url,
                )
            except TypeError as ex:
                if len(ex.args) > 0:
                    f.write(f"{study_id}\t{ex.args[0]}\n")
            try:
                current_mhd_file = mhd_files_root_path / f"{study_id}.mhd.json"
                if input_success and current_mhd_file.exists():
                    output_file_path = mw_mhd_file_root_folder / f"{study_id}.mhd.json"
                    download_mhd_file(
                        study_id=study_id,
                        output_file_path=output_file_path,
                        force=force,
                    )
            except TypeError as ex:
                if len(ex.args) > 0:
                    f.write(f"{study_id}\t{ex.args[0]}\n")


def find_invalid_mhd_urls():
    configure_logging()
    studies = fetch_all_available_mw_studies()
    force = True
    mw_tab_input_root_folder = pathlib.Path(".outputs/mw_mhd_files")
    mw_tab_input_root_folder.mkdir(parents=True, exist_ok=True)
    with pathlib.Path("invalid_mhd_urls.tsv").open("w") as f:
        for idx, study_id in enumerate(studies):
            if idx % 10 == 0:
                f.flush()
            logger.info(study_id)
            output_file_path = mw_tab_input_root_folder / f"{study_id}.mhd.json"
            try:
                download_mhd_file(
                    study_id=study_id,
                    output_file_path=output_file_path,
                    force=force,
                )
            except TypeError as ex:
                if len(ex.args) > 0:
                    f.write(f"{study_id}\t{ex.args[0]}\n")


if __name__ == "__main__":
    find_invalid_urls()
