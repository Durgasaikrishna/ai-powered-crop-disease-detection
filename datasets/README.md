# Crop Leaf Datasets Guide

This folder stores dataset preparation scripts and instructions. Raw image files are excluded from Git via `.gitignore` so the repository stays lightweight.

## Supported Crops (Initial Set)

1. **Tomato** (`Tomato___Early_blight`, `Tomato___Late_blight`, `Tomato___Bacterial_spot`, `Tomato___Leaf_Mold`, `Tomato___Septoria_leaf_spot`, `Tomato___Yellow_Leaf_Curl_Virus`, `Tomato___healthy`)
2. **Potato** (`Potato___Early_blight`, `Potato___Late_blight`, `Potato___healthy`)
3. **Corn (Maize)** (`Corn___Common_rust`, `Corn___Northern_Leaf_Blight`, `Corn___Cercospora_leaf_spot_Gray_leaf_spot`, `Corn___healthy`)
4. **Rice (Paddy)** (`Rice___Bacterial_leaf_blight`, `Rice___Brown_spot`, `Rice___Leaf_smut`, `Rice___Leaf_blast`, `Rice___healthy`)
5. **Apple** (`Apple___Apple_scab`, `Apple___Black_rot`, `Apple___Cedar_apple_rust`, `Apple___healthy`)
6. **Grape** (`Grape___Black_rot`, `Grape___Esca_(Black_Measles)`, `Grape___Leaf_blight_(Isariopsis_Leaf_Spot)`, `Grape___healthy`)

## Recommended Public Datasets (Check License / Terms Before Use)

- **PlantVillage Dataset**: Covers Tomato, Potato, Corn, Apple, and Grape leaf classes.
- **Rice Leaf Disease Dataset** (e.g., Mendeley / Kaggle Rice Leaf Diseases & Rice Disease Image Dataset): Covers Bacterial Leaf Blight, Brown Spot, Leaf Smut, Leaf Blast, and Healthy rice leaves.

## Folder Layout Before Running `prepare_dataset.py`

Place downloaded class folders inside `datasets/raw/`, for example:

```text
datasets/
  raw/
    Tomato___Early_blight/
    Tomato___healthy/
    Potato___Late_blight/
    Rice___Brown_spot/
    ...
```

## Prepare and Split Dataset (Train / Validation / Test)

Run from the project root:

```bash
python datasets/prepare_dataset.py --raw-dir datasets/raw --output-dir datasets/processed
```

This script:
- Maps common PlantVillage / Rice folder names into canonical class names matching `advisory_data/diseases.json`.
- Verifies that every image file can be opened cleanly with Pillow.
- Splits images cleanly into `datasets/processed/train` (70%), `datasets/processed/val` (15%), and `datasets/processed/test` (15%).
