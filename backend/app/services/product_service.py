"""Verified Indian agricultural product catalogue & disease-compatible recommendation service."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..database import get_connection, init_db

PRODUCT_CATEGORIES = (
    "Organic Fertilizers",
    "Chemical Fertilizers",
    "Bio-Fertilizers",
    "Bio-Pesticides",
    "Fungicides",
    "Insecticides",
    "Plant Growth Promoters",
    "Soil Health Products",
    "Crop Protection Products",
)

RECOMMENDATION_DISCLAIMER = (
    "Product recommendations are informational and based on verified label compatibility. "
    "No product is guaranteed to cure a plant disease. Always follow Indian agricultural "
    "regulations, read pesticide safety warnings on the pack label, never apply unverified "
    "dosages, and consult a local agricultural officer or KVK before spraying."
)

# Verified Indian agricultural products sourced from BigHaat, IFFCO Bazar, and IFFCO Urban Gardens (2026-12-07).
# Direct product packaging image URLs are left blank until verified/uploaded locally so no fake images are shown.
VERIFIED_INDIAN_CATALOGUE: List[Dict[str, Any]] = [
    {
        "product_name": "Bayer Nativo Fungicide",
        "brand": "Bayer",
        "category": "Fungicides",
        "image_url": "/images/products/bayer-nativo.svg",
        "price": 812.0,
        "original_price": 1200.0,
        "currency": "INR",
        "pack_size": "100 g",
        "description": "Dual-action systemic and broad-spectrum fungicide combining protective and curative action for fungal leaf spots, blights, and rice blast.",
        "supported_crops": ["Tomato", "Rice"],
        "target_diseases": [
            "Tomato___Early_blight",
            "Rice___Leaf_blast",
            "Rice___Brown_spot",
        ],
        "ingredients": "Tebuconazole 50% + Trifloxystrobin 25% WG",
        "application_instructions": "Refer to the official Bayer label on the pack and consult your local agricultural officer for exact crop-stage dosage.",
        "safety_information": "Wear protective mask, gloves, and full clothing during mixing/spraying. Keep away from water bodies and food.",
        "manufacturer": "Bayer CropScience Limited (India)",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat / Bayer CropScience India",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "conventional",
        "severity_levels": ["moderate", "severe"],
        "regions": ["All India"],
        "is_featured": True,
        "is_popular": True,
    },
    {
        "product_name": "UPL Saaf Fungicide",
        "brand": "UPL",
        "category": "Fungicides",
        "image_url": "/images/products/upl-saaf.svg",
        "price": 814.0,
        "original_price": 920.0,
        "currency": "INR",
        "pack_size": "1 kg",
        "description": "Systemic and contact wettable-powder fungicide widely used in India for blight, leaf spot, blast, and mildew management.",
        "supported_crops": ["Potato", "Rice", "Corn", "Grape"],
        "target_diseases": [
            "Potato___Early_blight",
            "Potato___Late_blight",
            "Rice___Leaf_blast",
            "Corn___Northern_Leaf_Blight",
            "Grape___Black_rot",
        ],
        "ingredients": "Carbendazim 12% + Mancozeb 63% WP",
        "application_instructions": "Follow the printed UPL label directions strictly; verify spray interval and dosage with a qualified agronomist.",
        "safety_information": "Toxic to aquatic organisms. Wear gloves and respirator; observe pre-harvest waiting period.",
        "manufacturer": "UPL Limited (India)",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat / UPL Limited",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "conventional",
        "severity_levels": ["mild", "moderate", "severe"],
        "regions": ["All India"],
        "is_featured": True,
        "is_popular": True,
    },
    {
        "product_name": "Syngenta Ridomil Gold Fungicide",
        "brand": "Syngenta",
        "category": "Crop Protection Products",
        "image_url": "/images/products/syngenta-ridomil-gold.svg",
        "price": 254.0,
        "original_price": 275.0,
        "currency": "INR",
        "pack_size": "100 g",
        "description": "Systemic and contact fungicide formulated for rapid management of Late Blight and downy mildew in sensitive vegetable and vine crops.",
        "supported_crops": ["Potato", "Tomato", "Grape"],
        "target_diseases": [
            "Potato___Late_blight",
            "Tomato___Late_blight",
            "Grape___Black_rot",
        ],
        "ingredients": "Metalaxyl-M 4% + Mancozeb 64% WP",
        "application_instructions": "Use strictly as per verified Syngenta label for approved regional crops; confirm dosage with local KVK officer.",
        "safety_information": "Store locked away from children and livestock. Wash hands and face thoroughly after handling.",
        "manufacturer": "Syngenta India Limited",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat / Syngenta India",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "conventional",
        "severity_levels": ["moderate", "severe"],
        "regions": ["All India"],
        "is_featured": True,
        "is_popular": False,
    },
    {
        "product_name": "Pioneer Agro Trichoderma Viride Bio Fungicide",
        "brand": "Pioneer Agro",
        "category": "Bio-Fertilizers",
        "image_url": "/images/products/trichoderma-viride.svg",
        "price": 600.0,
        "original_price": 716.0,
        "currency": "INR",
        "pack_size": "1 kg",
        "description": "Biological fungal antagonist supporting soil and root-zone suppression of fungal pathogens without chemical residue.",
        "supported_crops": ["Tomato", "Potato", "Rice", "Corn"],
        "target_diseases": [
            "Tomato___Early_blight",
            "Tomato___Septoria_leaf_spot",
            "Potato___Early_blight",
            "Rice___Brown_spot",
            "Corn___Common_rust",
        ],
        "ingredients": "Trichoderma viride (Beneficial Bio-Control Microbe)",
        "application_instructions": "Apply for seed/soil/nursery enrichment per pack label. Do not mix in the same tank with chemical fungicides.",
        "safety_information": "Store in a cool, dry place away from direct sunlight. Use clean water during application.",
        "manufacturer": "Pioneer Agro",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "biological",
        "severity_levels": ["mild", "moderate"],
        "regions": ["All India"],
        "is_featured": True,
        "is_popular": True,
    },
    {
        "product_name": "Green Era Neem A Oil (Cold Pressed)",
        "brand": "Green Era",
        "category": "Bio-Pesticides",
        "image_url": "/images/products/neem-oil.svg",
        "price": 371.0,
        "original_price": 399.0,
        "currency": "INR",
        "pack_size": "500 ml",
        "description": "Botanical cold-pressed neem oil formulation helping repel sap-sucking vectors and suppress early surface fungal spores.",
        "supported_crops": ["Tomato", "Potato", "Grape", "Apple"],
        "target_diseases": [
            "Tomato___Early_blight",
            "Tomato___Leaf_Mold",
            "Tomato___Yellow_Leaf_Curl_Virus",
            "Apple___Apple_scab",
            "Grape___Black_rot",
        ],
        "ingredients": "5% Cold Pressed Neem Oil (Azadirachtin botanical extract)",
        "application_instructions": "Spray during cool early morning or evening hours following label instructions.",
        "safety_information": "Avoid spraying in harsh midday sun to prevent leaf scorch. Wear protective gloves.",
        "manufacturer": "Green Era",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "organic",
        "severity_levels": ["mild", "moderate"],
        "regions": ["All India"],
        "is_featured": False,
        "is_popular": True,
    },
    {
        "product_name": "Bayer Confidor Insecticide",
        "brand": "Bayer",
        "category": "Insecticides",
        "image_url": "/images/products/bayer-confidor.svg",
        "price": 382.0,
        "original_price": 520.0,
        "currency": "INR",
        "pack_size": "100 ml",
        "description": "Systemic insecticide targeting whiteflies, aphids, and jassids—helping reduce vector spread of Tomato Yellow Leaf Curl Virus.",
        "supported_crops": ["Tomato"],
        "target_diseases": ["Tomato___Yellow_Leaf_Curl_Virus"],
        "ingredients": "Imidacloprid 17.8% SL",
        "application_instructions": "Use only under agricultural officer guidance to manage whitefly vectors; follow the label waiting period before harvest.",
        "safety_information": "Highly toxic to honeybees; avoid spraying during active flowering/pollinator visits. Wear protective gear.",
        "manufacturer": "Bayer CropScience Limited (India)",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat / Bayer CropScience India",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "conventional",
        "severity_levels": ["moderate", "severe"],
        "regions": ["All India"],
        "is_featured": False,
        "is_popular": True,
    },
    {
        "product_name": "IFFCO Sagarika Liquid Seaweed Bio-Stimulant",
        "brand": "IFFCO",
        "category": "Plant Growth Promoters",
        "image_url": "/images/products/iffco-sagarika.svg",
        "price": 340.0,
        "original_price": None,
        "currency": "INR",
        "pack_size": "500 ml",
        "description": "Red and brown seaweed extract bio-stimulant supporting crop vigor, flowering, stress tolerance, and healthy foliage growth.",
        "supported_crops": ["Tomato", "Potato", "Corn", "Rice", "Apple", "Grape"],
        "target_diseases": [
            "Tomato___healthy",
            "Potato___healthy",
            "Corn___healthy",
            "Rice___healthy",
            "Apple___healthy",
            "Grape___healthy",
        ],
        "ingredients": "Seaweed Extract Bio-Stimulant (Natural Trace Minerals & Cytokinins)",
        "application_instructions": "Apply during key vegetative and flowering stages according to official IFFCO label recommendations.",
        "safety_information": "Store in a cool shaded place. Shake well before dilution.",
        "manufacturer": "Indian Farmers Fertiliser Cooperative (IFFCO)",
        "purchase_url": "https://www.iffcobazar.in/",
        "info_source": "IFFCO Official MRP / Partner Portals",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "organic",
        "severity_levels": ["mild", "moderate", "severe"],
        "regions": ["All India"],
        "is_featured": True,
        "is_popular": True,
    },
    {
        "product_name": "IFFCO Nano Urea (Liquid)",
        "brand": "IFFCO",
        "category": "Chemical Fertilizers",
        "image_url": "/images/products/iffco-nano-urea.svg",
        "price": 225.0,
        "original_price": None,
        "currency": "INR",
        "pack_size": "500 ml",
        "description": "Liquid nano nitrogen foliar nutrition helping reduce bulk urea overuse while supporting balanced vegetative crop growth.",
        "supported_crops": ["Rice", "Corn", "Tomato", "Potato"],
        "target_diseases": [
            "Rice___healthy",
            "Corn___healthy",
            "Tomato___healthy",
            "Potato___healthy",
        ],
        "ingredients": "Nano Nitrogen Particles (4% total nitrogen w/v)",
        "application_instructions": "Foliar spray at active tillering/vegetative stages as per IFFCO guidelines; avoid excessive nitrogen during blight outbreaks.",
        "safety_information": "Do not ingest. Wash hands after spraying and avoid spraying during strong wind or rain.",
        "manufacturer": "Indian Farmers Fertiliser Cooperative (IFFCO)",
        "purchase_url": "https://www.iffcobazar.in/",
        "info_source": "IFFCO Official MRP",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "conventional",
        "severity_levels": ["mild", "moderate", "severe"],
        "regions": ["All India"],
        "is_featured": False,
        "is_popular": True,
    },
    {
        "product_name": "IFFCO Urban Gardens Nutri-Rich Seaweed Vermicompost",
        "brand": "IFFCO Urban Gardens",
        "category": "Organic Fertilizers",
        "image_url": "/images/products/iffco-vermicompost.svg",
        "price": 349.0,
        "original_price": None,
        "currency": "INR",
        "pack_size": "5 kg",
        "description": "Seaweed-fortified organic vermicompost enriching soil structure, moisture retention, and beneficial microbial life.",
        "supported_crops": ["Tomato", "Potato", "Corn", "Rice", "Apple", "Grape"],
        "target_diseases": [
            "Tomato___healthy",
            "Potato___healthy",
            "Corn___healthy",
            "Rice___healthy",
            "Apple___healthy",
            "Grape___healthy",
        ],
        "ingredients": "Organic Vermicompost Enriched with Seaweed Minerals",
        "application_instructions": "Mix into root-zone soil during planting or top-dressing alongside regular organic watering.",
        "safety_information": "Keep bag sealed in a dry area away from direct moisture.",
        "manufacturer": "IFFCO Urban Gardens",
        "purchase_url": "https://iffcourbangardens.com/",
        "info_source": "iffcourbangardens.com",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "organic",
        "severity_levels": ["mild", "moderate", "severe"],
        "regions": ["All India"],
        "is_featured": True,
        "is_popular": False,
    },
    {
        "product_name": "Katyayani Activated Humic Acid & Fulvic Acid (98%)",
        "brand": "Katyayani",
        "category": "Soil Health Products",
        "image_url": "/images/products/katyayani-humic-acid.svg",
        "price": 459.0,
        "original_price": 1299.0,
        "currency": "INR",
        "pack_size": "1 kg",
        "description": "Water-soluble humic and fulvic acid soil conditioner promoting root development and nutrient uptake in stressed fields.",
        "supported_crops": ["Tomato", "Potato", "Corn", "Rice", "Apple", "Grape"],
        "target_diseases": [
            "Tomato___healthy",
            "Potato___healthy",
            "Corn___healthy",
            "Rice___healthy",
            "Rice___Brown_spot",
            "Apple___healthy",
            "Grape___healthy",
        ],
        "ingredients": "Humic Acid & Fulvic Acid (98% Organic Soil Conditioner)",
        "application_instructions": "Use for soil drenching or drip irrigation per manufacturer instructions and soil health test advice.",
        "safety_information": "Store in airtight container away from moisture and children.",
        "manufacturer": "Katyayani Organics",
        "purchase_url": "https://www.bighaat.com/",
        "info_source": "BigHaat",
        "last_price_updated": "2026-12-07",
        "verification_status": "verified",
        "treatment_type": "organic",
        "severity_levels": ["mild", "moderate"],
        "regions": ["All India"],
        "is_featured": False,
        "is_popular": False,
    },
]


def _normalize_token(value: str) -> str:
    return (
        value.strip()
        .lower()
        .replace("___", "_")
        .replace("-", "_")
        .replace(" ", "_")
    )


def format_inr_price(price: Optional[float]) -> str:
    """Format an INR numeric price using Indian grouping (e.g. ₹1,250) or fallback."""
    if price is None:
        return "Price not available"
    rounded = int(round(price))
    s = str(rounded)
    if len(s) <= 3:
        return f"₹{s}"
    last3 = s[-3:]
    rest = s[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    return f"₹{','.join(reversed(groups))},{last3}"


def _deserialize_product(row: Any) -> Dict[str, Any]:
    row_keys = row.keys()
    product_name = (
        row["product_name"]
        if "product_name" in row_keys and row["product_name"]
        else row["name"]
        if "name" in row_keys
        else ""
    )
    ingredients = (
        row["ingredients"]
        if "ingredients" in row_keys and row["ingredients"]
        else row["active_ingredients"]
        if "active_ingredients" in row_keys
        else ""
    )
    app_instr = (
        row["application_instructions"]
        if "application_instructions" in row_keys and row["application_instructions"]
        else row["label_info"]
        if "label_info" in row_keys
        else ""
    )
    safety = (
        row["safety_information"]
        if "safety_information" in row_keys and row["safety_information"]
        else row["safety_precautions"]
        if "safety_precautions" in row_keys
        else ""
    )
    purchase_url = (
        row["purchase_url"]
        if "purchase_url" in row_keys and row["purchase_url"]
        else row["external_url"]
        if "external_url" in row_keys
        else None
    )

    price_val = float(row["price"]) if row["price"] is not None else None
    orig_val = float(row["original_price"]) if row["original_price"] is not None else None
    discount_percent = None
    if price_val is not None and orig_val is not None and orig_val > price_val:
        discount_percent = int(round(((orig_val - price_val) / orig_val) * 100))

    return {
        "product_id": int(row["id"]),
        "id": int(row["id"]),
        "product_name": product_name,
        "brand": row["brand"],
        "category": row["category"],
        "image_url": row["image_url"] or "",
        "price": price_val,
        "price_formatted": format_inr_price(price_val),
        "original_price": orig_val,
        "original_price_formatted": format_inr_price(orig_val) if orig_val is not None else None,
        "discount_percent": discount_percent,
        "currency": row["currency"] or "INR",
        "pack_size": row["pack_size"] or "",
        "description": row["description"],
        "supported_crops": json.loads(row["supported_crops"]),
        "target_diseases": json.loads(row["target_diseases"]),
        "ingredients": ingredients,
        "application_instructions": app_instr,
        "safety_information": safety,
        "manufacturer": row["manufacturer"],
        "purchase_url": purchase_url,
        "info_source": row["info_source"] or "Verified Source",
        "last_price_updated": row["last_price_updated"] or "Not specified",
        "verification_status": row["verification_status"] or "verified",
        "treatment_type": row["treatment_type"] or "organic",
        "severity_levels": json.loads(row["severity_levels"]),
        "regions": json.loads(row["regions"]),
        "is_featured": bool(row["is_featured"]),
        "is_popular": bool(row["is_popular"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def ensure_verified_catalogue(db_path: Path) -> None:
    """Clean legacy sample rows and ensure all verified Indian products & images are present."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        # Remove legacy sample placeholder entries from earlier schema versions
        conn.execute("DELETE FROM products WHERE brand = 'Sample Development Entry'")
        rows = conn.execute("SELECT id, product_name, image_url FROM products").fetchall()
        existing_map = {str(r["product_name"]): (int(r["id"]), r["image_url"] or "") for r in rows}

    for item in VERIFIED_INDIAN_CATALOGUE:
        pname = item["product_name"]
        if pname not in existing_map:
            create_product(db_path, item)
        else:
            row_id, curr_img = existing_map[pname]
            if not curr_img and item.get("image_url"):
                with get_connection(db_path) as conn:
                    conn.execute(
                        "UPDATE products SET image_url = ? WHERE id = ?",
                        (item["image_url"], row_id),
                    )


