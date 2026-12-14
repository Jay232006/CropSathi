# CropSathi – AI-Based Crop Disease Detection

**An AI-powered crop health assistant designed to help farmers identify possible plant diseases using leaf images.**

<image-placeholder />

**Live Application:** https://cropsathi.streamlit.app/

---

## 1. Problem Statement

Crop diseases are a major challenge in agriculture. Early identification is important, but farmers may struggle to distinguish diseases because several infections produce similar symptoms.

Manual identification also depends on agricultural knowledge and access to experts.

Furthermore, AI models trained on controlled laboratory images may not perform equally well on real-world field photographs due to variations in lighting, backgrounds and image quality.

**CropSathi aims to make AI-assisted crop disease identification more accessible through a simple image-based application.**

## 2. What Is CropSathi?

CropSathi is a deep learning-based web application that analyzes crop leaf images and predicts possible diseases.

It focuses on five crops:

- Tomato
- Potato
- Corn
- Apple
- Grape

The disease classification model recognizes 15 disease categories and one Healthy category.

### Key features
- AI-based disease classification.
- Leaf versus non-leaf detection.
- Image quality assessment.
- Prediction confidence and uncertainty handling.
- Farmer-friendly interface.
- English, Hindi and Marathi language support as a project goal.

## 3. How It Works

```mermaid
flowchart TD
    A["Upload Leaf Image"] --> B["Image Quality Check"]
    B --> C["Leaf Detection"]
    C --> D["Crop Identification"]
    D --> E["Disease Classification"]
    E --> F["Prediction Validation"]
    F --> G["Display Result"]
```

1. **Upload:** Farmer uploads a crop leaf photograph.
2. **Quality Check:** Image suitability is assessed.
3. **Leaf Detection:** AI checks whether the image contains a leaf.
4. **Crop Identification:** Identifies the supported crop.
5. **Disease Classification:** Predicts a possible disease.
6. **Validation:** Handles uncertain predictions.
7. **Result:** Displays the prediction and relevant information.

*Crop identification and complete pipeline integration are separate development components and should only be described as operational after validation.*

## 4. Datasets Used

Three datasets were explored to improve image diversity.

| Dataset | Purpose |
|---|---|
| PlantVillage | Labeled crop disease images |
| PlantDoc | Images with natural backgrounds |
| PlantWild | Additional real-world image diversity |

### Dataset preparation

- PlantVillage: 20,264 images (16,211 training and 4,053 validation).
- PlantDoc: 1,394 mapped images, with 1,115 training and 279 validation images.
- PlantWild: 3,259 images retained after screening and review.

CLIP-based screening was used for image relevance assessment, not independent verification of disease labels.

## 5. Model Architecture

CropSathi uses lightweight MobileNetV3 Small models for image classification tasks.

### A. Disease Classification Model

| Parameter | Details |
|---|---|
| Architecture | MobileNetV3 Small |
| Framework | PyTorch |
| Input size | 224 × 224 |
| Output classes | 16 |
| Total parameters | 1,533,231 |
| Trainable parameters | 15,375 |

**Output:** 15 disease categories + Healthy.

The model was selected based on validation macro F1-score, with efficiency and CPU inference in mind.

### B. Leaf Detection Model

| Parameter | Details |
|---|---|
| Architecture | MobileNetV3 Small |
| Framework | PyTorch |
| Output classes | 2 |
| Class 0 | Non-leaf |
| Class 1 | Leaf |

This model verifies whether the uploaded image contains a leaf before disease analysis.

### C. Crop Identification

A separate five-class crop identification component is required for automatic identification of Tomato, Potato, Corn, Apple and Grape. It is not part of the existing 16-class disease classifier.

## 6. Model Training and Evaluation

Multiple training stages were conducted. Stage 9 was selected based on its highest validation macro F1-score.

### Training stage comparison

| Stage | Validation Accuracy | Macro F1 |
|---|---:|---:|
| Stage 9 | 60.22% | 58.22% |
| Stage 10 | 60.93% | 57.90% |
| Stage 11 | 59.14% | 57.45% |

### Final model evaluation

| Metric | Disease Model |
|---|---:|
| Validation Accuracy | 60.22% |
| Validation Macro F1 | 58.22% |
| Validation Weighted F1 | 61.25% |
| Test Accuracy | 48.85% |

### Leaf detection evaluation

| Metric | Result |
|---|---:|
| Validation Accuracy | ~99.72% |
| Real-world Test Accuracy | ~97.5% |

**Evaluation insight:** Leaf detection performs strongly on its recorded evaluation, while disease classification still requires improvement. These results should not be interpreted as guaranteed field accuracy.

## 7. Model Files

The trained models are stored as PyTorch checkpoint files.

| File | Purpose |
|---|---|
| `cropsathi_final_selected_model.pth` | Final disease classifier |
| `cropsathi_stage9_best.pth` | Stage 9 backup checkpoint |
| `cropsathi_leaf_model.pth` | Leaf detection model |

The final disease model and leaf detection model are intended for integration. The Stage 9 checkpoint is retained as a backup.

## 8. Technology Stack

| Technology | Usage |
|---|---|
| Python | Backend development |
| Streamlit | Web application |
| PyTorch | Deep learning |
| MobileNetV3 Small | Model architecture |
| OpenCV / Pillow | Image processing |
| NumPy | Numerical operations |
| Google Colab | Model training |
| Google Drive | Model storage |

## 9. Limitations and Future Scope

### Current limitations
- Disease classification test accuracy is 48.85%.
- Real-world field performance needs further validation.
- Similar disease symptoms can cause misclassification.
- The model supports only its defined disease categories.
- Confidence scores are not calibrated guarantees of correctness.

### Future improvements
- Improve disease classification performance.
- Develop and validate automatic crop identification.
- Expand real-world agricultural image datasets.
- Improve uncertainty handling.
- Strengthen multilingual support.
- Conduct field testing with actual farmer photographs.

## 10. Conclusion

CropSathi demonstrates the application of deep learning and computer vision to an important agricultural problem.

By combining leaf detection, disease classification and a farmer-friendly interface, the project aims to make crop health analysis more accessible.

The current disease classifier provides a foundation for further improvement, particularly in real-world accuracy and reliability.

**CropSathi – Smarter Crop Analysis for Better-Informed Farming.**

---

## References

- [PlantVillage Dataset](https://github.com/spMohanty/PlantVillage-Dataset)
- [PlantDoc Dataset](https://github.com/pratikkayal/PlantDoc-Dataset)
- [PlantWild Dataset](https://github.com/ainzunz/PlantWild)
- [MobileNetV3 Research Paper](https://arxiv.org/abs/1905.02244)
- [PyTorch](https://pytorch.org/)
- [Streamlit](https://streamlit.io/)