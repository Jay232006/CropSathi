"""Full CropSathi inference pipeline.

Quality check, leaf detection, crop identification, disease classification,
crop-disease consistency, then the confidence gate. A later stage does not
run when an earlier stage says the image should stop.
"""

from __future__ import annotations

import io

from PIL import Image

from utils.config import crop_for_disease, is_consistent
from utils.crop_identifier import predict_crop
from utils.disease_predictor import predict_disease
from utils.image_quality import assess_bytes
from utils.leaf_detector import predict_leaf
from utils.model_loader import get_bundle

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def extension_allowed(filename: str) -> bool:
    dot = filename.rfind(".")
    if dot < 0:
        return False
    return filename[dot:].lower() in ALLOWED_EXTENSIONS


def _prepare(bundle, image: Image.Image, transform):
    tensor = transform(image.convert("RGB")).unsqueeze(0)
    return tensor.to(bundle.device)


def run_pipeline(data: bytes, filename: str = "upload.jpg") -> dict:
    if not extension_allowed(filename):
        return {
            "status": "invalid_format",
            "quality": None,
            "leaf": None,
            "crop": None,
            "disease": None,
            "consistent": None,
            "crop_source": None,
            "missing_files": [],
            "error": None,
        }

    quality = assess_bytes(data)
    result = {
        "status": None,
        "quality": quality,
        "leaf": None,
        "crop": None,
        "disease": None,
        "consistent": None,
        "crop_source": None,
        "missing_files": [],
        "error": None,
    }
    if not quality["allow_prediction"]:
        result["status"] = "unsuitable_image"
        return result

    try:
        bundle = get_bundle()
    except Exception as exc:
        result["status"] = "model_error"
        result["error"] = str(exc)
        return result

    core_missing = [
        name
        for name in bundle.missing
        if name in {"cropsathi_final_selected_model.pth", "cropsathi_leaf_model.pth"}
    ]
    if core_missing:
        result["status"] = "models_missing"
        result["missing_files"] = bundle.missing
        return result

    try:
        image = Image.open(io.BytesIO(data)).convert("RGB")
        leaf_tensor = _prepare(bundle, image, bundle.leaf_transform)
        result["leaf"] = predict_leaf(bundle.leaf, leaf_tensor, bundle.leaf_classes)
    except Exception as exc:
        result["status"] = "model_error"
        result["error"] = str(exc)
        return result

    if not result["leaf"]["is_leaf"]:
        result["status"] = "non_leaf"
        return result

    # Without a crop checkpoint the disease model still runs and the crop is
    # read back from the predicted disease class, so nothing is guessed.
    crop_from_disease = bundle.crop is None
    if crop_from_disease:
        result["missing_files"] = [
            name for name in bundle.missing if name == "crop_classifier.pth"
        ]
    else:
        try:
            crop_tensor = _prepare(bundle, image, bundle.crop_transform)
            result["crop"] = predict_crop(
                bundle.crop,
                crop_tensor,
                bundle.crop_classes,
                bundle.crop_threshold,
            )
        except Exception as exc:
            result["status"] = "model_error"
            result["error"] = str(exc)
            return result

        if not result["crop"]["is_confident"]:
            result["status"] = "unidentified_crop"
            return result

    try:
        disease_tensor = _prepare(bundle, image, bundle.disease_transform)
        result["disease"] = predict_disease(
            bundle.disease,
            disease_tensor,
            bundle.disease_classes,
        )
    except Exception as exc:
        result["status"] = "model_error"
        result["error"] = str(exc)
        return result

    disease_name = result["disease"]["label"]
    result["crop_source"] = "derived" if crop_from_disease else "model"
    if crop_from_disease:
        derived = crop_for_disease(disease_name)
        result["crop"] = (
            {"label": derived, "confidence": None, "is_confident": True, "derived": True}
            if derived
            else None
        )
        result["consistent"] = derived is None or is_consistent(derived, disease_name)
    else:
        result["consistent"] = is_consistent(result["crop"]["label"], disease_name)

    if not result["consistent"]:
        result["status"] = "mismatch"
        return result

    if result["disease"]["confidence"] < bundle.disease_threshold:
        result["status"] = "not_sure"
        return result

    if disease_name == "Healthy":
        result["status"] = "healthy"
    else:
        result["status"] = "disease_detected"
    return result
