"""Image quality checks used before any model runs.

Thresholds come from the existing pipeline: Laplacian variance 100,
brightness 40–240, and a minimum size of 224 × 224.
"""

from __future__ import annotations

import cv2
import numpy as np

from utils.config import load_config


def quality_settings() -> dict:
    return load_config()["quality"]


def assess_bgr(image: np.ndarray, settings: dict | None = None) -> dict:
    settings = settings or quality_settings()
    if image is None or image.size == 0:
        return _invalid()

    height, width = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(np.mean(gray))

    issues: list[str] = []
    if blur_score < float(settings["blur_threshold"]):
        issues.append("blurry")
    if brightness < float(settings["brightness_min"]):
        issues.append("dark")
    elif brightness > float(settings["brightness_max"]):
        issues.append("bright")
    if width < int(settings["min_width"]) or height < int(settings["min_height"]):
        issues.append("low_resolution")

    return {
        "blur_score": round(blur_score, 2),
        "brightness": round(brightness, 2),
        "width": int(width),
        "height": int(height),
        "issues": issues,
        "primary_issue": issues[0] if issues else None,
        "allow_prediction": not issues,
        "quality": "Good" if not issues else "Poor",
    }


def assess_bytes(data: bytes, settings: dict | None = None) -> dict:
    array = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        return _invalid()
    return assess_bgr(image, settings)


def _invalid() -> dict:
    return {
        "blur_score": None,
        "brightness": None,
        "width": None,
        "height": None,
        "issues": ["invalid"],
        "primary_issue": "invalid",
        "allow_prediction": False,
        "quality": "Poor",
    }
