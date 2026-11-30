"""
Views and API Endpoints for KrishiMitra AI Web Platform.
Serves Farmer Portal, Admin Dashboard, and REST APIs.
"""

import json
from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.serializers.json import DjangoJSONEncoder
from registry.source_registry import SourceRegistry
from registry.coverage_matrix import SchemeCoverageMatrix
from crawler.discovery_engine import DiscoveryEngine
from eligibility.models import FarmerInputProfile
from eligibility.checker import EligibilityChecker
from rag.assistant import FarmerAssistant
from pest_detection.detector import PestDetector
from crop_recommendation import crop_recommender
from core.database import get_connection
from core.logger import get_logger

logger = get_logger("krishimitra.web.views")

# Global singletons
registry = SourceRegistry()
coverage_engine = SchemeCoverageMatrix(registry)
eligibility_checker = EligibilityChecker()
assistant = FarmerAssistant()
discovery_engine = DiscoveryEngine(registry)
pest_detector = PestDetector()

def farmer_portal_view(request):
    """Renders the mobile-first, accessible Farmer Portal."""
    return render(request, "farmer.html")

def pest_detection_view(request):
    """Renders the AI Crop Doctor & Pest Detection page."""
    return render(request, "pest_detection.html")

def crop_recommendation_view(request):
    """Renders the AI Crop Recommendation page powered by Model B."""
    return render(request, "crop_recommendation.html")
    """Renders the AI Pest & Crop Disease Diagnosis page (Crop Doctor)."""
    return render(request, "pest_detection.html")

def admin_dashboard_view(request):
    """Renders the comprehensive KrishiMitra Admin Dashboard."""
    return render(request, "admin.html")

def api_coverage_matrix(request):
    """Returns the live Scheme Coverage Matrix with optional agri_only filter."""
    agri_only = request.GET.get("agri_only", "false").lower() in ["true", "1"]
    matrix = coverage_engine.compute_matrix()
    if agri_only:
        matrix = [m for m in matrix if m.get("has_agriculture_schemes")]
    return JsonResponse({"status": "success", "total_departments": len(matrix), "matrix": matrix})

def _parse_pg_array(val):
    """Safely converts PostgreSQL array string or list into a clean Python list."""
    if not val:
        return []
    if isinstance(val, (list, tuple)):
        return [str(x).strip() for x in val if x]
    if isinstance(val, str):
        v = val.strip()
        if v.startswith("{") and v.endswith("}"):
            v = v[1:-1].strip()
        if not v:
            return []
        import csv
        import io
        try:
            reader = csv.reader(io.StringIO(v))
            return [x.strip() for x in next(reader) if x.strip()]
        except Exception:
            return [x.strip().strip('"') for x in v.split(",") if x.strip()]
    return [str(val)]

