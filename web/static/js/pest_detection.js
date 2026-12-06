/**
 * KrishiMitra AI - Crop Doctor & Pest Detection Controller
 * Handles image upload, camera capture, API inference against /api/pest/detect/,
 * and renders KAU scientific advisories with matching government subsidies.
 */

let selectedImageFile = null;
let currentPestResult = null;
let currentLang = 'en';

const PEST_I18N = {
  en: {
    heroTitle: "🔬 Crop Doctor: AI Pest & Disease Diagnosis",
    heroDesc: "Photograph or upload any infected leaf, fruit, or pest. Diagnose crop diseases with Kerala Agricultural University (KAU) remedies and claim government plant protection subsidies.",
    uploadTitle: "📸 Upload or Photograph Crop",
    dropTitle: "Drag & Drop Crop Photo Here",
    dropSubtitle: "Supports JPG, PNG, WEBP (Clear close-up of leaf or pest recommended)",
    chooseBtn: "📁 Choose Image",
    cameraBtn: "📷 Take Photo (Camera)",
    diagnoseBtn: "🔍 Diagnose Pest / Disease",
    clearBtn: "✕ Clear Photo",
    emptyTitle: "No Crop Scanned Yet",
    emptyDesc: "Upload an image of your damaged crop or pest on the left and click 'Diagnose' to view immediate KAU scientific remedies and government relief schemes.",
    loadingText: "Analyzing image with AI vision...",
    hostCrop: "Primary Host Crop:",
    symptomsTitle: "⚠️ Observed Symptoms (ലക്ഷണങ്ങൾ)",
    organicTitle: "🌱 Eco-Friendly & Organic Controls (ജൈവ നിയന്ത്രണം)",
    chemicalTitle: "🧪 KAU Scientific Chemical Controls (രാസ നിയന്ത്രണം)",
    schemesTitle: "Available Government Subsidies & Pest Relief",
    askChatBtn: "💬 Ask KrishiMitra AI Assistant More About This Pest"
  },
  ml: {
    heroTitle: "🔬 സസ്യ സംരക്ഷണം: എ.ഐ കീടരോഗ നിർണ്ണയം",
    heroDesc: "രോഗബാധയുള്ള ഇലയോ തണ്ടോ കീടങ്ങളെയോ ഫോട്ടോ എടുത്ത് അപ്‌ലോഡ് ചെയ്യുക. കേരള കാർഷിക സർവ്വകലാശാലയുടെ (KAU) കൃത്യമായ പ്രതിവിധികളും സർക്കാർ സബ്സിഡികളും അറിയാം.",
    uploadTitle: "📸 ചിത്രങ്ങൾ അപ്‌ലോഡ് ചെയ്യുക",
    dropTitle: "ചിത്രം ഇവിടെ ഡ്രാഗ് ചെയ്യുക അല്ലെങ്കിൽ തിരഞ്ഞെടുക്കുക",
    dropSubtitle: "JPG, PNG, WEBP ഫോർമാറ്റുകൾ (വ്യക്തമായ ക്ലോസ്-അപ്പ് ഫോട്ടോ എടുക്കുക)",
    chooseBtn: "📁 ഫയൽ തിരഞ്ഞെടുക്കൂ",
    cameraBtn: "📷 ക്യാമറ വഴി ഫോട്ടോ എടുക്കൂ",
    diagnoseBtn: "🔍 രോഗം / കീടം കണ്ടെത്തൂ",
    clearBtn: "✕ ചിത്രം മാറ്റുക",
    emptyTitle: "പരിശോധനയ്ക്കായി ചിത്രം നൽകിയിട്ടില്ല",
    emptyDesc: "ഇടതുവശത്ത് രോഗബാധയുള്ള വിളയുടെ ചിത്രം അപ്‌ലോഡ് ചെയ്ത് 'രോഗം കണ്ടെത്തൂ' ക്ലിക്ക് ചെയ്യുക.",
    loadingText: "എ.ഐ പരിശോധന പുരോഗമിക്കുന്നു...",
    hostCrop: "പ്രധാന വിള:",
    symptomsTitle: "⚠️ പ്രധാന ലക്ഷണങ്ങൾ",
    organicTitle: "🌱 ജൈവ നിയന്ത്രണ മാർഗ്ഗങ്ങൾ",
    chemicalTitle: "🧪 KAU ശുപാർശ ചെയ്ത രാസ നിയന്ത്രണം",
    schemesTitle: "ലഭ്യമായ സർക്കാർ ധനസഹായങ്ങളും സബ്സിഡികളും",
    askChatBtn: "💬 ഈ കീടത്തെക്കുറിച്ച് കൃഷിമിത്ര സഹായിയോട് കൂടുതൽ ചോദിക്കൂ"
  }
};

