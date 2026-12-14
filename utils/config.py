"""Single source for class order, thresholds, and preprocessing."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
MODEL_DIR = ROOT / "models"
MAPPING_PATH = DATA_DIR / "class_mapping.json"
CONFIG_PATH = MODEL_DIR / "cropsathi_config.json"
PIPELINE_CONFIG_PATH = MODEL_DIR / "cropsathi_pipeline_config.json"
DISEASE_INFO_PATH = DATA_DIR / "disease_information.json"
PERFORMANCE_PATH = DATA_DIR / "performance.json"
TRANSLATIONS_PATH = DATA_DIR / "translations.json"


@lru_cache(maxsize=1)
def load_mapping() -> dict:
    return json.loads(MAPPING_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_config() -> dict:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    pipeline = json.loads(PIPELINE_CONFIG_PATH.read_text(encoding="utf-8"))
    mapping = load_mapping()
    if config["class_names"] != mapping["disease_classes"]:
        raise RuntimeError(
            "Disease class order in cropsathi_config.json does not match data/class_mapping.json."
        )
    if pipeline["class_names"] != mapping["disease_classes"]:
        raise RuntimeError(
            "Disease class order in cropsathi_pipeline_config.json does not match data/class_mapping.json."
        )
    leaf_from_config = [config["leaf_detector_classes"][str(i)] for i in range(2)]
    if leaf_from_config != mapping["leaf_classes"]:
        raise RuntimeError("Leaf class order does not match data/class_mapping.json.")
    return config


def disease_classes() -> list[str]:
    return list(load_mapping()["disease_classes"])


def leaf_classes() -> list[str]:
    return list(load_mapping()["leaf_classes"])


def crop_classes() -> list[str]:
    return list(load_mapping()["crop_classes"])


def crop_disease_map() -> dict[str, list[str]]:
    return load_mapping()["crop_diseases"]


def healthy_class() -> str:
    return load_mapping()["healthy_class"]


def is_consistent(crop: str, disease: str) -> bool:
    """Healthy is allowed for every supported crop. Other diseases must belong to that crop."""
    if disease == healthy_class():
        return True
    return disease in crop_disease_map().get(crop, [])


@lru_cache(maxsize=1)
def _disease_crop_index() -> dict[str, str]:
    index: dict[str, str] = {}
    for crop, diseases in crop_disease_map().items():
        for disease in diseases:
            index.setdefault(disease, crop)
    return index


def crop_for_disease(disease: str) -> str | None:
    """The crop a disease class belongs to. Healthy is valid for every crop."""
    if disease == healthy_class():
        return None
    return _disease_crop_index().get(disease)


def model_path(file_name: str) -> Path:
    return MODEL_DIR / file_name


def disease_model_path() -> Path:
    return model_path(load_config()["disease_model_file"])


def leaf_model_path() -> Path:
    return model_path(load_config()["leaf_model_file"])


def crop_model_path() -> Path:
    return model_path(load_config()["crop_model_file"])


@lru_cache(maxsize=1)
def disease_information() -> dict:
    return json.loads(DISEASE_INFO_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def performance_report() -> dict:
    return json.loads(PERFORMANCE_PATH.read_text(encoding="utf-8"))


def disease_summary(name: str, lang: str) -> str:
    entry = disease_information().get(name)
    if not entry:
        return ""
    summaries = entry["summary"]
    return summaries.get(lang) or summaries["en"]
