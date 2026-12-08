# KisanLeaf AI — Products & Photos Folder

This folder holds the structured verified agricultural product catalogue reference and product packaging visuals used by **KisanLeaf AI**.

## Contents

- `catalogue.json` — Verified Indian agricultural product metadata (INR `₹` prices, pack sizes, active ingredients, supported crops, target diseases, safety information, and verified seller URLs).
- `photos/` — Product packaging visuals (also mirrored in `frontend/public/images/products/` and served via `/images/products/`).
- Live runtime product additions/edits/uploads made through the Admin UI are stored in SQLite (`backend/data/crop_disease.db`) and `backend/uploads/products/`.
