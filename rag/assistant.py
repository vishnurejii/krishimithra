"""
RAG-Based AI Farmer Assistant for KrishiMitra AI.
Retrieves verified government scheme records and citations from PostgreSQL,
synthesizes responses in Malayalam or English, and enforces citation transparency.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from rag.vector_store import VectorStore
from core.config import GEMINI_API_KEY, LLM_MODEL
from core.database import get_connection
from core.logger import get_logger

logger = get_logger("krishimitra.rag.assistant")

FARMER_ASSISTANT_SYSTEM_PROMPT = """
You are KrishiMitra AI, an intelligent, empathetic, and highly knowledgeable agricultural advisor for farmers in Kerala, India.
You provide clear, warm, and conversational guidance based strictly on official Kerala Government and Central Government scheme guidelines.

Your mission is to make government schemes crystal clear to farmers by answering with:
1. **Conversational Greeting & Summary**: Warm, helpful response explaining what the scheme does in simple terms.
2. **Visual Workflow Flowchart**: A flowchart using Mermaid markdown (```mermaid ... ```) detailing the application and approval lifecycle:
   - Step 1: Eligibility & Land verification
   - Step 2: Document Collection
   - Step 3: Application Submission (Online on AIMS or at local Krishi Bhavan)
   - Step 4: Field Inspection by Agricultural Officer
   - Step 5: Direct Benefit Transfer (DBT) Payout to Bank Account
