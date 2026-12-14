"""Load the existing CropSathi checkpoints once and reuse them."""

from __future__ import annotations

from dataclasses import dataclass

import torch
import timm
from torchvision import transforms

from utils.config import (
    crop_classes,
    crop_model_path,
    disease_classes,
    disease_model_path,
    leaf_classes,
    leaf_model_path,
    load_config,
)


@dataclass
class ModelBundle:
    device: torch.device
    disease: torch.nn.Module | None
    leaf: torch.nn.Module | None
    crop: torch.nn.Module | None
    disease_transform: transforms.Compose
    leaf_transform: transforms.Compose
    crop_transform: transforms.Compose
    missing: list[str]
    crop_metadata: dict | None
    disease_classes: list[str]
    leaf_classes: list[str]
    crop_classes: list[str]
    disease_threshold: float
    crop_threshold: float


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def build_transform(block: dict) -> transforms.Compose:
    height, width = block["resize"]
    return transforms.Compose(
        [
            transforms.Resize((int(height), int(width))),
            transforms.ToTensor(),
            transforms.Normalize(mean=block["mean"], std=block["std"]),
        ]
    )


def _read_checkpoint(path):
    try:
        return torch.load(path, map_location="cpu", weights_only=False)
    except TypeError:
        return torch.load(path, map_location="cpu")


def state_dict_from_checkpoint(checkpoint):
    """Support a raw state dictionary and the wrapped checkpoints saved in the notebooks."""
    if isinstance(checkpoint, dict) and "model_state_dict" in checkpoint:
        return checkpoint["model_state_dict"], checkpoint
    if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
        return checkpoint["state_dict"], checkpoint
    if isinstance(checkpoint, dict):
        return checkpoint, {}
    raise ValueError("Checkpoint format is not a PyTorch state dictionary.")


def _create_model(num_classes: int) -> torch.nn.Module:
    model = timm.create_model(
        "mobilenetv3_small_100",
        pretrained=False,
        num_classes=num_classes,
    )
    model.eval()
    for parameter in model.parameters():
        parameter.requires_grad = False
    return model


def _load_classifier(path, num_classes: int, device: torch.device):
    checkpoint = _read_checkpoint(path)
    state, metadata = state_dict_from_checkpoint(checkpoint)
    model = _create_model(num_classes)
    model.load_state_dict(state)
    model.to(device)
    model.eval()
    return model, metadata if isinstance(metadata, dict) else {}


def _file_signature() -> tuple:
    paths = [disease_model_path(), leaf_model_path(), crop_model_path()]
    signature = []
    for path in paths:
        if path.exists():
            stat = path.stat()
            signature.append((path.name, stat.st_size, stat.st_mtime_ns))
        else:
            signature.append((path.name, None, None))
    return tuple(signature)


def load_bundle() -> ModelBundle:
    config = load_config()
    device = get_device()
    disease_transform = build_transform(config["preprocessing"])
    leaf_transform = build_transform(config["leaf_preprocessing"])
    crop_transform = build_transform(config["preprocessing"])
    missing = []
    disease_model = None
    leaf_model = None
    crop_model = None
    crop_metadata = None

    if disease_model_path().is_file():
        disease_model, _ = _load_classifier(disease_model_path(), 16, device)
    else:
        missing.append(disease_model_path().name)

    if leaf_model_path().is_file():
        leaf_model, _ = _load_classifier(leaf_model_path(), 2, device)
    else:
        missing.append(leaf_model_path().name)

    if crop_model_path().is_file():
        crop_model, crop_metadata = _load_classifier(crop_model_path(), 5, device)
        saved_classes = crop_metadata.get("class_names")
        if saved_classes is not None and list(saved_classes) != crop_classes():
            raise RuntimeError(
                "crop_classifier.pth class order does not match data/class_mapping.json."
            )
    else:
        missing.append(crop_model_path().name)

    return ModelBundle(
        device=device,
        disease=disease_model,
        leaf=leaf_model,
        crop=crop_model,
        disease_transform=disease_transform,
        leaf_transform=leaf_transform,
        crop_transform=crop_transform,
        missing=missing,
        crop_metadata=crop_metadata,
        disease_classes=disease_classes(),
        leaf_classes=leaf_classes(),
        crop_classes=crop_classes(),
        disease_threshold=float(config["confidence_threshold"]),
        crop_threshold=float(config["crop_confidence_threshold"]),
    )


def get_bundle() -> ModelBundle:
    """Reload only when a checkpoint file is added, removed, or replaced."""
    signature = _file_signature()
    cached = getattr(get_bundle, "_signature", None)
    if cached != signature or not hasattr(get_bundle, "_bundle"):
        get_bundle._bundle = load_bundle()
        get_bundle._signature = signature
    return get_bundle._bundle
