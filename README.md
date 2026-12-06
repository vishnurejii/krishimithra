# KrishiMitra AI — Multilingual AI Assistant for Farmers

**An Integrated Agricultural Advisory System Using Retrieval-Augmented Generation, Deep Learning, and Hybrid Machine Learning**

KrishiMitra AI is a full-stack agricultural decision-support platform designed for farmers in **Kerala, India**. It combines multilingual Retrieval-Augmented Generation (RAG) over verified government circulars, deep-learning agricultural pest identification, Random Forest-based crop recommendation backed by **Kerala Agricultural University (KAU)** guidelines, rule-based subsidy eligibility matching, and an autonomous document crawler studio.

---

## 🌟 Key Capabilities & Platform Modules

### 1. Farmer Portal & Bilingual RAG Assistant (`/`)
- **Modern Kerala Emerald UI**: Responsive portal featuring the luminous sunrise paddy backdrop, 5-module quick-launch cards, **Browse by Crop** visual cards (`Paddy`, `Coconut`, `Pepper`, `Cardamom`, `Banana`, `Dairy`), hero AI search bar with Web Speech voice input, and quick-filter chips.
- **Multilingual RAG Chatbot (`rag/`)**: Answers farmer questions in **Malayalam** (`ml`) and **English** (`en`) grounded in retrieved government orders (G.O.), circulars, and scheme guidelines indexed in **Neon PostgreSQL (`pgvector`)** with LLM synthesis (Gemini / LLaMA-3) and verified citations.
- **Instant Eligibility Matching (`eligibility/checker.py`)**: Evaluates Kerala district (all 14 districts), landholding size (acres), primary crop (with crop synonym expansion), and farmer category against active schemes, returning matched subsidies and required documents checklists.

### 2. AI Agricultural Pest Detection (`/pest-detection/`)
- **Deployed Model**: Regularized PyTorch **MobileNetV3-Large** (`models/regularized_pest_model_fixed.pth`, 17.5 MB) trained on the **IP102 benchmark** across **102 insect pest classes** (`models/classes.json`).
- **Performance**: `70.21%` test accuracy (`70.55%` baseline) with a tight `0.32%` validation-to-test generalization gap (down from `2.13%`), sub-30 ms CPU inference, and out-of-distribution confidence gating ($\tau = 0.30$).
- **KAU Actionable Guidance (`pest_detection/pest_kb.py`)**: Enriches predictions with symptoms, eco-friendly organic controls, KAU-approved chemical treatments, and eligible plant-protection subsidies.

### 3. AI Crop Recommendation Engine — Model B (`/crop-recommendation/`)
- **Deployed Model**: Scikit-learn Pipeline (`ColumnTransformer` + 150-tree **Random Forest Classifier** in `models/crop_recommendation/model_b.joblib`), trained on **57,000 records across 57 crop classes** covering plantation crops, spices, field crops, tubers, fruits, and vegetables.
- **Benchmark Performance**: `98.4876%` Mean Macro F1-score in **49.9 s** (3-Fold Stratified Cross-Validation), outperforming CatBoost (`98.2410%`), LightGBM (`98.1120%`), and XGBoost (`97.9850%`).
- **District Presets & Advisory (`crop_recommendation/crop_kb.py`)**: Instant agro-climatic autofill for all 14 Kerala districts, Top-5 ranked crop matches, growing duration, expected yield, KAU recommended varieties, and linked schemes (`AIMS`, `SHM`, `Subhiksha Keralam`, `VFPCK`).

### 4. Crop Disease Detection *(External Ongoing Development)*
- **Homepage Status Card**: Dedicated **Crop Disease (`Model Pending`)** box on the main portal ready for drop-in integration once training completes.
- **External Research Scope**: Multi-crop plant pathology model (`EfficientNet-B0`) targeting **119 diagnostic classes across 27 economic crops**, curated from `289,347` raw images down to `124,166` images via perceptual hashing deduplication, Laplacian blur filtering, and class balancing.

### 5. Resilient Crawler & Admin Studio (`/admin-portal/`)
- **Government Web Crawler (`crawler/`)**: Discovers official PDFs, circulars, and G.O.s across Kerala agriculture portals (`keralaagriculture.gov.in`, `aimsnew.kerala.gov.in`, `kathir.kerala.gov.in`), commodity boards, and central ministries (**777 discovered circulars**).
- **Document Processing & Vector Storage (`parser/`, `document_manager/`, `core/database.py`)**: SHA-256 deduplication, PyMuPDF + Tesseract Malayalam/English OCR, and dual-mode **Neon PostgreSQL** connectivity (native TCP port `5432` with automatic HTTPS REST SQL fallback over port `443`).
- **Admin Dashboard**: Live KPI metrics, 36-department Scheme Coverage Matrix, manual department crawl trigger, and searchable government documents explorer.

---

## 📂 Project Directory Structure