def api_schemes_list(request):
    """Returns searchable schemes with district and crop filters in a single efficient query."""
    crop = request.GET.get("crop", "").strip().lower()
    district = request.GET.get("district", "").strip().lower()
    status = request.GET.get("status", "").strip().upper()

    schemes = []
    seen_ids = set()
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        s.id, s.name, s.malayalam_name, s.classification, s.status, s.level,
                        s.official_portal_url, s.last_verified_at,
                        d.name as dept_name,
                        MAX(b.subsidy_percentage) as subsidy_percentage,
                        MAX(b.subsidy_amount) as subsidy_amount,
                        MAX(b.max_assistance_limit) as max_assistance_limit,
                        COALESCE(ARRAY_AGG(DISTINCT sc.crop_name) FILTER (WHERE sc.crop_name IS NOT NULL), '{}') as crops,
                        COALESCE(ARRAY_AGG(DISTINCT sd.district_name) FILTER (WHERE sd.district_name IS NOT NULL), '{}') as districts,
                        BOOL_OR(COALESCE(sd.is_statewide, FALSE)) as has_statewide,
                        COALESCE((SELECT ARRAY_AGG(DISTINCT document_name) FROM application_guidelines WHERE scheme_id = s.id), '{}') as required_documents
                    FROM schemes s
                    LEFT JOIN government_departments d ON s.department_id = d.id
                    LEFT JOIN scheme_benefits b ON s.id = b.scheme_id
                    LEFT JOIN scheme_crops sc ON s.id = sc.scheme_id
                    LEFT JOIN scheme_districts sd ON s.id = sd.scheme_id
                    GROUP BY s.id, s.name, s.malayalam_name, s.classification, s.status, s.level,
                             s.official_portal_url, s.last_verified_at, d.name, s.created_at
                    ORDER BY s.created_at DESC;
                    """
                )
                rows = cur.fetchall()

                for r in rows:
                    if r["id"] in seen_ids:
                        continue
                    seen_ids.add(r["id"])

                    crops = _parse_pg_array(r.get("crops"))
                    districts = [d.lower() for d in _parse_pg_array(r.get("districts"))]
                    is_statewide = r.get("has_statewide") or len(districts) == 0

                    if crop and not any(crop in c.lower() for c in crops):
                        continue
                    if district and not is_statewide and district not in districts and not any("all" in d for d in districts):
                        continue
                    if status and r.get("status") != status:
                        continue

                    b_str = "Scale of finance"
                    if r.get("subsidy_percentage"):
                        b_str = f"{r['subsidy_percentage']}% subsidy"
                    elif r.get("subsidy_amount"):
                        b_str = f"Rs {r['subsidy_amount']}"
                    if r.get("max_assistance_limit"):
                        b_str += f" (Max Rs {r['max_assistance_limit']})"

                    docs = _parse_pg_array(r.get("required_documents"))
                    if not docs:
                        docs = ["Aadhaar Card", "Current Land Tax Receipt", "Bank Passbook Copy"]

                    schemes.append({
                        "id": r["id"],
                        "name": r["name"],
                        "malayalam_name": r["malayalam_name"],
                        "department": r["dept_name"],
                        "classification": r["classification"],
                        "status": r["status"],
                        "level": r["level"],
                        "benefits_summary": b_str,
                        "portal_url": r["official_portal_url"],
                        "crops": crops,
                        "required_documents": docs,
                        "last_verified": str(r["last_verified_at"] or "")
                    })
    except Exception as e:
        logger.error(f"Error fetching schemes list: {e}")

    return JsonResponse({"status": "success", "count": len(schemes), "schemes": schemes})

def api_scheme_detail(request, scheme_id):
    """Returns complete details of a single scheme."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT s.*, d.name as dept_name FROM schemes s LEFT JOIN government_departments d ON s.department_id = d.id WHERE s.id = %s;", (scheme_id,))
                scheme = cur.fetchone()
                if not scheme:
                    return JsonResponse({"status": "error", "message": "Scheme not found"}, status=404)

                cur.execute("SELECT * FROM scheme_benefits WHERE scheme_id = %s;", (scheme_id,))
                benefits = cur.fetchall()
                cur.execute("SELECT * FROM scheme_eligibility WHERE scheme_id = %s;", (scheme_id,))
                eligibility = cur.fetchall()
                cur.execute("SELECT crop_name FROM scheme_crops WHERE scheme_id = %s;", (scheme_id,))
                crops = [c["crop_name"] for c in cur.fetchall()]
                cur.execute("SELECT district_name FROM scheme_districts WHERE scheme_id = %s;", (scheme_id,))
                districts = [d["district_name"] for d in cur.fetchall()]
                cur.execute("SELECT document_name, is_mandatory FROM application_guidelines WHERE scheme_id = %s;", (scheme_id,))
                guidelines = cur.fetchall()

                return JsonResponse({
                    "status": "success",
                    "scheme": dict(scheme),
                    "benefits": [dict(b) for b in benefits],
                    "eligibility": [dict(e) for e in eligibility],
                    "crops": crops,
                    "districts": districts,
                    "documents_checklist": [dict(g) for g in guidelines]
                }, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

@csrf_exempt
def api_evaluate_eligibility(request):
    """Evaluates farmer input profile against all schemes."""
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
        profile = FarmerInputProfile(
            full_name=data.get("full_name", "Kerala Farmer"),
            district=data.get("district", "Palakkad"),
            farmer_type=data.get("farmer_type", "Small Farmer"),
            total_land_acres=float(data.get("total_land_acres", 1.5)),
            primary_crops=data.get("primary_crops", ["Paddy"]),
            annual_income=float(data.get("annual_income", 150000.0)),
            irrigation_type=data.get("irrigation_type", "Rainfed"),
            caste_category=data.get("caste_category", "General")
        )
        result = eligibility_checker.evaluate_farmer(profile)
        return JsonResponse({"status": "success", "result": result.model_dump()})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)

@csrf_exempt
def api_chat_ask(request):
    """Handles questions submitted to the RAG AI Farmer Assistant with multi-turn history."""
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
        query = data.get("query", "").strip()
        language = data.get("language", "en")
        history = data.get("history", [])
        if not query:
            return JsonResponse({"status": "error", "message": "Query cannot be empty"}, status=400)

        res = assistant.answer_question(query, language=language, history=history)
        return JsonResponse({"status": "success", "response": res})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