def list_products(
    db_path: Path,
    *,
    category: Optional[str] = None,
    crop: Optional[str] = None,
    disease: Optional[str] = None,
    search: Optional[str] = None,
    sort: Optional[str] = None,
    section: Optional[str] = None,
    auto_seed: bool = True,
) -> List[Dict[str, Any]]:
    """Return products from SQLite with filtering and sorting."""
    if auto_seed:
        ensure_verified_catalogue(db_path)
    else:
        init_db(db_path)

    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM products ORDER BY id ASC").fetchall()

    items = [_deserialize_product(row) for row in rows]
    filtered: List[Dict[str, Any]] = []

    norm_disease = _normalize_token(disease) if disease else ""
    norm_crop = crop.strip().lower() if crop and crop.strip().lower() != "all" else ""
    norm_cat = category.strip().lower() if category and category.strip().lower() != "all" else ""
    q = search.strip().lower() if search else ""
    sec = section.strip().lower() if section else ""

    for item in items:
        if norm_cat and item["category"].strip().lower() != norm_cat:
            continue
        if norm_crop and not any(c.strip().lower() == norm_crop for c in item["supported_crops"]):
            continue
        if norm_disease:
            disease_tokens = {_normalize_token(d) for d in item["target_diseases"]}
            if norm_disease not in disease_tokens and not any(
                norm_disease in tok or tok.endswith(f"_{norm_disease}") for tok in disease_tokens
            ):
                continue
        if sec == "featured" and not item["is_featured"]:
            continue
        if sec == "popular" and not item["is_popular"]:
            continue
        if sec == "organic" and item["treatment_type"] not in ("organic", "biological"):
            continue
        if sec == "fertilizers" and item["category"] not in (
            "Organic Fertilizers",
            "Chemical Fertilizers",
            "Bio-Fertilizers",
            "Soil Health Products",
        ):
            continue
        if sec == "disease_management" and item["category"] not in (
            "Fungicides",
            "Bio-Pesticides",
            "Insecticides",
            "Crop Protection Products",
        ):
            continue
        if q:
            haystack = " ".join(
                [
                    item["product_name"],
                    item["brand"],
                    item["category"],
                    item["description"],
                    item["ingredients"],
                    " ".join(item["supported_crops"]),
                    " ".join(item["target_diseases"]),
                ]
            ).lower()
            if q not in haystack:
                continue
        filtered.append(item)

    if sort == "price_asc":
        filtered.sort(key=lambda x: (x["price"] is None, x["price"] or 0.0))
    elif sort == "price_desc":
        filtered.sort(key=lambda x: (x["price"] is None, -(x["price"] or 0.0)))

    return filtered


