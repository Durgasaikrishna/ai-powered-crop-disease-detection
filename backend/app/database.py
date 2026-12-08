"""SQLite persistence layer for users, sessions, OTP codes, and crop detections."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterator, List, Optional


@contextmanager
def get_connection(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection configured with dict-like row access."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path) -> None:
    """Create application tables and run lightweight column migrations."""
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE,
                country_code TEXT,
                mobile_number TEXT,
                phone_e164 TEXT UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                remember_me INTEGER NOT NULL DEFAULT 0,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS otp_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                challenge_id TEXT NOT NULL UNIQUE,
                user_id INTEGER NOT NULL,
                purpose TEXT NOT NULL,
                code_hash TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                consumed INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                crop_name TEXT NOT NULL,
                disease_name TEXT NOT NULL,
                disease_key TEXT NOT NULL,
                status TEXT NOT NULL,
                confidence REAL NOT NULL,
                image_filename TEXT NOT NULL,
                detected_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE SET NULL
            )
            """
        )

        existing_cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(detections)").fetchall()
        }
        if "user_id" not in existing_cols:
            conn.execute("ALTER TABLE detections ADD COLUMN user_id INTEGER")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                brand TEXT NOT NULL,
                category TEXT NOT NULL,
                image_url TEXT,
                price REAL,
                original_price REAL,
                currency TEXT NOT NULL DEFAULT 'INR',
                pack_size TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL,
                supported_crops TEXT NOT NULL,
                target_diseases TEXT NOT NULL,
                ingredients TEXT NOT NULL,
                application_instructions TEXT NOT NULL,
                safety_information TEXT NOT NULL,
                manufacturer TEXT NOT NULL,
                purchase_url TEXT,
                info_source TEXT NOT NULL DEFAULT 'Verified Source',
                last_price_updated TEXT,
                verification_status TEXT NOT NULL DEFAULT 'verified',
                treatment_type TEXT NOT NULL DEFAULT 'organic',
                severity_levels TEXT NOT NULL DEFAULT '["mild","moderate","severe"]',
                regions TEXT NOT NULL DEFAULT '["All India"]',
                is_featured INTEGER NOT NULL DEFAULT 0,
                is_popular INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )

        # Migrate legacy v1 products table (which had NOT NULL columns like `name`)
        prod_cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(products)").fetchall()
        }
        if "name" in prod_cols:
            conn.execute("DROP TABLE IF EXISTS products_legacy")
            conn.execute("ALTER TABLE products RENAME TO products_legacy")
            conn.execute(
                """
                CREATE TABLE products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_name TEXT NOT NULL,
                    brand TEXT NOT NULL,
                    category TEXT NOT NULL,
                    image_url TEXT,
                    price REAL,
                    original_price REAL,
                    currency TEXT NOT NULL DEFAULT 'INR',
                    pack_size TEXT NOT NULL DEFAULT '',
                    description TEXT NOT NULL,
                    supported_crops TEXT NOT NULL,
                    target_diseases TEXT NOT NULL,
                    ingredients TEXT NOT NULL,
                    application_instructions TEXT NOT NULL,
                    safety_information TEXT NOT NULL,
                    manufacturer TEXT NOT NULL,
                    purchase_url TEXT,
                    info_source TEXT NOT NULL DEFAULT 'Verified Source',
                    last_price_updated TEXT,
                    verification_status TEXT NOT NULL DEFAULT 'verified',
                    treatment_type TEXT NOT NULL DEFAULT 'organic',
                    severity_levels TEXT NOT NULL DEFAULT '["mild","moderate","severe"]',
                    regions TEXT NOT NULL DEFAULT '["All India"]',
                    is_featured INTEGER NOT NULL DEFAULT 0,
                    is_popular INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                INSERT INTO products (
                    product_name, brand, category, image_url, description,
                    supported_crops, target_diseases, ingredients,
                    application_instructions, safety_information, manufacturer,
                    purchase_url, info_source, verification_status, treatment_type,
                    severity_levels, regions, created_at, updated_at
                )
                SELECT
                    name, brand, category, image_url, description,
                    supported_crops, target_diseases, active_ingredients,
                    label_info, safety_precautions, manufacturer,
                    external_url, info_source,
                    CASE WHEN is_verified = 1 THEN 'verified' ELSE 'unverified' END,
                    treatment_type, severity_levels, regions, created_at, updated_at
                FROM products_legacy
                WHERE brand != 'Sample Development Entry'
                """
            )
            conn.execute("DROP TABLE products_legacy")
            prod_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(products)").fetchall()
            }

        for col_sql in (
            "price REAL",
            "original_price REAL",
            "currency TEXT NOT NULL DEFAULT 'INR'",
            "pack_size TEXT NOT NULL DEFAULT ''",
            "ingredients TEXT",
            "application_instructions TEXT",
            "safety_information TEXT",
            "purchase_url TEXT",
            "last_price_updated TEXT",
            "verification_status TEXT NOT NULL DEFAULT 'verified'",
            "is_featured INTEGER NOT NULL DEFAULT 0",
            "is_popular INTEGER NOT NULL DEFAULT 0",
        ):
            col_name = col_sql.split(" ", 1)[0]
            if col_name not in prod_cols:
                conn.execute(f"ALTER TABLE products ADD COLUMN {col_sql}")


