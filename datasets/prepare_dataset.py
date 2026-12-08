"""Dataset preparation and train/validation/test splitting script.

Reads raw labeled class folders from ``datasets/raw``, normalizes folder names
to canonical class names used in ``advisory_data/diseases.json``, verifies image
readability, and splits them into ``train``, ``val``, and ``test`` folders.
"""

from __future__ import annotations

import argparse
import random
import shutil
from pathlib import Path
from typing import Dict, List

from PIL import Image, UnidentifiedImageError

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

# Maps common dataset folder variants (e.g., PlantVillage / Rice datasets)
# to the canonical keys in advisory_data/diseases.json.
CLASS_NAME_ALIASES: Dict[str, str] = {
    "tomato___early_blight": "Tomato___Early_blight",
    "tomato___late_blight": "Tomato___Late_blight",
    "tomato___bacterial_spot": "Tomato___Bacterial_spot",
    "tomato___leaf_mold": "Tomato___Leaf_Mold",
    "tomato___septoria_leaf_spot": "Tomato___Septoria_leaf_spot",
    "tomato___tomato_yellow_leaf_curl_virus": "Tomato___Yellow_Leaf_Curl_Virus",
    "tomato___yellow_leaf_curl_virus": "Tomato___Yellow_Leaf_Curl_Virus",
    "tomato___healthy": "Tomato___healthy",
    "potato___early_blight": "Potato___Early_blight",
    "potato___late_blight": "Potato___Late_blight",
    "potato___healthy": "Potato___healthy",
    "corn_(maize)___common_rust_": "Corn___Common_rust",
    "corn___common_rust": "Corn___Common_rust",
    "corn_(maize)___northern_leaf_blight": "Corn___Northern_Leaf_Blight",
    "corn___northern_leaf_blight": "Corn___Northern_Leaf_Blight",
    "corn_(maize)___cercospora_leaf_spot gray_leaf_spot": "Corn___Cercospora_leaf_spot_Gray_leaf_spot",
    "corn___cercospora_leaf_spot_gray_leaf_spot": "Corn___Cercospora_leaf_spot_Gray_leaf_spot",
    "corn_(maize)___healthy": "Corn___healthy",
    "corn___healthy": "Corn___healthy",
    "rice___bacterial_leaf_blight": "Rice___Bacterial_leaf_blight",
    "bacterial_leaf_blight": "Rice___Bacterial_leaf_blight",
    "rice___brown_spot": "Rice___Brown_spot",
    "brown_spot": "Rice___Brown_spot",
    "rice___leaf_smut": "Rice___Leaf_smut",
    "leaf_smut": "Rice___Leaf_smut",
    "rice___leaf_blast": "Rice___Leaf_blast",
    "leaf_blast": "Rice___Leaf_blast",
    "rice___healthy": "Rice___healthy",
    "apple___apple_scab": "Apple___Apple_scab",
    "apple___black_rot": "Apple___Black_rot",
    "apple___cedar_apple_rust": "Apple___Cedar_apple_rust",
    "apple___healthy": "Apple___healthy",
    "grape___black_rot": "Grape___Black_rot",
    "grape___esca_(black_measles)": "Grape___Esca_(Black_Measles)",
    "grape___leaf_blight_(isariopsis_leaf_spot)": "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "grape___healthy": "Grape___healthy",
}


def resolve_canonical_class(folder_name: str) -> str | None:
    """Resolve raw folder name into canonical disease class name if supported."""
    normalized = folder_name.strip().lower().replace(" ", "_")
    if normalized in CLASS_NAME_ALIASES:
        return CLASS_NAME_ALIASES[normalized]
    # Also check lowercase raw without space->underscore replacement
    raw_lower = folder_name.strip().lower()
    return CLASS_NAME_ALIASES.get(raw_lower)


def is_valid_image(path: Path) -> bool:
    """Verify file extension and confirm Pillow can decode the image."""
    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        return False
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except (UnidentifiedImageError, OSError):
        return False


def prepare_dataset(
    raw_dir: Path,
    output_dir: Path,
    train_ratio: float = 0.70,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> None:
    """Validate, map, and split images into train/val/test directories."""
    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw dataset directory does not exist: {raw_dir}")
    if train_ratio + val_ratio >= 1.0:
        raise ValueError("train_ratio + val_ratio must be less than 1.0 to leave samples for test.")

    rng = random.Random(seed)
    splits = ("train", "val", "test")
    for split in splits:
        (output_dir / split).mkdir(parents=True, exist_ok=True)

    total_copied = 0
    skipped_folders: List[str] = []

    for class_folder in sorted(p for p in raw_dir.iterdir() if p.is_dir()):
        canonical = resolve_canonical_class(class_folder.name)
        if canonical is None:
            skipped_folders.append(class_folder.name)
            continue

        valid_images = [p for p in class_folder.iterdir() if p.is_file() and is_valid_image(p)]
        if not valid_images:
            print(f"[WARN] No valid images found in {class_folder}")
            continue

        rng.shuffle(valid_images)
        n = len(valid_images)
        n_train = max(1, int(n * train_ratio))
        n_val = max(1, int(n * val_ratio)) if n >= 3 else 0

        split_map = {
            "train": valid_images[:n_train],
            "val": valid_images[n_train : n_train + n_val],
            "test": valid_images[n_train + n_val :],
        }

        for split_name, files in split_map.items():
            dest_dir = output_dir / split_name / canonical
            dest_dir.mkdir(parents=True, exist_ok=True)
            for src_file in files:
                shutil.copy2(src_file, dest_dir / src_file.name)
                total_copied += 1

        print(
            f"[OK] {canonical}: total={n}, "
            f"train={len(split_map['train'])}, "
            f"val={len(split_map['val'])}, "
            f"test={len(split_map['test'])}"
        )

    if skipped_folders:
        print(f"[INFO] Skipped unsupported folders: {', '.join(skipped_folders)}")
    print(f"Dataset preparation complete. Copied {total_copied} images to {output_dir}.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare and split crop disease dataset.")
    parser.add_argument("--raw-dir", type=Path, default=Path("datasets/raw"))
    parser.add_argument("--output-dir", type=Path, default=Path("datasets/processed"))
    parser.add_argument("--train-ratio", type=float, default=0.70)
    parser.add_argument("--val-ratio", type=float, default=0.15)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    prepare_dataset(
        raw_dir=args.raw_dir,
        output_dir=args.output_dir,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
