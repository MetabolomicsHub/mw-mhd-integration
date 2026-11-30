"""Print unique file extensions found in compressed file manifests."""

import json
import logging
import re
from pathlib import Path
from typing import Any

RAW_DIRECTORY_RE = re.compile(r"(?i)(\.(raw|d|m))/.*$")
logger = logging.getLogger(__name__)


def _compressed_file_entries(value: Any):
    """Yield entries from every compressed_file_content object in a JSON value."""
    if isinstance(value, dict):
        content = value.get("compressed_file_content")
        if isinstance(content, dict):
            for entries in content.values():
                if isinstance(entries, list):
                    yield from entries
        for nested in value.values():
            yield from _compressed_file_entries(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _compressed_file_entries(nested)


def find_file_extensions(
    inputs_dir: Path = Path(".inputs"), examples_per_extension: int = 5
) -> dict[str, dict[str, Any]]:
    """Map each suffix to example filenames, study IDs, and total file count."""
    extensions: dict[str, dict[str, Any]] = {}
    for manifest_path in inputs_dir.rglob("*_files.json"):
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            logger.info("Skipping %s %s", manifest_path, error)
            continue

        files_section = manifest.get("files", {}) if isinstance(manifest, dict) else {}
        study_id = (
            files_section.get("study_id") if isinstance(files_section, dict) else None
        )
        for entry in _compressed_file_entries(manifest):
            if not isinstance(entry, dict):
                continue
            raw_file = entry.get("name")
            if not isinstance(raw_file, str) or not raw_file:
                continue
            raw_data_name = RAW_DIRECTORY_RE.sub(r"\1", raw_file)
            extension = Path(raw_data_name).suffix
            if extension:
                result = extensions.setdefault(
                    extension,
                    {"example_files": [], "example_study_ids": [], "total_files": 0},
                )
                result["total_files"] += 1
                filenames = result["example_files"]
                if len(filenames) < examples_per_extension:
                    filenames.append(raw_file)
                study_ids = result["example_study_ids"]
                if (
                    isinstance(study_id, str)
                    and study_id
                    and study_id not in study_ids
                    and len(study_ids) < examples_per_extension
                ):
                    study_ids.append(study_id)
    return extensions


if __name__ == "__main__":
    extensions = find_file_extensions()
    ordered_extensions = dict(
        sorted(
            extensions.items(),
            key=lambda item: (item[1]["total_files"], item[0]),
        )
    )
    logger.info(json.dumps(ordered_extensions, indent=2))
