"""
Crop Recommender Engine using Model B
Loads model_b.joblib (Random Forest Pipeline with 57 classes)
Generates top-k recommended crops with confidence score, Kerala agricultural
suitability, KAU cultivation package, and related government subsidy schemes.
"""

import os
import joblib
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from core.logger import get_logger
from .crop_kb import get_crop_info

logger = get_logger("krishimitra.crop_recommendation")

MODEL_B_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "models",
    "crop_recommendation",
    "model_b.joblib"
)

# Standard Kerala District Profiles with typical soil, temp, and humidity defaults
KERALA_DISTRICT_PROFILES = {
    "Palakkad": {
        "soil_type": "alluvial soil",
        "temperature": 31.0,
        "humidity": 68.0,
        "ph": 6.8,
        "nitrogen": 85.0,
        "phosphorus": 45.0,
        "potassium": 50.0,
        "description": "Granary of Kerala - hot plains with alluvial & black soil suited for rice, groundnut, pulses"
    },
    "Wayanad": {
        "soil_type": "laterite soil",
        "temperature": 23.0,
        "humidity": 84.0,
        "ph": 5.8,
        "nitrogen": 90.0,
        "phosphorus": 40.0,
        "potassium": 55.0,
        "description": "Highland plateau with rich laterite soil, cool climate suited for spices, tubers, and vegetables"
    },
    "Idukki": {
        "soil_type": "red loamy soil",
        "temperature": 20.0,
        "humidity": 88.0,
        "ph": 5.6,
        "nitrogen": 80.0,
        "phosphorus": 38.0,
        "potassium": 60.0,
        "description": "Cool high ranges suited for cool-season cole crops (cabbage, carrot, cauliflower) and spices"
    },
    "Alappuzha": {
        "soil_type": "alluvial soil",
        "temperature": 29.0,
        "humidity": 85.0,
        "ph": 6.2,
        "nitrogen": 80.0,
        "phosphorus": 42.0,
        "potassium": 45.0,
        "description": "Kuttanad delta & Onattukara tract - water-rich alluvial soil suited for paddy, sesame, and vegetables"
    },
    "Thrissur": {
        "soil_type": "laterite soil",
        "temperature": 29.5,
        "humidity": 78.0,
        "ph": 6.3,
        "nitrogen": 85.0,
        "phosphorus": 45.0,
        "potassium": 48.0,
        "description": "Kole wetlands & laterite midlands - suited for paddy, banana, vegetable cowpea, and tubers"
    },
    "Kottayam": {
        "soil_type": "laterite soil",
        "temperature": 28.5,
        "humidity": 82.0,
        "ph": 6.1,
        "nitrogen": 85.0,
        "phosphorus": 40.0,
        "potassium": 50.0,
        "description": "Well-drained midland laterite - ideal for tapioca, elephant foot yam, banana, and vegetables"
    },
    "Ernakulam": {
        "soil_type": "alluvial soil",
        "temperature": 30.0,
        "humidity": 80.0,
        "ph": 6.4,
        "nitrogen": 82.0,
        "phosphorus": 44.0,
        "potassium": 46.0,
        "description": "Alluvial coastal river basin - excellent for commercial vegetable clusters, banana, and paddy"
    },
    "Malappuram": {
        "soil_type": "laterite soil",
        "temperature": 30.0,
        "humidity": 76.0,
        "ph": 6.2,
        "nitrogen": 85.0,
        "phosphorus": 42.0,
        "potassium": 48.0,
        "description": "Midland laterite tract with river valleys - suited for banana, tubers, and vegetables"
    },
    "Kozhikode": {
        "soil_type": "laterite soil",
        "temperature": 29.5,
        "humidity": 80.0,
        "ph": 6.0,
        "nitrogen": 80.0,
        "phosphorus": 40.0,
        "potassium": 50.0,
        "description": "Coastal and midland laterite - suited for ginger, turmeric, banana, and vegetable gourds"
    },
    "Kannur": {
        "soil_type": "red lateritic loamy soil",
        "temperature": 29.0,
        "humidity": 78.0,
        "ph": 6.1,
        "nitrogen": 85.0,
        "phosphorus": 42.0,
        "potassium": 52.0,
        "description": "Lateritic soils with good drainage - ideal for pepper, tubers, banana, and cashew"
    },
    "Kasaragod": {
        "soil_type": "laterite soil",
        "temperature": 29.0,
        "humidity": 77.0,
        "ph": 6.0,
        "nitrogen": 80.0,
        "phosphorus": 40.0,
        "potassium": 50.0,
        "description": "Northern laterite strip - suited for vegetables, pulses, and plantation crops"
    },
    "Kollam": {
        "soil_type": "sandy loam soil",
        "temperature": 29.5,
        "humidity": 80.0,
        "ph": 6.3,
        "nitrogen": 80.0,
        "phosphorus": 44.0,
        "potassium": 48.0,
        "description": "Onattukara sandy loam & midlands - suited for sesame, tapioca, banana, and vegetable cowpea"
    },
    "Pathanamthitta": {
        "soil_type": "red loamy soil",
        "temperature": 28.0,
        "humidity": 82.0,
        "ph": 5.9,
        "nitrogen": 85.0,
        "phosphorus": 40.0,
        "potassium": 52.0,
        "description": "Midland and foothill soils - suited for tubers (elephant foot yam, tapioca), banana, and spices"
    },
    "Thiruvananthapuram": {
        "soil_type": "red loamy soil",
        "temperature": 30.0,
        "humidity": 79.0,
        "ph": 6.2,
        "nitrogen": 82.0,
        "phosphorus": 44.0,
        "potassium": 48.0,
        "description": "Southern red loam and coastal tracts - suited for vegetable clusters, banana, and tubers"
    }
}