def save_detection(
    db_path: Path,
    *,
    crop_name: str,
    disease_name: str,
    disease_key: str,
    status: str,
    confidence: float,
    image_filename: str,
    user_id: Optional[int] = None,
    detected_at: Optional[str] = None,
) -> Dict[str, object]:
    """Insert a detection record and return the stored row as a dictionary."""
    init_db(db_path)
    timestamp = detected_at or datetime.now(timezone.utc).isoformat()
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO detections (
                user_id,
                crop_name,
                disease_name,
                disease_key,
                status,
                confidence,
                image_filename,
                detected_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                crop_name,
                disease_name,
                disease_key,
                status,
                round(float(confidence), 4),
                image_filename,
                timestamp,
            ),
        )
        record_id = int(cursor.lastrowid)

    return {
        "id": record_id,
        "user_id": user_id,
        "crop_name": crop_name,
        "disease_name": disease_name,
        "disease_key": disease_key,
        "status": status,
        "confidence": round(float(confidence), 4),
        "confidence_percent": round(float(confidence) * 100.0, 2),
        "image_filename": image_filename,
        "detected_at": timestamp,
    }


def get_history(
    db_path: Path,
    limit: int = 50,
    offset: int = 0,
    user_id: Optional[int] = None,
    search: Optional[str] = None,
    disease: Optional[str] = None,
    status: Optional[str] = None,
) -> List[Dict[str, object]]:
    """Return filtered detection history ordered from newest to oldest."""
    init_db(db_path)
    clauses: List[str] = []
    params: List[object] = []

    if user_id is not None:
        clauses.append("(user_id = ? OR user_id IS NULL)")
        params.append(user_id)

    if search and search.strip():
        like_term = f"%{search.strip().lower()}%"
        clauses.append(
            "(LOWER(crop_name) LIKE ? OR LOWER(disease_name) LIKE ? OR LOWER(disease_key) LIKE ?)"
        )
        params.extend([like_term, like_term, like_term])

    if disease and disease.strip() and disease.strip().lower() != "all":
        clauses.append("(disease_key = ? OR LOWER(disease_name) = ?)")
        params.extend([disease.strip(), disease.strip().lower()])

    if status and status.strip() and status.strip().lower() != "all":
        clauses.append("LOWER(status) = ?")
        params.append(status.strip().lower())

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"""
        SELECT
            id,
            user_id,
            crop_name,
            disease_name,
            disease_key,
            status,
            confidence,
            image_filename,
            detected_at
        FROM detections
        {where_sql}
        ORDER BY id DESC
        LIMIT ? OFFSET ?
    """
    params.extend([limit, offset])

    with get_connection(db_path) as conn:
        rows = conn.execute(query, tuple(params)).fetchall()

    results: List[Dict[str, object]] = []
    for row in rows:
        item = dict(row)
        item["confidence_percent"] = round(float(item["confidence"]) * 100.0, 2)
        results.append(item)
    return results