def api_admin_metrics(request):
    """Returns overview KPI metrics for the Admin Dashboard."""
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT count(*) as total FROM scheme_documents;")
                total_docs = cur.fetchone()["total"]
                cur.execute("SELECT count(*) as total FROM scheme_documents WHERE processing_status = 'PROCESSED';")
                processed_docs = cur.fetchone()["total"]
                cur.execute("SELECT count(*) as total FROM schemes;")
                total_schemes = cur.fetchone()["total"]
                cur.execute("SELECT count(*) as total FROM schemes WHERE status = 'ACTIVE' OR is_active = TRUE;")
                active_schemes = cur.fetchone()["total"]
                cur.execute("SELECT count(*) as total FROM schemes WHERE status = 'VERIFICATION_PENDING';")
                pending_verification = cur.fetchone()["total"]
                cur.execute("SELECT count(*) as total FROM schemes WHERE status = 'EXPIRED';")
                expired_schemes = cur.fetchone()["total"]

                # Recent documents (Top 50 discovered circulars and guidelines)
                cur.execute("SELECT title, original_url, doc_type, processing_status, created_at FROM scheme_documents ORDER BY created_at DESC LIMIT 50;")
                recent_docs = [dict(r) for r in cur.fetchall()]

                return JsonResponse({
                    "status": "success",
                    "metrics": {
                        "total_documents": total_docs,
                        "processed_documents": processed_docs,
                        "total_schemes": total_schemes,
                        "active_schemes": active_schemes,
                        "pending_verification": pending_verification,
                        "expired_schemes": expired_schemes
                    },
                    "recent_documents": recent_docs
                }, encoder=DjangoJSONEncoder)
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

@csrf_exempt
def api_admin_verify_scheme(request, scheme_id):
    """Admin endpoint to approve, reject, or update scheme status."""
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
        action = data.get("action", "APPROVE").upper() # APPROVE, REJECT, MARK_INACTIVE

        new_status = "ACTIVE" if action == "APPROVE" else ("REJECTED" if action == "REJECT" else "EXPIRED")
        is_active = (new_status == "ACTIVE")

        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE schemes
                    SET status = %s, is_active = %s, last_verified_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s;
                    """,
                    (new_status, is_active, scheme_id)
                )
                cur.execute(
                    """
                    INSERT INTO verification_history (scheme_id, verified_by, action, new_status, reason)
                    VALUES (%s, 'Admin-Manual', %s, %s, %s);
                    """,
                    (scheme_id, action, new_status, data.get("reason", "Admin verification review"))
                )
            conn.commit()

        return JsonResponse({"status": "success", "message": f"Scheme {scheme_id} updated to {new_status}"})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

@csrf_exempt
def api_admin_trigger_crawl(request):
    """Triggers manual crawler for a chosen department."""
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
        dept_id = data.get("department_id", "KL_AGRI_DEPT")
        discovered = discovery_engine.run_department_crawl(dept_id)
        return JsonResponse({"status": "success", "department_id": dept_id, "discovered_count": len(discovered)})
    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

@csrf_exempt
def api_pest_detect(request):
    """Diagnoses pest and crop disease from uploaded photo."""
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=405)

    image_file = request.FILES.get("image")
    if not image_file:
        return JsonResponse({"status": "error", "message": "No image uploaded. Please upload a clear photo of the infected crop or pest."}, status=400)

    try:
        image_bytes = image_file.read()
        filename = image_file.name or "crop_image.jpg"
        result = pest_detector.predict(image_bytes, filename=filename)
        return JsonResponse(result)
    except Exception as e:
        logger.error(f"Error during pest detection: {e}")
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

def api_pest_model_status(request):
    """Returns current status of custom user model weights."""
    model_file = pest_detector._discover_model_file()
    return JsonResponse({
        "status": "success",
        "has_custom_model": model_file is not None,
        "model_file_name": model_file.name if model_file else None,
        "model_type": pest_detector.model_type,
        "models_dir": str(pest_detector.model_path.parent if pest_detector.model_path else "models")
    })

@csrf_exempt
def api_crop_recommend(request):
    """Executes Crop Recommendation Model B inference."""
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=405)
    try:
        data = json.loads(request.body)
        nitrogen = float(data.get("nitrogen", 80.0))
        phosphorus = float(data.get("phosphorus", 45.0))
        potassium = float(data.get("potassium", 50.0))
        temperature = float(data.get("temperature", 28.0))
        humidity = float(data.get("humidity", 75.0))
        ph = float(data.get("ph", 6.5))
        soil_type = str(data.get("soil_type", "laterite soil"))
        season = str(data.get("season", "kharif"))
        water_source = str(data.get("water_source", "rainfed"))
        top_k = int(data.get("top_k", 5))

        result = crop_recommender.recommend(
            nitrogen=nitrogen,
            phosphorus=phosphorus,
            potassium=potassium,
            temperature=temperature,
            humidity=humidity,
            ph=ph,
            soil_type=soil_type,
            season=season,
            water_source=water_source,
            top_k=top_k
        )
        return JsonResponse(result)
    except Exception as e:
        logger.error(f"Crop recommendation error: {e}")
        return JsonResponse({"status": "error", "message": str(e)}, status=500)

def api_crop_metadata(request):
    """Returns Model B metadata, district presets, and valid feature categories."""
    try:
        meta = crop_recommender.get_metadata()
        return JsonResponse({"status": "success", "metadata": meta})
    except Exception as e:
        logger.error(f"Crop metadata error: {e}")
        return JsonResponse({"status": "error", "message": str(e)}, status=500)
