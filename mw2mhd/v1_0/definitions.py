import logging

from mhd_model.cv_mapping.cv_term_suggestion import (
    get_cv_terms_mapping,
)
from mhd_model.domain_utils import get_urn as default_get_urn
from mhd_model.model.v1_0.rules.managed_cv_terms import (
    COMMON_ASSAY_TYPES,
    COMMON_CHARACTERISTIC_DEFINITIONS,
    COMMON_MEASUREMENT_TYPES,
    COMMON_MOLECULAR_ENTITY_IDENTIFIERS,
    COMMON_OMICS_TYPES,
    COMMON_PARAMETER_DEFINITIONS,
    COMMON_PROTOCOLS,
    COMMON_STUDY_FACTOR_DEFINITIONS,
)
from mhd_model.shared.base import CvTerm
from mhd_model.shared.dataset_builder import MhDatasetBuilder
from mhd_model.shared.model import IdentifiableMhdModel
from pydantic import BaseModel, ConfigDict, field_validator

logger = logging.getLogger(__name__)


def get_urn(
    dataset_id: str,
    node_class: type[IdentifiableMhdModel],
    identifier: None | str,
    urn_namespace: str = "mhd",
    repository_short_name: None | str = "mw",
) -> str:
    return default_get_urn(
        urn_namespace=urn_namespace,
        dataset_id=dataset_id,
        repository_short_name=repository_short_name,
        node_class=node_class,
        identifier=identifier,
    )


