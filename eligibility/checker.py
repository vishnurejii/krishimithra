"""
Rule-Based & Semantic Farmer Eligibility Checker for KrishiMitra AI.
Matches farmer land size, crop types, district, income, and category
against all schemes using a single optimized batch query.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from eligibility.models import FarmerInputProfile, SchemeEligibilityMatch, FarmerEligibilityEvaluationResponse
from core.database import get_connection, parse_pg_array, parse_pg_bool
from core.logger import get_logger

logger = get_logger("krishimitra.eligibility.checker")

CROP_SYNONYMS = {
    "paddy": ["paddy", "rice", "nellu"],
    "pepper": ["pepper", "black pepper", "spices"],
    "coconut": ["coconut", "palm"],
    "cardamom": ["cardamom", "spices"],
    "banana": ["banana", "plantain", "fruits", "horticulture"],
    "vegetables": ["vegetables", "horticulture", "vegetable"],
    "dairy": ["dairy", "cattle", "livestock", "animal husbandry", "milk", "cow"],
}

def _safe_float(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None

class EligibilityChecker:
    def evaluate_farmer(self, profile: FarmerInputProfile) -> FarmerEligibilityEvaluationResponse:
        """
        Evaluates a farmer profile against all active schemes in the PostgreSQL database.
        Uses a single aggregated query to eliminate N+1 network latency.
        """
        logger.info(f"Evaluating eligibility for {profile.full_name} in {profile.district} (Land: {profile.total_land_acres} ac, Crops: {profile.primary_crops})")

        eligible_matches: List[SchemeEligibilityMatch] = []
        conditional_matches: List[SchemeEligibilityMatch] = []
        seen_scheme_ids: set = set()

        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT
                            s.id as scheme_id,
                            s.name as scheme_name,
                            s.classification,
                            s.level as government_level,
                            s.official_portal_url,
                            s.last_verified_at,
                            MIN(e.min_land_acres) as min_land_acres,
                            MAX(e.max_land_acres) as max_land_acres,
                            MAX(e.income_limit) as income_limit,
                            MAX(e.caste_category) as caste_category,
                            MAX(b.subsidy_percentage) as subsidy_percentage,
                            MAX(b.subsidy_amount) as subsidy_amount,
                            MAX(b.max_assistance_limit) as max_assistance_limit,
                            (SELECT title FROM scheme_documents WHERE scheme_id = s.id AND title IS NOT NULL ORDER BY id LIMIT 1) as doc_title,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT crop_name) FROM scheme_crops WHERE scheme_id = s.id), '{}') as crops,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT district_name) FROM scheme_districts WHERE scheme_id = s.id), '{}') as districts,
                            COALESCE((SELECT BOOL_OR(is_statewide) FROM scheme_districts WHERE scheme_id = s.id), FALSE) as has_statewide,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT document_name) FROM application_guidelines WHERE scheme_id = s.id), '{}') as guidelines,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT ft) FROM scheme_eligibility se, LATERAL unnest(se.eligible_farmer_types) ft WHERE se.scheme_id = s.id), '{}') as eligible_farmer_types,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT bc) FROM scheme_eligibility se, LATERAL unnest(se.beneficiary_categories) bc WHERE se.scheme_id = s.id), '{}') as beneficiary_categories
                        FROM schemes s
                        LEFT JOIN scheme_eligibility e ON s.id = e.scheme_id
                        LEFT JOIN scheme_benefits b ON s.id = b.scheme_id
                        WHERE s.is_active = TRUE OR s.status = 'ACTIVE'
                        GROUP BY s.id, s.name, s.classification, s.level, s.official_portal_url, s.last_verified_at
                        ORDER BY s.name ASC;
                        """
                    )
                    schemes = cur.fetchall()

                    for sch in schemes:
                        scheme_id = sch["scheme_id"]
                        if scheme_id in seen_scheme_ids:
                            continue
                        seen_scheme_ids.add(scheme_id)

                        crops = [c.lower() for c in parse_pg_array(sch.get("crops"))]
                        districts = [d.lower() for d in parse_pg_array(sch.get("districts"))]
                        is_statewide = parse_pg_bool(sch.get("has_statewide")) or len(districts) == 0
                        guidelines = parse_pg_array(sch.get("guidelines")) or ["Aadhaar Card", "Current Land Tax Receipt", "Bank Passbook Copy"]

                        is_eligible = True
                        matched_reasons = []
                        unmet_reasons = []

                        # 1. District Check
                        farmer_dist = profile.district.strip().lower()
                        if not is_statewide and not any(farmer_dist in d or "all" in d for d in districts):
                            is_eligible = False
                            unmet_reasons.append(f"Not notified for {profile.district}")
                        else:
                            matched_reasons.append(f"Notified for {profile.district} (Statewide)")

                        # 2. Crop Match (supports crop synonyms and general/all-crop schemes)
                        expanded_terms = set()
                        for fc in profile.primary_crops:
                            fc_l = fc.strip().lower()
                            expanded_terms.add(fc_l)
                            expanded_terms.update(CROP_SYNONYMS.get(fc_l, []))

                        crop_matched = (
                            len(crops) == 0
                            or any("all" in c or "general" in c or "horticulture" in c and "fruit" in expanded_terms for c in crops)
                            or any(term in c or c in term for term in expanded_terms for c in crops)
                        )
                        if crop_matched:
                            matched_reasons.append("Crop match confirmed")
                        else:
                            is_eligible = False
                            unmet_reasons.append(f"Eligible crops: {', '.join(crops)}")

                        # 3. Landholding Check
                        min_acres = _safe_float(sch.get("min_land_acres"))
                        max_acres = _safe_float(sch.get("max_land_acres"))
                        if min_acres is not None and profile.total_land_acres < min_acres:
                            is_eligible = False
                            unmet_reasons.append(f"Min land: {min_acres} ac (Have: {profile.total_land_acres} ac)")
                        if max_acres is not None and profile.total_land_acres > max_acres:
                            is_eligible = False
                            unmet_reasons.append(f"Max land ceiling: {max_acres} ac")
                        if (min_acres is None or profile.total_land_acres >= min_acres) and (max_acres is None or profile.total_land_acres <= max_acres):
                            matched_reasons.append(f"Land {profile.total_land_acres} acres within range")

                        # 4. Income Limit Check
                        inc_limit = _safe_float(sch.get("income_limit"))
                        if inc_limit is not None and profile.annual_income and profile.annual_income > inc_limit:
                            is_eligible = False
                            unmet_reasons.append(f"Income cap: Rs {inc_limit}")

                        # 5. Community / Caste Check
                        caste = sch.get("caste_category")
                        if caste and str(caste).strip().upper() not in ["ALL", "GENERAL", "ANY", ""]:
                            farmer_caste = (profile.caste_category or "General").strip().upper()
                            if farmer_caste != str(caste).strip().upper():
                                is_eligible = False
                                unmet_reasons.append(f"Restricted to {caste} community")

                        # Estimate benefit string
                        pct = _safe_float(sch.get("subsidy_percentage"))
                        amt = _safe_float(sch.get("subsidy_amount"))
                        cap = _safe_float(sch.get("max_assistance_limit"))
                        benefit_parts = []
                        if pct:
                            benefit_parts.append(f"{pct:g}% project cost subsidy")
                        if amt:
                            benefit_parts.append(f"Rs {amt:,.0f}")
                        if cap:
                            benefit_parts.append(f"[Max assistance Rs {cap:,.0f}]")
                        b_str = " ".join(benefit_parts) if benefit_parts else "Financial assistance as per department scale of finance"

                        match_obj = SchemeEligibilityMatch(
                            scheme_id=sch["scheme_id"],
                            scheme_name=sch["scheme_name"],
                            classification=sch["classification"] or "Government Scheme",
                            government_level=sch["government_level"] or "State",
                            is_eligible=is_eligible,
                            match_score=100 if is_eligible else 50,
                            matched_criteria=matched_reasons,
                            unmet_criteria=unmet_reasons,
                            estimated_benefit=b_str,
                            required_documents=guidelines,
                            official_application_portal=sch["official_portal_url"] or "https://aimsnew.kerala.gov.in/",
                            source_reference=sch["doc_title"] or "Government Order Guidelines",
                            last_verified=str(sch["last_verified_at"] or datetime.now(timezone.utc).strftime("%Y-%m-%d"))
                        )

                        if is_eligible:
                            eligible_matches.append(match_obj)
                        else:
                            conditional_matches.append(match_obj)

        except Exception as e:
            logger.error(f"Eligibility evaluation error: {e}")

        logger.info(f"Evaluation finished: {len(eligible_matches)} eligible, {len(conditional_matches)} conditional schemes.")
        return FarmerEligibilityEvaluationResponse(
            farmer_profile=profile,
            total_matched_schemes=len(eligible_matches),
            eligible_schemes=eligible_matches,
            conditional_schemes=conditional_matches[:5]
        )