def get_product_by_id(db_path: Path, product_id: int) -> Optional[Dict[str, Any]]:
    """Fetch a single product by ID."""
    ensure_verified_catalogue(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    return _deserialize_product(row) if row else None


def create_product(db_path: Path, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Insert a new product into the SQLite catalogue."""
    init_db(db_path)
    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO products (
                product_name, brand, category, image_url, price, original_price, currency,
                pack_size, description, supported_crops, target_diseases, ingredients,
                application_instructions, safety_information, manufacturer, purchase_url,
                info_source, last_price_updated, verification_status, treatment_type,
                severity_levels, regions, is_featured, is_popular, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["product_name"].strip(),
                payload["brand"].strip(),
                payload["category"].strip(),
                (payload.get("image_url") or "").strip(),
                payload.get("price"),
                payload.get("original_price"),
                payload.get("currency", "INR"),
                (payload.get("pack_size") or "").strip(),
                payload["description"].strip(),
                json.dumps(payload["supported_crops"]),
                json.dumps(payload["target_diseases"]),
                payload["ingredients"].strip(),
                payload["application_instructions"].strip(),
                payload["safety_information"].strip(),
                payload["manufacturer"].strip(),
                (payload.get("purchase_url") or "").strip() or None,
                (payload.get("info_source") or "Admin Verified Catalogue").strip(),
                payload.get("last_price_updated") or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                payload.get("verification_status", "verified"),
                payload.get("treatment_type", "organic"),
                json.dumps(payload.get("severity_levels") or ["mild", "moderate", "severe"]),
                json.dumps(payload.get("regions") or ["All India"]),
                1 if payload.get("is_featured") else 0,
                1 if payload.get("is_popular") else 0,
                now,
                now,
            ),
        )
        new_id = int(cursor.lastrowid)
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM products WHERE id = ?", (new_id,)).fetchone()
    assert row is not None
    return _deserialize_product(row)


def update_product(
    db_path: Path, product_id: int, updates: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Update an existing product record."""
    existing = get_product_by_id(db_path, product_id)
    if existing is None:
        return None

    merged = {**existing}
    for key, val in updates.items():
        if val is not None:
            merged[key] = val

    now = datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE products
            SET product_name = ?, brand = ?, category = ?, image_url = ?, price = ?,
                original_price = ?, currency = ?, pack_size = ?, description = ?,
                supported_crops = ?, target_diseases = ?, ingredients = ?,
                application_instructions = ?, safety_information = ?, manufacturer = ?,
                purchase_url = ?, info_source = ?, last_price_updated = ?,
                verification_status = ?, treatment_type = ?, severity_levels = ?,
                regions = ?, is_featured = ?, is_popular = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                merged["product_name"].strip(),
                merged["brand"].strip(),
                merged["category"].strip(),
                (merged.get("image_url") or "").strip(),
                merged.get("price"),
                merged.get("original_price"),
                merged.get("currency", "INR"),
                (merged.get("pack_size") or "").strip(),
                merged["description"].strip(),
                json.dumps(merged["supported_crops"]),
                json.dumps(merged["target_diseases"]),
                merged["ingredients"].strip(),
                merged["application_instructions"].strip(),
                merged["safety_information"].strip(),
                merged["manufacturer"].strip(),
                (merged.get("purchase_url") or "").strip() or None,
                (merged.get("info_source") or "Admin Verified Catalogue").strip(),
                merged.get("last_price_updated") or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
                merged.get("verification_status", "verified"),
                merged.get("treatment_type", "organic"),
                json.dumps(merged.get("severity_levels") or ["mild", "moderate", "severe"]),
                json.dumps(merged.get("regions") or ["All India"]),
                1 if merged.get("is_featured") else 0,
                1 if merged.get("is_popular") else 0,
                now,
                product_id,
            ),
        )
    return get_product_by_id(db_path, product_id)


