"""Localized interface strings. Disease names stay in English."""

from __future__ import annotations

import json

from utils.config import TRANSLATIONS_PATH, crop_classes

_CACHE: dict | None = None


def catalog() -> dict:
    global _CACHE
    if _CACHE is None:
        _CACHE = json.loads(TRANSLATIONS_PATH.read_text(encoding="utf-8"))
    return _CACHE


def translate(key: str, lang: str = "en", **kwargs) -> str:
    languages = catalog()
    text = languages.get(lang, {}).get(key)
    if text is None:
        text = languages.get("en", {}).get(key, key)
    if kwargs:
        return text.format(**kwargs)
    return text


def crop_name(name: str, lang: str) -> str:
    if name in crop_classes():
        return translate(f"crop.{name}", lang)
    return name