document.addEventListener("DOMContentLoaded", () => {
  setupUploadHandlers();
  checkModelStatus();
  setupLanguageToggle();
});

function setupUploadHandlers() {
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("fileInput");
  const cameraInput = document.getElementById("cameraInput");
  const browseBtn = document.getElementById("browseBtn");
  const cameraBtn = document.getElementById("cameraBtn");
  const clearBtn = document.getElementById("clearBtn");
  const analyzeBtn = document.getElementById("analyzeBtn");

  // Browse click
  if (browseBtn) browseBtn.addEventListener("click", () => fileInput.click());
  if (cameraBtn) cameraBtn.addEventListener("click", () => cameraInput.click());

  // File selected via inputs
  if (fileInput) fileInput.addEventListener("change", (e) => handleFileSelected(e.target.files[0]));
  if (cameraInput) cameraInput.addEventListener("change", (e) => handleFileSelected(e.target.files[0]));

  // Drag & drop
  if (dropZone) {
    ["dragenter", "dragover"].forEach(evtName => {
      dropZone.addEventListener(evtName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.add("dragover");
      });
    });

    ["dragleave", "drop"].forEach(evtName => {
      dropZone.addEventListener(evtName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        dropZone.classList.remove("dragover");
      });
    });

    dropZone.addEventListener("drop", (e) => {
      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        handleFileSelected(e.dataTransfer.files[0]);
      }
    });
  }

  // Clear button
  if (clearBtn) {
    clearBtn.addEventListener("click", () => {
      selectedImageFile = null;
      document.getElementById("previewContainer").style.display = "none";
      document.getElementById("dropZone").style.display = "block";
      fileInput.value = "";
      cameraInput.value = "";
      resetResultsView();
    });
  }

  // Analyze button
  if (analyzeBtn) {
    analyzeBtn.addEventListener("click", runPestDiagnosis);
  }

  // Chatbot redirect button
  const askChatBtn = document.getElementById("askAssistantAboutPestBtn");
  if (askChatBtn) {
    askChatBtn.addEventListener("click", () => {
      if (currentPestResult) {
        const pestName = currentPestResult.name;
        window.location.href = `/?query=${encodeURIComponent("What subsidies and treatments are available for " + pestName + "?")}`;
      } else {
        window.location.href = "/";
      }
    });
  }
}

function handleFileSelected(file) {
  if (!file || !file.type.startsWith("image/")) {
    alert("Please select a valid image file (JPG, PNG, or WEBP).");
    return;
  }

  selectedImageFile = file;
  const previewImg = document.getElementById("previewImage");
  const dropZone = document.getElementById("dropZone");
  const previewContainer = document.getElementById("previewContainer");

  const reader = new FileReader();
  reader.onload = (e) => {
    previewImg.src = e.target.result;
    dropZone.style.display = "none";
    previewContainer.style.display = "block";
  };
  reader.readAsDataURL(file);

  resetResultsView();
}

function resetResultsView() {
  document.getElementById("emptyResultBox").style.display = "block";
  document.getElementById("loadingResultBox").style.display = "none";
  document.getElementById("populatedResultBox").style.display = "none";
  document.getElementById("resultBadgePlaceholder").textContent = "Awaiting Scan";
  document.getElementById("resultBadgePlaceholder").style.background = "#e2e8f0";
  document.getElementById("resultBadgePlaceholder").style.color = "#475569";
}

async function runPestDiagnosis() {
  if (!selectedImageFile) {
    alert("Please upload or take a photo of the infected crop first.");
    return;
  }

  const emptyBox = document.getElementById("emptyResultBox");
  const loadingBox = document.getElementById("loadingResultBox");
  const populatedBox = document.getElementById("populatedResultBox");

  emptyBox.style.display = "none";
  loadingBox.style.display = "block";
  populatedBox.style.display = "none";

  const formData = new FormData();
  formData.append("image", selectedImageFile);

  try {
    const res = await fetch("/api/pest/detect/", {
      method: "POST",
      body: formData
    });
    const data = await res.json();
    loadingBox.style.display = "none";

    if (data.status === "success" && data.prediction) {
      renderPestResults(data.prediction, data);
    } else {
      emptyBox.style.display = "block";
      alert("Diagnostic error: " + (data.message || "Failed to analyze image."));
    }
  } catch (err) {
    loadingBox.style.display = "none";
    emptyBox.style.display = "block";
    alert("Connection error: " + err);
  }
}