```
krishimitra-ai/
├── core/
│   ├── config.py                     # Environment variables & API settings
│   ├── logger.py                     # Structured ISO logging
│   └── database.py                   # Neon PostgreSQL + pgvector + HTTP SQL fallback (port 443)
├── crawler/                          # Department spiders, TLS adapters & DiscoveryEngine
├── document_manager/                 # SHA-256 deduplication & document versioning
├── parser/                           # PyMuPDF text/table extraction & Malayalam OCR
├── ai_extractor/                     # Strict schema extraction & conflict detection
├── rag/
│   ├── embeddings.py                 # Vector embedding generator
│   ├── vector_store.py               # pgvector similarity retrieval
│   └── assistant.py                  # Bilingual RAG Farmer Assistant (EN / ML)
├── eligibility/
│   ├── models.py                     # FarmerInputProfile & SchemeEligibilityMatch
│   └── checker.py                    # Aggregated eligibility matching with crop synonyms
├── pest_detection/
│   ├── detector.py                   # PyTorch MobileNetV3-Large inference service
│   └── pest_kb.py                    # 102-class KAU symptoms, organic & chemical remedies
├── crop_recommendation/
│   ├── recommender.py                # Model B Random Forest inference engine (57 crops)
│   └── crop_kb.py                    # KAU practices & Kerala subsidy mapping
├── registry/                         # 36+ departments & Scheme Coverage Matrix
├── web/
│   ├── manage.py                     # Django CLI entrypoint
│   ├── settings.py                   # Django settings
│   ├── urls.py                       # Page & REST API routes
│   ├── views.py                      # Django views & JSON endpoints
│   ├── static/
│   │   ├── css/app.css               # Kerala emerald UI design system & glassmorphism
│   │   ├── images/                   # Background landscape, 3D icons & crop thumbnails
│   │   └── js/                       # Farmer portal, pest detection, crop rec & admin JS
│   └── templates/                    # base.html, farmer.html, pest_detection.html, crop_recommendation.html, admin.html
├── models/
│   ├── classes.json                  # 102 IP102 pest class labels
│   ├── regularized_pest_model_fixed.pth  # PyTorch MobileNetV3-Large pest weights (local binary, gitignored)
│   └── crop_recommendation/          # CSV benchmarks, profiles & joblib pipelines (gitignored)
├── project_report/                   # B.Tech Capstone Report (.docx, .pdf, source, charts, screenshots)
├── tests/                            # Stage unit & integration verification tests
├── scripts/                          # Database seeding & scheme mining scripts
├── requirements.txt
└── .env.example
```

---

## 🚀 Quickstart & Running Locally (Windows / PowerShell)

### 1. Prerequisites
- Python **3.11+** (tested on Python 3.13)
- `.env` configured with your `DATABASE_URL` (Neon PostgreSQL) and LLM API key (`GEMINI_API_KEY` / Groq / Bhashini if enabled)

### 2. Install Dependencies
```powershell
python -m pip install -r requirements.txt
```

### 3. (Optional) Initialize Database & Seed Schemes
Only needed when setting up a fresh Neon PostgreSQL instance:
```powershell
python -c "from core.database import init_db; init_db()"
python -c "from registry.source_registry import SourceRegistry; SourceRegistry().sync_to_database()"
python scripts/seed_initial_schemes.py
```

### 4. Start the Web Application
From the repository root:
```powershell
cd c:\Users\vishn\.gemini\antigravity-ide\scratch\krishimitra-ai
python web/manage.py runserver 127.0.0.1:8000
```

Open in your browser:
- **Farmer Portal & AI Assistant**: `http://127.0.0.1:8000/`
- **AI Pest Detection**: `http://127.0.0.1:8000/pest-detection/`
- **AI Crop Recommendation**: `http://127.0.0.1:8000/crop-recommendation/`
- **Admin Studio**: `http://127.0.0.1:8000/admin-portal/`

---

## 🔌 Core REST API Endpoints

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/api/schemes/` | `GET` | Search & filter verified schemes (`crop`, `district`, `status`) |
| `/api/eligibility/evaluate/` | `POST` | Evaluate farmer land, crop, district, and category eligibility |
| `/api/chat/ask/` | `POST` | Bilingual RAG agricultural query (`query`, `language`, `history`) |
| `/api/pest/detect/` | `POST` | Multipart image upload for 102-class MobileNetV3 pest diagnosis |
| `/api/pest/model-status/` | `GET` | Returns loaded pest model weights and class status |
| `/api/crop/recommend/` | `POST` | 10-feature agronomic input inference via Model B Random Forest |
| `/api/crop/metadata/` | `GET` | Valid soil types, regions, seasons, and Kerala district metadata |
| `/api/coverage/matrix/` | `GET` | Department & commodity board scheme coverage matrix |
| `/api/admin/metrics/` | `GET` | Live system KPIs and recent discovered government documents |

---

## 📄 Capstone Project Report Deliverables

Complete academic documentation for the B.Tech Computer Science and Engineering Capstone Project is available in [`project_report/`](project_report/):
- [`Agricultural_AI_Assistant_Report.docx`](project_report/Agricultural_AI_Assistant_Report.docx) — Formatted editable Word report
- [`Agricultural_AI_Assistant_Report.pdf`](project_report/Agricultural_AI_Assistant_Report.pdf) — 64-page academic PDF
- [`implementation_audit.md`](project_report/implementation_audit.md), [`experimental_results.md`](project_report/experimental_results.md), [`test_results.md`](project_report/test_results.md), [`references.md`](project_report/references.md)

---

## 🧪 Running Verification Tests

```powershell
python run_tests.py
```
Individual module test scripts are also available in `tests/` (`test_download_dedup.py`, `test_pdf_extractor.py`, `test_extractor.py`, `test_rag_assistant.py`, `test_eligibility.py`).