def delete_product(db_path: Path, product_id: int) -> bool:
    """Delete a product by ID."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
        return int(cursor.rowcount) > 0


def recommend_products(
    db_path: Path,
    *,
    disease: str,
    crop_name: Optional[str] = None,
    confidence: Optional[float] = None,
    severity: Optional[str] = None,
    region: Optional[str] = None,
    limit: int = 5,
) -> Dict[str, Any]:
    """Recommend verified products strictly compatible with crop, disease, severity, and region."""
    inferred_crop = crop_name
    if not inferred_crop and "___" in disease:
        inferred_crop = disease.split("___", 1)[0].replace("_", " ").strip()

    norm_disease = _normalize_token(disease)
    norm_crop = inferred_crop.strip().lower() if inferred_crop else ""
    norm_severity = severity.strip().lower() if severity else ""
    norm_region = region.strip().lower() if region else ""

    candidates = list_products(db_path)
    scored: List[tuple[int, Dict[str, Any]]] = []

    for prod in candidates:
        if prod["verification_status"] != "verified":
            continue

        crop_match = (
            not norm_crop
            or any(c.strip().lower() == norm_crop for c in prod["supported_crops"])
        )
        if not crop_match:
            continue

        disease_tokens = {_normalize_token(d) for d in prod["target_diseases"]}
        exact_disease = norm_disease in disease_tokens
        suffix_disease = any(
            tok.endswith(f"_{norm_disease}") or norm_disease.endswith(f"_{tok}")
            for tok in disease_tokens
        )
        if not (exact_disease or suffix_disease):
            continue

        if norm_severity:
            sev_set = {s.strip().lower() for s in prod.get("severity_levels", [])}
            if sev_set and norm_severity not in sev_set:
                continue

        if norm_region:
            reg_set = {r.strip().lower() for r in prod.get("regions", [])}
            if (
                reg_set
                and "all" not in reg_set
                and "all india" not in reg_set
                and norm_region not in reg_set
            ):
                continue

        # Relevance score based on compatibility (NOT price or popularity)
        score = 100 if exact_disease else 70
        if prod["treatment_type"] in ("organic", "biological"):
            score += 10  # Prefer lower-residue organic/biological compatibility when equally matched

        reasons = [
            f"Verified label compatibility for {inferred_crop or 'this crop'} ({disease.replace('___', ' - ').replace('_', ' ')}).",
            f"Active ingredients: {prod['ingredients']} ({prod['treatment_type'].capitalize()} approach).",
        ]
        if norm_severity:
            reasons.append(f"Compatible with {norm_severity} infection severity.")
        if norm_region:
            reasons.append(f"Available for {region} agricultural region.")

        scored.append(
            (
                score,
                {
                    **prod,
                    "why_recommended": " ".join(reasons),
                },
            )
        )

    scored.sort(key=lambda pair: -pair[0])
    matched = [pair[1] for pair in scored[:limit]]

    low_confidence_warning = None
    if confidence is not None and confidence < 0.60:
        low_confidence_warning = (
            "Prediction confidence is below 60%. Verify the leaf diagnosis with a local "
            "agricultural officer before purchasing or applying any crop protection product."
        )

    return {
        "crop_name": inferred_crop or "Unknown",
        "disease": disease,
        "confidence": confidence,
        "severity": severity,
        "region": region,
        "recommended_categories": sorted({m["category"] for m in matched}),
        "total_matches": len(matched),
        "products": matched,
        "low_confidence_warning": low_confidence_warning,
        "catalogue_notice": (
            None
            if matched
            else "No verified compatible products are currently listed for this specific crop and disease."
        ),
        "disclaimer": RECOMMENDATION_DISCLAIMER,
    }
