"""Agricultural advisory loader reading separate JSON files from advisory_data/."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


class AdvisoryNotFoundError(KeyError):
    """Raised when no advisory record matches the requested disease name."""


# Safe, evidence-based causes, organic care, and officer-verified chemical context
CATEGORY_GUIDANCE = {
    "Fungal Disease": {
        "causes": {
            "en": [
                "Caused by fungal spores that survive in infected crop debris, soil, or seeds.",
                "Spreads rapidly during warm humid weather, morning dew, rain splash, and crowded planting.",
            ],
            "te": [
                "పాత పంట వ్యర్థాలు, మట్టి లేదా విత్తనాల్లో ఉండే ఫంగస్ (శిలీంధ్ర) బీజాల ద్వారా వస్తుంది.",
                "తేమ వాతావరణం, వర్షపు చినుకులు మరియు మొక్కలు దగ్గరగా ఉండటం వల్ల వేగంగా వ్యాపిస్తుంది.",
            ],
        },
        "chemical_options": {
            "en": [
                "If cultural removal is not enough, consult your local agricultural officer or Krishi Vigyan Kendra (KVK) to select an approved, crop-stage-safe fungicide and exact dosage.",
                "Never mix unknown chemicals or exceed label instructions.",
            ],
            "te": [
                "సాధారణ నియంత్రణ సరిపోకపోతే, మీ పంట దశకు సరిపోయే అనుమతి పొందిన ఫంగిసైడ్ మరియు సరైన మోతాదు కోసం స్థానిక వ్యవసాయ అధికారి లేదా KVK నిపుణులను సంప్రదించండి.",
                "తెలియని రసాయనాలను కలపవద్దు మరియు సూచించిన మోతాదును మించవద్దు.",
            ],
        },
    },
    "Fungal-like Disease": {
        "causes": {
            "en": [
                "Caused by water-mold (oomycete) pathogens that multiply quickly in cool, wet, and cloudy weather.",
                "Spread via wind-borne spores, rain splash, and infected seed tubers or seedlings.",
            ],
            "te": [
                "చల్లని, తడిగా ఉన్న మరియు మేఘావృత వాతావరణంలో వేగంగా పెరిగే శిలీంధ్ర జాతి సూక్ష్మజీవుల వల్ల వస్తుంది.",
                "గాలి, వర్షపు చినుకులు మరియు వ్యాధి సోకిన విత్తనాల ద్వారా వ్యాపిస్తుంది.",
            ],
        },
        "chemical_options": {
            "en": [
                "Because late blight and oomycete infections spread very quickly, contact your local agricultural officer promptly for an approved protective/curative option.",
            ],
            "te": [
                "ఈ వ్యాధి చాలా వేగంగా వ్యాపిస్తుంది కాబట్టి వెంటనే మీ స్థానిక వ్యవసాయ అధికారిని సంప్రదించి సురక్షితమైన నివారణ మందు సలహా తీసుకోండి.",
            ],
        },
    },
    "Bacterial Disease": {
        "causes": {
            "en": [
                "Caused by plant-pathogenic bacteria entering through leaf pores or tiny wounds.",
                "Spread by driving rain, irrigation water running between plots, contaminated tools, and handling wet plants.",
            ],
            "te": [
                "ఆకుల రంధ్రాలు లేదా చిన్న గాయాల ద్వారా మొక్కలోకి ప్రవేశించే బాక్టీరియా వల్ల వస్తుంది.",
                "వర్షపు చినుకులు, ఒక పొలం నుండి మరొక పొలంలోకి వెళ్ళే నీరు మరియు తడి మొక్కలను తాకడం ద్వారా వ్యాపిస్తుంది.",
            ],
        },
        "chemical_options": {
            "en": [
                "Standard fungicides do not control bacterial diseases. Ask a qualified agricultural officer whether an approved copper-based or bio-bactericide option is suitable.",
            ],
            "te": [
                "సాధారణ ఫంగస్ మందులు బాక్టీరియా వ్యాధులను తగ్గించవు. వ్యవసాయ అధికారి సలహాతో మాత్రమే తగిన కాపర్ లేదా జీవ నియంత్రణ మందులను వాడండి.",
            ],
        },
    },
    "Viral Disease": {
        "causes": {
            "en": [
                "Caused by plant viruses transmitted mainly by sap-sucking insects such as whiteflies or aphids.",
                "Nearby weed hosts and infected seedlings accelerate spread across the field.",
            ],
            "te": [
                "ప్రధానంగా తెల్లదోమలు లేదా పేనుబంక వంటి రసం పీల్చే పురుగుల ద్వారా వ్యాపించే వైరస్ వల్ల వస్తుంది.",
                "పొలం చుట్టూ ఉన్న కలుపు మొక్కలు వ్యాధి వ్యాప్తిని వేగవంతం చేస్తాయి.",
            ],
        },
        "chemical_options": {
            "en": [
                "There is no chemical cure once a plant is infected with a virus. Consult your agricultural officer on safe vector (whitefly) control to protect healthy plants.",
            ],
            "te": [
                "వైరస్ సోకిన మొక్కకు పూర్తిగా నయం చేసే మందు లేదు. ఆరోగ్యమైన మొక్కలను కాపాడేందుకు తెల్లదోమ నియంత్రణపై వ్యవసాయ అధికారి సలహా తీసుకోండి.",
            ],
        },
    },
    "Healthy": {
        "causes": {
            "en": ["No disease pathogen detected; leaf tissue appears healthy and well-nourished."],
            "te": ["వ్యాధి కారక సూక్ష్మజీవులు కనిపించలేదు; ఆకు ఆరోగ్యంగా ఉంది."],
        },
        "chemical_options": {
            "en": ["No chemical treatment is needed for healthy crops."],
            "te": ["ఆరోగ్యకరమైన పంటకు ఎలాంటి రసాయన మందులు అవసరం లేదు."],
        },
    },
}


class AdvisoryService:
    """Loads and serves bilingual agricultural advisory data."""

    def __init__(self, advisory_dir: Path) -> None:
        self.advisory_dir = Path(advisory_dir)
        self._cache: Dict[str, Dict[str, Any]] = {}

    def _read_json(self, filename: str) -> Dict[str, Any]:
        if filename not in self._cache:
            path = self.advisory_dir / filename
            if not path.is_file():
                raise FileNotFoundError(f"Advisory JSON file missing: {path}")
            with path.open("r", encoding="utf-8") as fh:
                self._cache[filename] = json.load(fh)
        return self._cache[filename]

    def get_disclaimer(self) -> Dict[str, str]:
        diseases_doc = self._read_json("diseases.json")
        return diseases_doc["disclaimer"]

    def _resolve_disease_key(self, disease_name: str) -> str:
        diseases_map = self._read_json("diseases.json")["diseases"]
        if disease_name in diseases_map:
            return disease_name

        target = disease_name.strip().lower()
        target_norm = target.replace("___", "_").replace("-", "_").replace(" ", "_")

        for key, info in diseases_map.items():
            if key.lower() == target:
                return key
            key_norm = key.lower().replace("___", "_").replace("-", "_").replace(" ", "_")
            if key_norm == target_norm:
                return key
            readable = f"{info['crop']} {info['disease_name']}".lower().replace(" ", "_")
            if readable == target_norm:
                return key

        for key, info in diseases_map.items():
            if info["disease_name"].strip().lower() == target:
                return key

        raise AdvisoryNotFoundError(f"No advisory information found for '{disease_name}'.")

    def get_disease_advisory(self, disease_name: str) -> Dict[str, Any]:
        """Return full bilingual advisory details including causes, organic, chemical, and crop guidance."""
        diseases_doc = self._read_json("diseases.json")
        crops_doc = self._read_json("crops.json")["crops"]
        symptoms_doc = self._read_json("symptoms.json")["symptoms"]
        prevention_doc = self._read_json("prevention.json")["prevention"]
        treatments_doc = self._read_json("treatments.json")["treatments"]

        key = self._resolve_disease_key(disease_name)
        info = diseases_doc["diseases"][key]
        symptoms = symptoms_doc.get(key, {"en": [], "te": []})
        prevention = prevention_doc.get(key, {"en": [], "te": []})
        treatments = treatments_doc.get(key, {"en": [], "te": []})

        category = info.get("category", "Fungal Disease")
        cat_info = CATEGORY_GUIDANCE.get(category, CATEGORY_GUIDANCE["Fungal Disease"])
        crop_info = crops_doc.get(info["crop"], {})

        fert_irr_en: List[str] = []
        fert_irr_te: List[str] = []
        if crop_info.get("water_management"):
            fert_irr_en.append(f"Irrigation: {crop_info['water_management']}")
        if crop_info.get("fertilizer_guidance"):
            fert_irr_en.append(f"Fertilizer: {crop_info['fertilizer_guidance']}")
        if crop_info.get("water_management_te"):
            fert_irr_te.append(f"నీటి యాజమాన్యం: {crop_info['water_management_te']}")
        if crop_info.get("fertilizer_guidance_te"):
            fert_irr_te.append(f"ఎరువులు: {crop_info['fertilizer_guidance_te']}")

        organic_en = list(treatments.get("en", []))
        organic_te = list(treatments.get("te", []))
        if not info.get("is_healthy"):
            organic_en.append(
                "Organic/Biological care: Remove infected leaves safely and ask your local KVK about Neem-based or Trichoderma bio-control suited to your crop."
            )
            organic_te.append(
                "సేంద్రియ సంరక్షణ: వ్యాధి ఆకులను తీసివేసి, వేప ఆధారిత లేదా ట్రైకోడెర్మా జీవ నియంత్రణ పద్ధతులపై KVK నిపుణులను అడగండి."
            )

        return {
            "disease_key": key,
            "crop_name": info["crop"],
            "crop_name_te": info["crop_te"],
            "disease_name": info["disease_name"],
            "disease_name_te": info["disease_name_te"],
            "is_healthy": bool(info["is_healthy"]),
            "category": category,
            "category_te": info["category_te"],
            "summary": {
                "en": info["summary"],
                "te": info["summary_te"],
            },
            "causes": cat_info["causes"],
            "symptoms": {
                "en": list(symptoms.get("en", [])),
                "te": list(symptoms.get("te", [])),
            },
            "prevention": {
                "en": list(prevention.get("en", [])),
                "te": list(prevention.get("te", [])),
            },
            "treatments": {
                "en": list(treatments.get("en", [])),
                "te": list(treatments.get("te", [])),
            },
            "organic_treatments": {
                "en": organic_en,
                "te": organic_te,
            },
            "chemical_options": cat_info["chemical_options"],
            "fertilizer_irrigation": {
                "en": fert_irr_en,
                "te": fert_irr_te,
            },
            "disclaimer": diseases_doc["disclaimer"],
        }

    def get_general_advisory(self) -> Dict[str, Any]:
        """Return general crop care, water, fertilizer, and disease prevention tips."""
        diseases_doc = self._read_json("diseases.json")
        crops_doc = self._read_json("crops.json")

        supported_diseases: List[Dict[str, Any]] = []
        for key, info in diseases_doc["diseases"].items():
            supported_diseases.append(
                {
                    "disease_key": key,
                    "crop_name": info["crop"],
                    "crop_name_te": info["crop_te"],
                    "disease_name": info["disease_name"],
                    "disease_name_te": info["disease_name_te"],
                    "is_healthy": bool(info["is_healthy"]),
                    "category": info.get("category", ""),
                }
            )

        return {
            "crops": crops_doc["crops"],
            "general_recommendations": crops_doc["general_recommendations"],
            "supported_diseases": supported_diseases,
            "disclaimer": diseases_doc["disclaimer"],
        }