function renderPestResults(pred, metadata) {
  currentPestResult = pred;
  const populatedBox = document.getElementById("populatedResultBox");
  const resultBadgePlaceholder = document.getElementById("resultBadgePlaceholder");

  // Populate names
  document.getElementById("resPestName").textContent = pred.name || "Unknown Pest";
  document.getElementById("resMalayalamName").textContent = pred.malayalam_name || "";
  document.getElementById("resScientificName").textContent = pred.scientific_name ? `Scientific: ${pred.scientific_name}` : "";
  document.getElementById("resCrop").textContent = pred.affected_crop || "All Crops";
  document.getElementById("resConfidence").textContent = `${pred.confidence}%`;

  // Severity badge
  const sevBadge = document.getElementById("resSeverityBadge");
  sevBadge.className = "diagnosis-badge";
  const sev = (pred.severity || "medium").toLowerCase();
  if (sev === "critical") {
    sevBadge.classList.add("badge-critical");
    sevBadge.textContent = "Critical Severity";
  } else if (sev === "high") {
    sevBadge.classList.add("badge-high");
    sevBadge.textContent = "High Severity";
  } else if (sev === "none") {
    sevBadge.classList.add("badge-healthy");
    sevBadge.textContent = "Healthy Crop";
  } else {
    sevBadge.classList.add("badge-medium");
    sevBadge.textContent = "Moderate Severity";
  }

  // Update card header badge
  resultBadgePlaceholder.textContent = "Diagnosis Complete";
  resultBadgePlaceholder.style.background = "#dcfce7";
  resultBadgePlaceholder.style.color = "#15803d";

  // Symptoms
  const symptomsUl = document.getElementById("resSymptomsList");
  symptomsUl.innerHTML = (pred.symptoms || []).map(s => `<li>${s}</li>`).join("");

  // Organic treatment
  const organicUl = document.getElementById("resOrganicList");
  organicUl.innerHTML = (pred.organic_treatment || []).map(t => `<li>${t}</li>`).join("");

  // Chemical treatment
  const chemicalUl = document.getElementById("resChemicalList");
  chemicalUl.innerHTML = (pred.chemical_treatment || []).map(t => `<li>${t}</li>`).join("");

  // Government Subsidies & Schemes
  const schemesDiv = document.getElementById("resSchemesContainer");
  if (pred.eligible_schemes && pred.eligible_schemes.length > 0) {
    schemesDiv.innerHTML = pred.eligible_schemes.map(sch => `
      <div style="background: white; border: 1px solid #86efac; border-radius: var(--radius-sm); padding: 0.75rem 1rem; margin-bottom: 0.5rem; display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap;">
        <div>
          <strong style="color: #065f46; font-size: 0.95rem;">${sch.scheme_name}</strong>
          <div style="font-size: 0.85rem; color: #15803d; margin-top: 0.2rem;">💰 Benefit: ${sch.benefit}</div>
        </div>
        <a href="${sch.portal_url}" target="_blank" rel="noopener noreferrer" class="portal-apply-btn" style="padding: 0.4rem 0.9rem; font-size: 0.8rem;">
          Apply on AIMS ➔
        </a>
      </div>
    `).join("");
  } else {
    schemesDiv.innerHTML = `<p style="font-size: 0.85rem; color: #64748b;">Visit your local Krishi Bhavan for plant protection assistance.</p>`;
  }

  populatedBox.style.display = "block";
}

async function checkModelStatus() {
  try {
    const res = await fetch("/api/pest/model-status/");
    const data = await res.json();
    const banner = document.getElementById("modelStatusBanner");
    const title = document.getElementById("modelStatusTitle");
    const text = document.getElementById("modelStatusText");
    const pill = document.getElementById("modelStatusPill");

    if (data.has_custom_model) {
      banner.style.background = "#f0fdf4";
      banner.style.borderColor = "#86efac";
      banner.style.color = "#166534";
      title.textContent = "✅ Active User Model Loaded";
      text.innerHTML = `Model File: <code>${data.model_file_name}</code> (Runtime: ${data.model_type || 'Custom'}). Running live user weights for all crop scans.`;
      pill.style.background = "#dcfce7";
      pill.style.color = "#15803d";
      pill.textContent = "Live User Model";
    } else {
      title.textContent = "Model Container Ready (Demonstration Mode)";
      text.innerHTML = `Place your trained model file (<code>.pt</code>, <code>.onnx</code>, or <code>.h5</code>) inside <code>./models/</code> to activate your weights.`;
      pill.textContent = "Ready for Model";
    }
  } catch (e) {
    console.debug("Could not check model status:", e);
  }
}