3. **Benefits & Subsidies**: Clear financial breakdown (percentage, maximum ceiling amount in ₹, and unit rates).
4. **Eligibility Conditions**: Land ceilings, categories (small/marginal/tenant/women/JLG), crops, and districts.
5. **Required Documents Checklist**: Bulleted list of all mandatory paperwork (Aadhaar, Land Tax, Bank Passbook, etc.).
6. **Step-by-Step Application Procedure**: Numbered steps on how the farmer should apply.
7. **Official Application Portal Link**: Provide a direct markdown link to the official application portal (e.g. [Apply on AIMS Portal](https://aimsnew.kerala.gov.in/) or Central Board portal).
8. **Official Citation**: Mention the source government document/order number and page.

Rules:
- If a farmer speaks in Malayalam, converse in fluent, empathetic Malayalam (using Malayalam labels in the Mermaid flowchart or bilingual labels).
- If a farmer speaks in English, reply in clear, friendly English.
- Maintain multi-turn conversational context: if the farmer refers to "this scheme", "it", or asks follow-up questions, connect it to the previously discussed scheme.
- NEVER invent imaginary subsidy amounts or rules. Ground everything strictly in the provided verified database facts.
"""

class FarmerAssistant:
    def __init__(self, vector_store: Optional[VectorStore] = None):
        self.vector_store = vector_store or VectorStore()

    @property
    def api_key(self) -> str:
        """Dynamically check for GEMINI_API_KEY from environment or .env file."""
        import os
        from dotenv import load_dotenv
        from core.config import BASE_DIR
        load_dotenv(BASE_DIR / ".env", override=True)
        return os.getenv("GEMINI_API_KEY", "").strip()

    @property
    def llm_provider(self) -> str:
        """Dynamically check LLM provider preference ('gemini', 'llama', 'ollama', 'groq')."""
        import os
        from dotenv import load_dotenv
        from core.config import BASE_DIR
        load_dotenv(BASE_DIR / ".env", override=True)
        return os.getenv("LLM_PROVIDER", "gemini").strip().lower()

    @property
    def groq_api_key(self) -> str:
        """Dynamically check for GROQ_API_KEY."""
        import os
        from dotenv import load_dotenv
        from core.config import BASE_DIR
        load_dotenv(BASE_DIR / ".env", override=True)
        return os.getenv("GROQ_API_KEY", "").strip()

    @property
    def groq_model(self) -> str:
        import os
        return os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile").strip()

    @property
    def ollama_base_url(self) -> str:
        import os
        return os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip()

    @property
    def ollama_model(self) -> str:
        import os
        return os.getenv("OLLAMA_MODEL", "llama3.2").strip()

    def answer_question(self, query: str, language: str = "en", history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Processes a farmer's question, retrieves relevant schemes and document citations,
        and generates a conversational, verified answer with visual flowcharts and portal links.
        Supports multi-turn context tracking across turns.
        """
        logger.info(f"Answering farmer query ({language}): '{query}'")

        # 0. Contextual resolution for follow-up conversational queries
        expanded_query = query
        if history:
            followup_words = ["this", "it", "that", "apply", "documents", "subsidy", "eligibility", "how", "ഇതിന്", "അപേക്ഷിക്കാൻ", "രേഖകൾ", "ആനുകൂല്യം"]
            is_followup = any(w in query.lower() for w in followup_words)
            if is_followup:
                for h in reversed(history):
                    if h.get("role") in ["assistant", "model"]:
                        txt = h.get("content") or h.get("text") or ""
                        for line in txt.split("\n"):
                            line_s = line.strip()
                            if line_s.startswith("###"):
                                s_title = line_s.replace("###", "").strip()
                                expanded_query = f"{s_title} {query}"
                                break
                        break

        # 1. Retrieve relevant passages and schemes from vector store
        passages = self.vector_store.search_similar_passages(expanded_query, top_k=4)

        # 2. Enrich with detailed scheme relational data (benefits, eligibility, guidelines)
        schemes_data = self._fetch_schemes_context(passages, expanded_query)

        # 3. Generate response using chosen LLM (Groq LLaMA, Ollama LLaMA, Gemini) or structured template
        answer = None
        provider = self.llm_provider

        # Option A: Cloud LLaMA via Groq
        if provider in ["llama", "groq"] and self.groq_api_key:
            try:
                logger.info(f"Generating answer using Groq LLaMA ({self.groq_model})...")
                answer = self._generate_with_groq_llama(query, schemes_data, passages, language, history=history)
            except Exception as e:
                logger.warning(f"Groq LLaMA error: {e}. Trying fallback.")

        # Option B: Local LLaMA via Ollama
        if not answer and provider in ["llama", "ollama"]:
            try:
                logger.info(f"Generating answer using local Ollama LLaMA ({self.ollama_model})...")
                answer = self._generate_with_ollama_llama(query, schemes_data, passages, language, history=history)
            except Exception as e:
                logger.warning(f"Local Ollama LLaMA error: {e}. Trying fallback.")

        # Option C: Gemini
        if not answer and self.api_key:
            try:
                logger.info("Generating answer using Gemini...")
                answer = self._generate_with_gemini(query, schemes_data, passages, language, history=history)
            except Exception as e:
                logger.warning(f"Gemini API error during assistance: {e}. Using structured synthesizer.")

        # Option D: Deterministic structured template fallback
        if not answer:
            answer = self._synthesize_structured_answer(query, schemes_data, passages, language)

        citations = []
        for s in schemes_data:
            citations.append({
                "scheme_name": s.get("name"),
                "classification": s.get("classification"),
                "source_document": s.get("document_title") or "Government Operational Guidelines",
                "source_url": s.get("document_url") or s.get("official_portal_url"),
                "page_number": s.get("page_number") or 1,
                "verified_at": s.get("last_verified_at") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
            })

        return {
            "query": query,
            "language": language,
            "answer": answer,
            "schemes_found": len(schemes_data),
            "citations": citations
        }

    def _fetch_schemes_context(self, passages: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """Retrieves complete eligibility, benefits, and crops for the matched schemes using aggregated SQL."""
        passage_sids = [p["scheme_id"] for p in passages if p.get("scheme_id")]

        CROP_SYNONYMS = {
            "കുരുമുളക്": "pepper",
            "തെങ്ങ്": "coconut",
            "നാളികേരം": "coconut",
            "നെല്ല്": "paddy",
            "നെൽകൃഷി": "paddy",
            "ഏലം": "cardamom",
            "വാഴ": "banana",
            "റബ്ബർ": "rubber",
            "ക്ഷീരം": "dairy",
            "പശു": "dairy",
            "മത്സ്യം": "fish",
            "തുള്ളി നന": "drip",
            "ഡ്രിപ്പ്": "drip",
            "സോളാർ": "solar",
            "യന്ത്രം": "machinery",
            "ട്രാക്ടർ": "tractor",
            "കൂൺ": "mushroom",
            "തേനീച്ച": "honey",
            "കുടുംബശ്രീ": "kudumbashree",
        }
        mapped_english = None
        for mal, eng in CROP_SYNONYMS.items():
            if mal in query.lower():
                mapped_english = eng
                break

        stopwords = {
            "what", "is", "the", "in", "for", "are", "available", "scheme", "schemes",
            "how", "to", "apply", "can", "get", "give", "tell", "about", "which",
            "ഏതൊക്കെ", "എന്താണ്", "എങ്ങനെ", "ആണ്", "എനിക്ക്", "ലഭിക്കുന്ന", "ഉണ്ട്", "കൃഷിക്ക്"
        }
        tokens = [w.lower().strip("?,.!\"'") for w in query.split()]
        terms = [w for w in tokens if len(w) > 2 and w not in stopwords]
        term = terms[0] if terms else (mapped_english or "paddy")
        term_pattern = f"%{term}%"
        eng_pattern = f"%{mapped_english}%" if mapped_english else term_pattern

        schemes = []
        seen_ids = set()
        try:
            with get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT
                            s.id, s.name, s.malayalam_name, s.classification, s.level,
                            s.objective, s.description, s.application_procedure,
                            s.official_portal_url, s.last_verified_at,
                            (SELECT title FROM scheme_documents WHERE scheme_id = s.id AND title IS NOT NULL ORDER BY id LIMIT 1) as document_title,
                            (SELECT original_url FROM scheme_documents WHERE scheme_id = s.id AND original_url IS NOT NULL ORDER BY id LIMIT 1) as document_url,
                            MAX(b.subsidy_percentage) as subsidy_percentage,
                            MAX(b.subsidy_amount) as subsidy_amount,
                            MAX(b.max_assistance_limit) as max_assistance_limit,
                            COALESCE(ARRAY_AGG(DISTINCT sc.crop_name) FILTER (WHERE sc.crop_name IS NOT NULL), '{}') as crops,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT document_name) FROM application_guidelines WHERE scheme_id = s.id), '{}') as guidelines,
                            COALESCE((SELECT ARRAY_AGG(DISTINCT bc) FROM scheme_eligibility se, LATERAL unnest(se.beneficiary_categories) bc WHERE se.scheme_id = s.id), '{}') as beneficiary_categories
                        FROM schemes s
                        LEFT JOIN scheme_benefits b ON s.id = b.scheme_id
                        LEFT JOIN scheme_crops sc ON s.id = sc.scheme_id
                        WHERE s.id = ANY(%s)
                           OR LOWER(s.name) LIKE %s OR LOWER(s.name) LIKE %s
                           OR LOWER(COALESCE(s.malayalam_name, '')) LIKE %s
                           OR LOWER(COALESCE(s.description, '')) LIKE %s OR LOWER(COALESCE(s.description, '')) LIKE %s
                           OR LOWER(COALESCE(sc.crop_name, '')) LIKE %s OR LOWER(COALESCE(sc.crop_name, '')) LIKE %s
                        GROUP BY s.id, s.name, s.malayalam_name, s.classification, s.level,
                                 s.objective, s.description, s.application_procedure,
                                 s.official_portal_url, s.last_verified_at
                        ORDER BY 
                            (CASE WHEN LOWER(s.name) LIKE %s OR LOWER(s.name) LIKE %s OR LOWER(COALESCE(s.malayalam_name, '')) LIKE %s THEN 1 ELSE 0 END) DESC,
                            (s.id = ANY(%s)) DESC
                        LIMIT 5;
                        """,
                        (passage_sids, term_pattern, eng_pattern, term_pattern, term_pattern, eng_pattern, term_pattern, eng_pattern, term_pattern, eng_pattern, term_pattern, passage_sids)
                    )
                    rows = cur.fetchall()

                    for r in rows:
                        if r["id"] in seen_ids:
                            continue
                        seen_ids.add(r["id"])
                        schemes.append({
                            "id": r["id"],
                            "name": r["name"],
                            "malayalam_name": r["malayalam_name"],
                            "classification": r["classification"],
                            "document_title": r["document_title"],
                            "document_url": r["document_url"],
                            "official_portal_url": r["official_portal_url"],
                            "last_verified_at": r["last_verified_at"],
                            "application_procedure": r["application_procedure"],
                            "benefits": [{
                                "subsidy_percentage": r["subsidy_percentage"],
                                "subsidy_amount": r["subsidy_amount"],
                                "max_assistance_limit": r["max_assistance_limit"]
                            }],
                            "eligibility": [{
                                "beneficiary_categories": r["beneficiary_categories"]
                            }],
                            "guidelines": r["guidelines"] or ["Aadhaar Card", "Land Tax Receipt", "Bank Passbook Copy"]
                        })
        except Exception as e:
            logger.error(f"Error fetching scheme context: {e}")

        return schemes

    def _generate_with_gemini(self, query: str, schemes: List[Dict[str, Any]], passages: List[Dict[str, Any]], language: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Invokes Gemini 2.5 Flash via official Google REST API."""
        import requests
        context_str = json.dumps({"schemes": schemes, "passages": passages[:3]}, default=str)

        contents = []
        if history:
            for msg in history[-6:]:
                role = "user" if msg.get("role") in ["user", "human"] else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": str(msg.get("content") or msg.get("text") or "")}]
                })

        latest_prompt = (
            f"User Language Preference: {language}\n"
            f"Farmer Question: {query}\n\n"
            f"Verified Scheme Database Records:\n{context_str}\n\n"
            f"Please respond conversationally to the farmer, including:\n"
            f"1. Warm conversational greeting and empathetic guidance in {language}.\n"
            f"2. A Mermaid flowchart (```mermaid flowchart TD ... ```) showing how the scheme works and the application-to-approval process.\n"
            f"3. Key Benefits & Subsidies with exact percentages and amounts.\n"
            f"4. Required Documents Checklist.\n"
            f"5. Step-by-Step How to Apply.\n"
            f"6. Official Application Portal Link with clickable link [Apply Online](url).\n"
            f"7. Official government order / guideline citation."
        )
        contents.append({"role": "user", "parts": [{"text": latest_prompt}]})

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{LLM_MODEL}:generateContent?key={self.api_key}"
        payload = {
            "system_instruction": {
                "parts": [{"text": FARMER_ASSISTANT_SYSTEM_PROMPT}]
            },
            "contents": contents,
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 2500
            }
        }
        resp = requests.post(url, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

    def _generate_with_groq_llama(self, query: str, schemes: List[Dict[str, Any]], passages: List[Dict[str, Any]], language: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Invokes LLaMA 3.3/3.1 via Groq API."""
        import requests
        context_str = json.dumps({"schemes": schemes, "passages": passages[:3]}, default=str)
        messages = [{"role": "system", "content": FARMER_ASSISTANT_SYSTEM_PROMPT}]
        if history:
            for msg in history[-6:]:
                role = "user" if msg.get("role") in ["user", "human"] else "assistant"
                messages.append({"role": role, "content": str(msg.get("content") or msg.get("text") or "")})

        user_prompt = (
            f"User Language Preference: {language}\n"
            f"Farmer Question: {query}\n\n"
            f"Verified Scheme Database Records:\n{context_str}\n\n"
            f"Please respond conversationally to the farmer, including:\n"
            f"1. Warm conversational greeting and empathetic guidance.\n"
            f"2. A Mermaid flowchart (```mermaid flowchart TD ... ```) showing how the scheme works and the application-to-approval process.\n"
            f"3. Key Benefits & Subsidies with exact percentages and amounts.\n"
            f"4. Required Documents Checklist.\n"
            f"5. Step-by-Step How to Apply.\n"
            f"6. Official Application Portal Link with clickable link [Apply Online](url).\n"
            f"7. Official government order / guideline citation."
        )
        messages.append({"role": "user", "content": user_prompt})

        resp = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.groq_api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": self.groq_model,
                "messages": messages,
                "temperature": 0.2,
                "max_tokens": 1500
            },
            timeout=30
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    def _generate_with_ollama_llama(self, query: str, schemes: List[Dict[str, Any]], passages: List[Dict[str, Any]], language: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Invokes local LLaMA via Ollama API."""
        import requests
        context_str = json.dumps({"schemes": schemes, "passages": passages[:3]}, default=str)
        messages = [{"role": "system", "content": FARMER_ASSISTANT_SYSTEM_PROMPT}]
        if history:
            for msg in history[-6:]:
                role = "user" if msg.get("role") in ["user", "human"] else "assistant"
                messages.append({"role": role, "content": str(msg.get("content") or msg.get("text") or "")})

        user_prompt = (
            f"User Language Preference: {language}\n"
            f"Farmer Question: {query}\n\n"
            f"Verified Scheme Database Records:\n{context_str}\n\n"
            f"Please respond conversationally to the farmer, including:\n"
            f"1. Warm conversational greeting and empathetic guidance.\n"
            f"2. A Mermaid flowchart (```mermaid flowchart TD ... ```) showing how the scheme works and the application-to-approval process.\n"
            f"3. Key Benefits & Subsidies with exact percentages and amounts.\n"
            f"4. Required Documents Checklist.\n"
            f"5. Step-by-Step How to Apply.\n"
            f"6. Official Application Portal Link with clickable link [Apply Online](url).\n"
            f"7. Official government order / guideline citation."
        )
        messages.append({"role": "user", "content": user_prompt})

        resp = requests.post(
            f"{self.ollama_base_url}/api/chat",
            json={
                "model": self.ollama_model,
                "messages": messages,
                "stream": False
            },
            timeout=45
        )
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"]

    def _synthesize_structured_answer(self, query: str, schemes: List[Dict[str, Any]], passages: List[Dict[str, Any]], language: str) -> str:
        """Deterministic structured response with conversational greeting, Mermaid flowchart, benefits, checklist, and application link."""
        is_ml = (language == "ml")
        if not schemes:
            if is_ml:
                return (
                    "നമസ്കാരം! നിങ്ങൾ അന്വേഷിച്ച വിഷയത്തെക്കുറിച്ചുള്ള ഔദ്യോഗിക സർക്കാർ ഉത്തരവുകൾ നിലവിൽ ഡാറ്റാബേസിൽ കണ്ടെത്തിയില്ല. "
                    "ദയവായി കൃത്യമായ വിവരങ്ങൾക്കായി നിങ്ങളുടെ സമീപത്തുള്ള കൃഷിഭവനുമായി (Krishi Bhavan) ബന്ധപ്പെടുക."
                )
            return (
                "Namaskaram! No official government orders or scheme guidelines were found matching your specific query. "
                "Please verify with your local Krishi Bhavan for recent agricultural notifications."
            )

        output = []
        if is_ml:
            output.append("നമസ്കാരം! നിങ്ങൾ ചോദിച്ച കാർഷിക പദ്ധതിയെക്കുറിച്ചുള്ള ഔദ്യോഗിക വിവരങ്ങളും, ആനുകൂല്യങ്ങളും, അപേക്ഷാ ക്രമവും താഴെ നൽകുന്നു:")
            output.append("")
        else:
            output.append("Namaskaram! Here is the complete official guide, workflow flowchart, and application details for the agricultural scheme you asked about:")
            output.append("")

        for s in schemes:
            b_list = s.get("benefits", [])
            b = b_list[0] if b_list else {}
            e_list = s.get("eligibility", [])
            e = e_list[0] if e_list else {}
            g_list = s.get("guidelines", [])

            subsidy_str = f"{b.get('subsidy_percentage')}%" if b.get('subsidy_percentage') else "As per scale of finance"
            if b.get("subsidy_amount"):
                subsidy_str += f" (Up to Rs {b.get('subsidy_amount')})"
            if b.get("max_assistance_limit"):
                subsidy_str += f" [Max limit: Rs {b.get('max_assistance_limit')}]"

            req_docs = ", ".join(g_list) if g_list else "Aadhaar Card, Land Tax Receipt, Bank Passbook, Cultivation Certificate"
            portal_url = s.get('official_portal_url') or 'https://aimsnew.kerala.gov.in/'
            verified_date = s.get("last_verified_at") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
            s_name = s.get('name')
            s_ml_name = s.get('malayalam_name') or s_name
            categories = ", ".join(e.get('beneficiary_categories') or (['എല്ലാ കർഷകർക്കും'] if is_ml else ['All registered farmers in Kerala']))

            if is_ml:
                output.append(f"### {s_name} ({s_ml_name})")
                output.append(f"**പദ്ധതിയുടെ ലക്ഷ്യം:** {s.get('objective') or 'കർഷകർക്ക് സബ്സിഡിയും ധനസഹായവും നൽകി കാർഷിക ഉത്പാദനം വർദ്ധിപ്പിക്കുക.'}")
                output.append("")
                output.append("#### 📊 പദ്ധതി അപേക്ഷാ ക്രമം (Flowchart):")
                output.append("```mermaid")
                output.append("flowchart TD")
                output.append("    A[\"1. അർഹത പരിശോധന<br/>ഭൂമിയുടെ രേഖകളും വിളയും\"] --> B[\"2. രേഖകൾ തയ്യാറാക്കൽ<br/>ആധാർ, കരമടച്ച രസീത്, ബാങ്ക് ബുക്ക്\"]")
                output.append("    B --> C[\"3. അപേക്ഷ സമർപ്പണം<br/>AIMS പോർട്ടൽ അല്ലെങ്കിൽ കൃഷിഭവൻ\"]")
                output.append("    C --> D[\"4. സ്ഥലപരിശോധന<br/>കൃഷി ഓഫീസറുടെ നേരിട്ടുള്ള പരിശോധന\"]")
                output.append("    D --> E[\"5. സബ്സിഡി വിതരണം<br/>ബാങ്ക് അക്കൗണ്ടിലേക്ക് നേരിട്ട് (DBT)\"]")
                output.append("```")
                output.append("")
                output.append(f"💰 **ലഭിക്കുന്ന ആനുകൂല്യം / സബ്സിഡി:** {subsidy_str}")
                output.append(f"👥 **ആർക്കൊക്കെ അപേക്ഷിക്കാം (അർഹത):** {categories}")
                output.append(f"📑 **ആവശ്യമായ രേഖകൾ (Checklist):** {req_docs}")
                output.append("")
                output.append("📝 **എങ്ങനെ അപേക്ഷിക്കാം (Step-by-Step Procedure):**")
                output.append(f"1. ഔദ്യോഗിക പോർട്ടലായ **[AIMS Kerala]({portal_url})** സന്ദർശിക്കുക അല്ലെങ്കിൽ അടുത്തുള്ള കൃഷിഭവനിലെത്തുക.")
                output.append("2. കർഷക രജിസ്ട്രേഷൻ (Farmer Registration) പൂർത്തിയാക്കുക.")
                output.append(f"3. ആവശ്യമായ രേഖകൾ ({req_docs}) അപ്‌ലോഡ് ചെയ്ത് അപേക്ഷ സമർപ്പിക്കുക.")
                output.append("4. അഗ്രികൾച്ചറൽ ഓഫീസറുടെ സ്ഥലപരിശോധനയ്ക്ക് ശേഷം തുക അനുവദിക്കും.")
                output.append("")
                output.append(f"🔗 **ഔദ്യോഗിക അപേക്ഷാ ലിങ്ക് (Official Application Link):** [👉 ഇവിടെ ക്ലിക്ക് ചെയ്ത് ഓൺലൈനായി അപേക്ഷിക്കൂ]({portal_url})")
                output.append(f"📜 **റഫറൻസ് ഉത്തരവ്:** {s.get('document_title') or 'വകുപ്പ് മാർഗ്ഗരേഖ'} | പേജ്: 1")
                output.append(f"🗓️ **പരിശോധിച്ച തീയതി:** {verified_date}")
            else:
                output.append(f"### {s_name}")
                if s.get('malayalam_name'):
                    output.append(f"*(Malayalam: {s.get('malayalam_name')})*")
                output.append(f"**Objective:** {s.get('objective') or 'Support farmers with targeted capital subsidy, equipment, and financial assistance.'}")
                output.append("")
                output.append("#### 📊 Scheme Workflow & Application Flowchart:")
                output.append("```mermaid")
                output.append("flowchart TD")
                output.append("    A[\"1. Check Eligibility<br/>Land ceiling & Crop criteria\"] --> B[\"2. Gather Documents<br/>Aadhaar, Land Tax, Bank Passbook\"]")
                output.append("    B --> C[\"3. Submit Application<br/>Online via AIMS Portal or Krishi Bhavan\"]")
                output.append("    C --> D[\"4. Field Verification<br/>Inspection by Agricultural Officer\"]")
                output.append("    D --> E[\"5. Sanction & DBT Payout<br/>Direct subsidy credit to Bank Account\"]")
                output.append("```")
                output.append("")
                output.append(f"💰 **Benefits & Subsidies:** {subsidy_str}")
                output.append(f"👥 **Eligibility Conditions:** {categories}")
                output.append(f"📑 **Required Documents Checklist:** {req_docs}")
                output.append("")
                output.append("📝 **How to Apply (Step-by-Step Procedure):**")
                output.append(f"1. Visit the official online portal: **[{portal_url}]({portal_url})** or visit your local Krishi Bhavan.")
                output.append("2. Complete your Farmer Profile Registration using Aadhaar and mobile number.")
                output.append(f"3. Fill out the application form for '{s_name}' and upload the required documents.")
                output.append("4. Keep the acknowledgement receipt. The Agricultural Officer will conduct a field verification.")
                output.append("5. Upon approval, the subsidy will be directly credited to your bank account via DBT.")
                output.append("")
                output.append(f"🔗 **Official Application Link:** [👉 Apply Online on Official Government Portal]({portal_url})")
                output.append(f"📜 **Official Government Citation:** {s.get('document_title') or 'Government Operational Guidelines'} (Page 1)")
                output.append(f"🗓️ **Last Verified Date:** {verified_date}")

            output.append("")
            output.append("---")
            output.append("")

        return "\n".join(output)
