"""Leaf detector: index 0 is Non-leaf and index 1 is Leaf."""

from __future__ import annotations

import torch


def predict_leaf(model, tensor, class_names: list[str]) -> dict:
    with torch.inference_mode():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
    index = int(torch.argmax(probabilities).item())
    confidence = float(probabilities[index].item())
    return {
        "index": index,
        "label": class_names[index],
        "confidence": confidence,
        "is_leaf": index == 1,
        "probabilities": {
            class_names[i]: float(probabilities[i].item()) for i in range(len(class_names))
        },
    }
