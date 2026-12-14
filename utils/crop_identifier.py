"""Separate five-class crop identifier. This is not the disease classifier."""

from __future__ import annotations

import torch


def predict_crop(model, tensor, class_names: list[str], threshold: float) -> dict:
    with torch.inference_mode():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
    index = int(torch.argmax(probabilities).item())
    confidence = float(probabilities[index].item())
    ranked = sorted(
        (
            {"label": class_names[i], "confidence": float(probabilities[i].item())}
            for i in range(len(class_names))
        ),
        key=lambda item: item["confidence"],
        reverse=True,
    )
    return {
        "index": index,
        "label": class_names[index],
        "confidence": confidence,
        "is_confident": confidence >= threshold,
        "threshold": threshold,
        "probabilities": ranked,
    }
