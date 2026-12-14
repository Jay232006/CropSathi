"""16-class disease classifier. Class index order is fixed by class_mapping.json."""

from __future__ import annotations

import torch


def predict_disease(model, tensor, class_names: list[str]) -> dict:
    if len(class_names) != 16:
        raise RuntimeError("The disease classifier must use exactly 16 classes.")
    with torch.inference_mode():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
    index = int(torch.argmax(probabilities).item())
    confidence = float(probabilities[index].item())
    top_values, top_indices = torch.topk(probabilities, k=3)
    top3 = [
        {
            "label": class_names[int(class_index)],
            "confidence": float(score),
        }
        for score, class_index in zip(top_values.tolist(), top_indices.tolist())
    ]
    return {
        "index": index,
        "label": class_names[index],
        "confidence": confidence,
        "top3": top3,
    }