class DatasetBuildContext(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    study_id: str
    mw_data: None | dict = None
    first_analysis: None | dict = None
    mhd_builder: None | MhDatasetBuilder = None


class MwDataResponse(BaseModel): ...


class MetaboliteIdentification(BaseModel):
    study_id: str = ""
    analysis_id: str = ""
    analysis_summary: str = ""
    metabolite_name: str = ""
    refmet_name: str = ""
    refmet_id: str = ""


class StudySummary(BaseModel):
    study_id: str = ""
    submission_date: str = ""
    release_date: str = ""
    version: str = ""
    revision_no: str = ""
    revision_datetime: str = ""
    revision_comment: str = ""
    license: str = ""
    license_url: str = ""
    study_url: str = ""

    @field_validator(
        "revision_comment",
        "revision_datetime",
        "revision_no",
        "version",
        "submission_date",
        "release_date",
        "license",
        "study_url",
    )
    @classmethod
    def field_validator_empty_string(cls, value):
        if value is None or value == "-":
            return ""
        return value

    @field_validator("license_url")
    @classmethod
    def license_url_validator(cls, value):
        if value is None or value == "-":
            return ""
        return value.rstrip("/") + "/"


class CompressedFileItem(BaseModel):
    name: str = ""
    size: int = 0


class StudyFiles(BaseModel):
    study_id: str = ""
    files: list[str] = []
    compressed_file_content: dict[str, list[CompressedFileItem]] = {}


class CompressedFileItem(BaseModel):
    name: str = ""
    size: int = 0


class UnsupportedDataset(Exception): ...


class InvalidDatasetInput(Exception): ...


RAW_DATA_FILE_EXTENSIONS = {
    ".mzml",
    ".wiff",
    ".scan",
    ".wiff2",
    ".d",
    ".raw",
    ".cdf",
    ".mzxml",
    ".imzml",
    ".m",
    ".peg.bz2",
    ".peg",
}

SUPPLEMENTARY_FILE_EXTENSIONS = {
    ".txt",
    ".xlsm",
    ".xlsx",
    ".xlsb",
    ".xls",
    ".pdf",
    ".zip",
    ".7z",
    ".xml",
    ".tsv",
    ".tiff",
    ".tar",
    ".sql",
    ".rar",
    ".wmf",
}

IGNORE_EXTENSIONS = {".temp", ".tmp", ".~idx2", ".~idx"}


REPOSITORY_NAME = "Metabolomics Workbench"

LICENSE_MAP: dict[str, str] = {
    "CC BY 4.0": "https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en/",
    "CC BY-NC-ND 4.0": "https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en/",
    "CC BY-NC-ND": "https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en/",
    "": "https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en/",
}
## METABOLOMICS WORKBENCH RELATED CONFIGURATION ###
##############################################################################################################
MW_ASSAY_TYPES = {
    "LC-MS": COMMON_ASSAY_TYPES["lc-ms"],
    "GC-MS": COMMON_ASSAY_TYPES["gc-ms"],
    # TODO: Add more assay types if needed
}
MW_MEASUREMENT_TYPES = {
    "targeted": COMMON_MEASUREMENT_TYPES["targeted"],
    "untargeted": COMMON_MEASUREMENT_TYPES["untargeted"],
}

DEFAULT_OMICS_TYPE = COMMON_OMICS_TYPES["metabolomics"]

COMMON_PROTOCOLS_MAP = {
    "sample collection": COMMON_PROTOCOLS["sample collection"],
    "sample preparation": COMMON_PROTOCOLS["sample preparation"],
    "mass spectrometry": COMMON_PROTOCOLS["mass spectrometry"],
    "chromatography": COMMON_PROTOCOLS["chromatography"],
    "treatment": COMMON_PROTOCOLS["treatment"],
    # TODO: Update after adding to managed CV terms
}

MW_PROTOCOLS_MAP = COMMON_PROTOCOLS_MAP.copy()

# Maps each field in a protocol to a CV term (if it is possible)
# TODO: Need to be reviewed and updated
# TODO: If there is any CV term update in MetabolomicsHub model
# This map will be also updated.
COMMON_PROTOCOL_PARAMETER_DEFINITIONS_MAP = {
    "sample collection": {},
    "sample preparation": {},
    "treatment": {},
    "mass spectrometry": {
        "instrument name": COMMON_PARAMETER_DEFINITIONS["mass spectrometry instrument"],
        "instrument type": COMMON_PARAMETER_DEFINITIONS["instrument class"],
        "ms type": COMMON_PARAMETER_DEFINITIONS["ionization type"],
        "ion mode": COMMON_PARAMETER_DEFINITIONS["acquisition polarity"],
    },
    "chromatography": {
        "instrument name": COMMON_PARAMETER_DEFINITIONS["chromatography instrument"],
        "column name": COMMON_PARAMETER_DEFINITIONS["chromatography column"],
        "chromatography type": COMMON_PARAMETER_DEFINITIONS[
            "chromatography separation"
        ],
    },
}
MW_PROTOCOL_PARAMETER_DEFINITIONS_MAP = COMMON_PROTOCOL_PARAMETER_DEFINITIONS_MAP.copy()

MW_PROTOCOL_PARAMETER_DEFINITIONS_MAP.update(
    {
        "sample collection": {
            "storage conditions": CvTerm(
                source="NCIT",
                accession="NCIT:C96145",
                name="Storage Condition",
            ),
        },
        "sample preparation": {},
        "treatment": {},
        "mass spectrometry": {
            "instrument name": COMMON_PARAMETER_DEFINITIONS[
                "mass spectrometry instrument"
            ],
            "instrument type": COMMON_PARAMETER_DEFINITIONS["instrument class"],
            "ms type": COMMON_PARAMETER_DEFINITIONS["ionization type"],
            "ion mode": COMMON_PARAMETER_DEFINITIONS["acquisition polarity"],
        },
        "chromatography": {
            "instrument name": COMMON_PARAMETER_DEFINITIONS[
                "chromatography instrument"
            ],
            "chromatography type": COMMON_PARAMETER_DEFINITIONS[
                "chromatography separation"
            ],
            "column name": COMMON_PARAMETER_DEFINITIONS["chromatography column"],
        },
    }
)
MANAGED_CHARACTERISTICS_MAP = {
    "organism": COMMON_CHARACTERISTIC_DEFINITIONS["organism"],
    "organism part": COMMON_CHARACTERISTIC_DEFINITIONS["organism part"],
    "disease": COMMON_CHARACTERISTIC_DEFINITIONS["disease"],
    "cell type": COMMON_CHARACTERISTIC_DEFINITIONS["cell type"],
}
COMON_STUDY_FACTOR_MAP = {
    "disease": COMMON_STUDY_FACTOR_DEFINITIONS["disease"],
}
MANAGED_STUDY_FACTOR_MAP = COMON_STUDY_FACTOR_MAP.copy()
MANAGED_STUDY_FACTOR_MAP.update(
    {
        "treatment": CvTerm(source="EFO", accession="EFO:0000727", name="treatment"),
    }
)


PUBLIC_MW_STUDY_URL_PREFIX = (
    "https://www.metabolomicsworkbench.org/data/DRCCMetadata.php?Mode=Study&StudyID="
)
PUBLIC_MW_FTP_BASE_URL = "ftp://www.metabolomicsworkbench.org/Studies"

# TODO: Add REFMET to EDAM ontology
COMMON_COMPOUND_IDENTIFIERS_MAP: dict[str, CvTerm] = {
    "chebi": COMMON_MOLECULAR_ENTITY_IDENTIFIERS.get("chebi"),
    "pubchem cid": CvTerm(
        source="EDAM", accession="EDAM:data_1172", name="PubChem CID"
    ),
    "hmdb": CvTerm(
        source="EDAM", accession="EDAM:data_2622", name="Compound ID (HMDB)"
    ),
    "kegg": CvTerm(
        source="EDAM", accession="EDAM:data_2605", name="Compound ID (KEGG)"
    ),
    "refmet": COMMON_MOLECULAR_ENTITY_IDENTIFIERS.get("refmet"),
}


def convert_to_cv_term(val: str | dict) -> CvTerm:
    if not val:
        return CvTerm()
    if isinstance(val, str):
        return CvTerm(name=val)
    return CvTerm(
        name=val.get("term") or "",
        source=val.get("termSource") or "",
        accession=val.get("termAccession") or "",
    )


(mappings, _, _) = get_cv_terms_mapping()


def convert_to_cv_term_with_mapping(group: str, val: str | dict) -> CvTerm:
    if not val:
        return CvTerm()
    mapping = mappings.get(group) or {}
    if isinstance(val, str):
        term = mapping.get(val.lower())
        return term[0] if term else CvTerm(name=val)
    term = mapping.get(val.get("term", "").lower())
    return (
        term[0]
        if term
        else CvTerm(
            name=val.get("term") or "",
            source=val.get("termSource") or "",
            accession=val.get("termAccession") or "",
        )
    )