def get_detection_by_id(
    db_path: Path,
    detection_id: int,
    user_id: Optional[int] = None,
) -> Optional[Dict[str, object]]:
    """Fetch a single detection record by primary key ID."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        if user_id is not None:
            row = conn.execute(
                """
                SELECT
                    id,
                    user_id,
                    crop_name,
                    disease_name,
                    disease_key,
                    status,
                    confidence,
                    image_filename,
                    detected_at
                FROM detections
                WHERE id = ? AND (user_id = ? OR user_id IS NULL)
                """,
                (detection_id, user_id),
            ).fetchone()
        else:
            row = conn.execute(
                """
                SELECT
                    id,
                    user_id,
                    crop_name,
                    disease_name,
                    disease_key,
                    status,
                    confidence,
                    image_filename,
                    detected_at
                FROM detections
                WHERE id = ?
                """,
                (detection_id,),
            ).fetchone()

    if row is None:
        return None
    item = dict(row)
    item["confidence_percent"] = round(float(item["confidence"]) * 100.0, 2)
    return item


def delete_detection(
    db_path: Path,
    detection_id: int,
    user_id: Optional[int] = None,
) -> Optional[Dict[str, object]]:
    """Delete a single detection record and return it if found."""
    record = get_detection_by_id(db_path, detection_id, user_id=user_id)
    if record is None:
        return None

    with get_connection(db_path) as conn:
        if user_id is not None:
            conn.execute(
                "DELETE FROM detections WHERE id = ? AND (user_id = ? OR user_id IS NULL)",
                (detection_id, user_id),
            )
        else:
            conn.execute("DELETE FROM detections WHERE id = ?", (detection_id,))
    return record


def clear_history(db_path: Path, user_id: Optional[int] = None) -> int:
    """Delete all detection history records for the user and return count deleted."""
    init_db(db_path)
    with get_connection(db_path) as conn:
        if user_id is not None:
            cursor = conn.execute(
                "DELETE FROM detections WHERE user_id = ? OR user_id IS NULL",
                (user_id,),
            )
        else:
            cursor = conn.execute("DELETE FROM detections")
        return int(cursor.rowcount)


def get_detection_stats(
    db_path: Path, user_id: Optional[int] = None
) -> Dict[str, object]:
    """Compute aggregate detection statistics from SQLite."""
    init_db(db_path)
    where_clause = "WHERE (user_id = ? OR user_id IS NULL)" if user_id is not None else ""
    params = (user_id,) if user_id is not None else ()

    with get_connection(db_path) as conn:
        row = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_scans,
                COALESCE(SUM(CASE WHEN LOWER(status) = 'healthy' THEN 1 ELSE 0 END), 0) AS healthy_count,
                COALESCE(SUM(CASE WHEN LOWER(status) = 'infected' THEN 1 ELSE 0 END), 0) AS infected_count,
                COALESCE(AVG(confidence), 0.0) AS avg_confidence
            FROM detections
            {where_clause}
            """,
            params,
        ).fetchone()

    total_scans = int(row["total_scans"]) if row else 0
    healthy_count = int(row["healthy_count"]) if row else 0
    infected_count = int(row["infected_count"]) if row else 0
    avg_conf = round(float(row["avg_confidence"]) * 100.0, 1) if row and total_scans else 0.0

    return {
        "total_scans": total_scans,
        "healthy_count": healthy_count,
        "infected_count": infected_count,
        "avg_confidence_percent": avg_conf,
    }