function setupLanguageToggle() {
  const toggleBtn = document.getElementById("langToggleBtn");
  if (!toggleBtn) return;

  toggleBtn.addEventListener("click", () => {
    currentLang = currentLang === 'en' ? 'ml' : 'en';
    const label = document.getElementById("langToggleLabel");
    if (label) {
      label.textContent = currentLang === 'en' ? 'മലയാളം' : 'English';
    } else {
      toggleBtn.textContent = currentLang === 'en' ? 'മലയാളം' : 'English';
    }
    applyLanguage(currentLang);
  });
}

function applyLanguage(lang) {
  const dict = PEST_I18N[lang] || PEST_I18N.en;

  const setT = (id, text) => {
    const el = document.getElementById(id);
    if (el) el.textContent = text;
  };

  setT("pestHeroTitle", dict.heroTitle);
  setT("pestHeroDesc", dict.heroDesc);
  setT("uploadCardTitle", dict.uploadTitle);
  setT("dropTitle", dict.dropTitle);
  setT("dropSubtitle", dict.dropSubtitle);
  setT("browseBtn", dict.chooseBtn);
  setT("cameraBtn", dict.cameraBtn);
  setT("analyzeBtn", dict.diagnoseBtn);
  setT("clearBtn", dict.clearBtn);
  setT("emptyTitle", dict.emptyTitle);
  setT("emptyDesc", dict.emptyDesc);
  setT("loadingText", dict.loadingText);
  setT("askAssistantAboutPestBtn", dict.askChatBtn);
}


// --- DEMO / SCREENSHOT HOOK ---
window.__DEMO_MODE_ATTACHED__ = true;
window.addEventListener("DOMContentLoaded", () => {
  const params = new URLSearchParams(window.location.search);
  if (params.get("demo") === "1") {
    setTimeout(() => {
      const emptyBox = document.getElementById("emptyResultBox");
      const populatedBox = document.getElementById("populatedResultBox");
      if (emptyBox) emptyBox.style.display = "none";
      if (populatedBox) populatedBox.style.display = "block";

      // Also set preview image if drop zone exists
      const dropZone = document.getElementById("dropZone");
      if (dropZone) {
        dropZone.innerHTML = `
          <div style="padding: 1rem; text-align: center;">
            <img src="/static/images/sample_pest.jpg" style="max-height: 220px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin-bottom: 0.5rem; object-fit: cover;" />
            <p style="font-size: 0.85rem; color: #16a34a; font-weight: 600;">✓ Paddy Stem & Leaf Sample Uploaded</p>
          </div>
        `;
      }

      renderPestResults({
        name: "Brown Planthopper",
        malayalam_name: "മുഞ്ഞ (തവിട്ടു ചാഴി)",
        scientific_name: "Nilaparvata lugens",
        affected_crop: "Paddy / Rice (നെല്ല്)",
        confidence: 91.4,
        severity: "High",
        symptoms: [
          "Yellowing and rapid drying of lower paddy leaves",
          "Circular patches of dried crop appearing burnt ('hopper burn')",
          "Honeydew secretion leading to sooty mold growth at plant base"
        ],
        organic_treatment: [
          "Spray 5% Neem Seed Kernel Extract (NSKE) or Azadirachtin 0.03% @ 2.5 ml/L",
          "Drain standing water from paddy fields for 3 to 4 days to disrupt nymph lifecycle",
          "Conserve natural predators: Mirid bugs (Cyrtorhinus lividipennis) and spiders"
        ],
        chemical_treatment: [
          "Apply Buprofezin 25% SC @ 1.6 ml/L of water directed at base of tillers",
          "Alternate with Pymetrozine 50% WG @ 0.6 g/L during severe hopper burn risk"
        ],
        eligible_schemes: [
          {
            name: "AIMS Rice Plant Protection & Pest Management Assistance",
            department: "Department of Agriculture Development & Farmers Welfare",
            subsidy_amount: "₹1,500 / hectare",
            eligibility: "Paddy farmers experiencing pest infestation; apply via AIMS portal with Krishi Bhavan verification"
          }
        ]
      }, {});
    }, 400);
  }
});
