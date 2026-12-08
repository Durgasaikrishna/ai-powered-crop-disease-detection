"""Tests for verified INR product catalogue, search, price sorting, photo upload, & recommendations."""

from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import make_test_image_bytes


def test_products_and_recommendations_require_auth(
    unauthenticated_client: TestClient,
) -> None:
    assert unauthenticated_client.get("/api/products").status_code == 401
    assert unauthenticated_client.get("/api/products/search").status_code == 401
    assert (
        unauthenticated_client.get("/api/recommendations/Tomato___Early_blight").status_code
        == 401
    )


def test_verified_indian_catalogue_price_formatting_and_sorting(
    client: TestClient,
) -> None:
    res = client.get("/api/products")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 10
    assert len(data["categories"]) == 9
    assert "Fungicides" in data["categories"]
    assert "Chemical Fertilizers" in data["categories"]

    # Price sorting low-to-high
    asc_res = client.get("/api/products?sort=price_asc")
    assert asc_res.status_code == 200
    asc_prices = [p["price"] for p in asc_res.json()["products"] if p["price"] is not None]
    assert asc_prices == sorted(asc_prices)

    # Price sorting high-to-low
    desc_res = client.get("/api/products?sort=price_desc")
    assert desc_res.status_code == 200
    desc_prices = [p["price"] for p in desc_res.json()["products"] if p["price"] is not None]
    assert desc_prices == sorted(desc_prices, reverse=True)

    # Search endpoint
    search_res = client.get("/api/products/search?q=Nativo")
    assert search_res.status_code == 200
    assert search_res.json()["total"] >= 1
    assert search_res.json()["products"][0]["currency"] == "INR"
    assert search_res.json()["products"][0]["price_formatted"].startswith("₹")


def test_product_crud_unavailable_price_image_upload_and_recommendations(
    client: TestClient,
) -> None:
    # Create a verified product without price -> must display "Price not available"
    create_res = client.post(
        "/api/products",
        json={
            "product_name": "Custom Apple Scab Bio Protectant",
            "brand": "Verified Agro Test",
            "category": "Bio-Pesticides",
            "price": None,
            "pack_size": "500 ml",
            "description": "Verified biological protectant for apple scab management.",
            "supported_crops": ["Apple"],
            "target_diseases": ["Apple___Apple_scab"],
            "ingredients": "Bacillus subtilis",
            "application_instructions": "Follow verified pack label directions.",
            "safety_information": "Wear gloves and consult local horticulture officer.",
            "manufacturer": "Verified Agro India",
            "purchase_url": "https://www.bighaat.com/",
            "last_price_updated": "2026-12-07",
            "treatment_type": "biological",
            "regions": ["Himachal Pradesh"],
            "is_featured": True,
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    pid = created["product_id"]
    assert created["price_formatted"] == "Price not available"

    # Upload a genuine packaging image for this product
    img_res = client.post(
        f"/api/products/{pid}/image",
        files={"file": ("pack.jpg", make_test_image_bytes(), "image/jpeg")},
    )
    assert img_res.status_code == 200
    assert img_res.json()["image_url"].startswith("/uploads/products/")

    # Recommend strictly for Tomato___Early_blight -> must NOT include Apple product
    rec_tomato = client.post(
        "/api/recommendations",
        json={
            "crop_name": "Tomato",
            "disease": "Tomato___Early_blight",
            "confidence": 0.91,
        },
    )
    assert rec_tomato.status_code == 200
    t_products = rec_tomato.json()["products"]
    assert len(t_products) > 0
    assert all("Tomato" in p["supported_crops"] for p in t_products)
    assert all(p["product_id"] != pid for p in t_products)

    # Recommend for Apple___Apple_scab in Himachal Pradesh -> includes created Apple product
    rec_apple = client.get(
        "/api/recommendations/Apple___Apple_scab?crop=Apple&region=Himachal%20Pradesh"
    )
    assert rec_apple.status_code == 200
    apple_ids = [p["product_id"] for p in rec_apple.json()["products"]]
    assert pid in apple_ids

    # Update & Delete
    upd = client.put(f"/api/products/{pid}", json={"price": 1250})
    assert upd.status_code == 200
    assert upd.json()["price_formatted"] == "₹1,250"

    assert client.delete(f"/api/products/{pid}").status_code == 200
    assert client.get(f"/api/products/{pid}").status_code == 404