VALID_SOIL_TYPES = [
    "laterite soil",
    "red loamy soil",
    "alluvial soil",
    "loamy soil",
    "clay soil",
    "clay loam soil",
    "sandy loam soil",
    "sandy soil",
    "black soil",
    "well-drained soil",
    "red lateritic loamy soil"
]

VALID_SEASONS = [
    "kharif", # Virippu (Monsoon / Autumn crop)
    "rabi",   # Mundakan (Post-Monsoon / Winter crop)
    "zaid"    # Puncha (Summer / Irrigated crop)
]

VALID_WATER_SOURCES = [
    "rainfed",
    "irrigated"
]


class CropRecommender:
    """Wrapper around Model B (Random Forest ML Pipeline with 57 classes)."""

    def __init__(self):
        self._model_data = None
        self._pipeline = None
        self._encoder = None
        self._classes = []
        self._is_loaded = False

    def load_model(self):
        """Loads model_b.joblib if not already in memory."""
        if self._is_loaded and self._pipeline is not None:
            return True

        if not os.path.exists(MODEL_B_PATH):
            logger.error(f"Model B file not found at: {MODEL_B_PATH}")
            return False

        try:
            logger.info(f"Loading Model B from {MODEL_B_PATH}...")
            self._model_data = joblib.load(MODEL_B_PATH)
            self._pipeline = self._model_data["model"]
            self._encoder = self._model_data["encoder"]
            self._classes = list(self._encoder.classes_)
            self._is_loaded = True
            logger.info(f"Model B loaded successfully! Classes: {len(self._classes)}")
            return True
        except Exception as e:
            logger.error(f"Failed to load Model B: {e}")
            return False

    @property
    def is_ready(self) -> bool:
        return self._is_loaded or os.path.exists(MODEL_B_PATH)

    def get_metadata(self) -> Dict[str, Any]:
        """Returns metadata, supported features, districts, and soil types for UI dropdowns."""
        self.load_model()
        return {
            "model_name": "Grovia Crop Intelligence - Model B (Random Forest)",
            "accuracy": 98.37,
            "classes_count": len(self._classes),
            "classes": self._classes,
            "districts": list(KERALA_DISTRICT_PROFILES.keys()),
            "district_profiles": KERALA_DISTRICT_PROFILES,
            "soil_types": VALID_SOIL_TYPES,
            "seasons": [
                {"id": "kharif", "name": "Kharif / Virippu (വിരിപ്പ് - June to Sep)", "desc": "South-West Monsoon cropping season"},
                {"id": "rabi", "name": "Rabi / Mundakan (മുണ്ടകൻ - Oct to Dec)", "desc": "North-East Monsoon / Winter cropping season"},
                {"id": "zaid", "name": "Zaid / Puncha (പുഞ്ച - Jan to April)", "desc": "Summer irrigated cropping season"}
            ],
            "water_sources": [
                {"id": "rainfed", "name": "Rainfed (മഴാശ്രിതം - Monsoon dependent)"},
                {"id": "irrigated", "name": "Irrigated (നനവ് - Wells, Canals, Drip/Sprinkler)"}
            ]
        }

    def recommend(
        self,
        nitrogen: float,
        phosphorus: float,
        potassium: float,
        temperature: float,
        humidity: float,
        ph: float,
        soil_type: str = "laterite soil",
        season: str = "kharif",
        water_source: str = "rainfed",
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Executes Model B inference and returns top recommended crops with
        confidence scores, KAU cultivation package, and subsidy schemes.
        """
        if not self.load_model():
            raise RuntimeError("Model B is not available or failed to initialize.")

        # Normalize categorical inputs
        st = soil_type.strip().lower()
        if st not in VALID_SOIL_TYPES:
            st = "laterite soil"

        sn = season.strip().lower()
        if sn not in VALID_SEASONS:
            sn = "kharif"

        ws = water_source.strip().lower()
        if ws not in VALID_WATER_SOURCES:
            ws = "rainfed"

        # Build feature DataFrame expected by Pipeline
        input_df = pd.DataFrame([{
            "nitrogen": float(nitrogen),
            "phosphorus": float(phosphorus),
            "potassium": float(potassium),
            "temperature": float(temperature),
            "humidity": float(humidity),
            "ph": float(ph),
            "soil_type": st,
            "season": sn,
            "water_source": ws
        }])

        try:
            # Predict probabilities across all 57 classes
            probabilities = self._pipeline.predict_proba(input_df)[0]
            top_indices = np.argsort(probabilities)[::-1][:top_k]

            recommendations = []
            for rank, idx in enumerate(top_indices, 1):
                crop_raw_name = self._encoder.inverse_transform([idx])[0]
                prob = float(probabilities[idx])
                conf_pct = round(prob * 100, 1)

                crop_info = get_crop_info(crop_raw_name)

                recommendations.append({
                    "rank": rank,
                    "crop_name": crop_info["crop_name"],
                    "malayalam_name": crop_info["malayalam"],
                    "category": crop_info["category"],
                    "confidence_pct": conf_pct,
                    "season_kerala": crop_info["season_kerala"],
                    "duration_days": crop_info["duration_days"],
                    "kau_varieties": crop_info["kau_varieties"],
                    "cultivation_tips": crop_info["cultivation_tips"],
                    "schemes": crop_info["schemes"]
                })

            primary_crop = recommendations[0] if recommendations else None

            return {
                "status": "success",
                "model_used": "Model B (Random Forest - 57 Classes)",
                "input_parameters": {
                    "nitrogen": nitrogen,
                    "phosphorus": phosphorus,
                    "potassium": potassium,
                    "temperature": temperature,
                    "humidity": humidity,
                    "ph": ph,
                    "soil_type": st,
                    "season": sn,
                    "water_source": ws
                },
                "primary_recommendation": primary_crop,
                "recommendations": recommendations
            }
        except Exception as e:
            logger.error(f"Error during Model B inference: {e}")
            raise e


# Singleton instance
crop_recommender = CropRecommender()
