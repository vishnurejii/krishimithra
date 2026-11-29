/**
 * KrishiMitra AI - Crop Recommendation Engine Client Logic
 * Connects frontend sliders and district presets to Model B (57 crop classes)
 * Renders Top-5 recommendations, KAU Package of Practices, and Kerala government subsidies.
 */

let metadata = null;

document.addEventListener("DOMContentLoaded", () => {
  setupSliders();
  setupDistrictPresets();
  setupRecommendationForm();
  loadMetadata();
});

// Sync range sliders with display badges
function setupSliders() {
  const nitro = document.getElementById("inputNitrogen");
  const phos = document.getElementById("inputPhosphorus");
  const pota = document.getElementById("inputPotassium");
  const ph = document.getElementById("inputPh");

  if (nitro) {
    nitro.addEventListener("input", (e) => {
      document.getElementById("valNitrogenDisplay").textContent = `${e.target.value} kg/ha`;
    });
  }
  if (phos) {
    phos.addEventListener("input", (e) => {
      document.getElementById("valPhosphorusDisplay").textContent = `${e.target.value} kg/ha`;
    });
  }
  if (pota) {
    pota.addEventListener("input", (e) => {
      document.getElementById("valPotassiumDisplay").textContent = `${e.target.value} kg/ha`;
    });
  }
  if (ph) {
    ph.addEventListener("input", (e) => {
      document.getElementById("valPhDisplay").textContent = parseFloat(e.target.value).toFixed(1);
    });
  }
}

// Load metadata from API
async function loadMetadata() {
  try {
    const resp = await fetch("/api/crop/metadata/");
    const data = await resp.json();
    if (data.status === "success") {
      metadata = data.metadata;
    }
  } catch (err) {
    console.warn("Could not load crop metadata:", err);
  }
}

// District quick preset autofill
function setupDistrictPresets() {
  const select = document.getElementById("districtPresetSelect");
  if (!select) return;

  select.addEventListener("change", (e) => {
    const dist = e.target.value;
    if (!dist || !metadata || !metadata.district_profiles) return;

    const prof = metadata.district_profiles[dist];
    if (!prof) return;

    // Update input values
    const setVal = (id, val) => {
      const el = document.getElementById(id);
      if (el) {
        el.value = val;
        el.dispatchEvent(new Event("input"));
      }
    };

    setVal("inputNitrogen", prof.nitrogen);
    setVal("inputPhosphorus", prof.phosphorus);
    setVal("inputPotassium", prof.potassium);
    setVal("inputPh", prof.ph);
    setVal("inputTemperature", prof.temperature);
    setVal("inputHumidity", prof.humidity);

    const soilSelect = document.getElementById("inputSoilType");
    if (soilSelect && prof.soil_type) {
      soilSelect.value = prof.soil_type;
    }

    const desc = document.getElementById("districtDescText");
    if (desc) {
      desc.textContent = `📍 ${dist}: ${prof.description}`;
    }
  });
}

// Handle form submission
function setupRecommendationForm() {
  const form = document.getElementById("cropRecommendForm");
  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const placeholder = document.getElementById("recommenderPlaceholder");
    const loading = document.getElementById("recommenderLoading");
    const results = document.getElementById("recommenderResults");

    if (placeholder) placeholder.style.display = "none";
    if (loading) loading.style.display = "block";
    if (results) results.style.display = "none";

    const payload = {
      nitrogen: parseFloat(document.getElementById("inputNitrogen").value) || 80.0,
      phosphorus: parseFloat(document.getElementById("inputPhosphorus").value) || 45.0,
      potassium: parseFloat(document.getElementById("inputPotassium").value) || 50.0,
      ph: parseFloat(document.getElementById("inputPh").value) || 6.5,
      temperature: parseFloat(document.getElementById("inputTemperature").value) || 28.0,
      humidity: parseFloat(document.getElementById("inputHumidity").value) || 75.0,
      soil_type: document.getElementById("inputSoilType").value,
      season: document.getElementById("inputSeason").value,
      water_source: document.querySelector('input[name="waterSource"]:checked')?.value || "rainfed",
      top_k: 5
    };

    try {
      const resp = await fetch("/api/crop/recommend/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await resp.json();

      if (loading) loading.style.display = "none";

      if (data.status === "success" && data.recommendations && data.recommendations.length > 0) {
        renderRecommendations(data);
      } else {
        results.style.display = "block";
        results.innerHTML = `
          <div class="card" style="background: #fef2f2; border-color: #fecaca; color: #991b1b; padding: 1.5rem;">
            <strong>No recommendation generated.</strong>
            <p style="font-size: 0.85rem; margin-top: 0.5rem;">${data.message || 'Please check your inputs and try again.'}</p>
          </div>
        `;
      }
    } catch (err) {
      if (loading) loading.style.display = "none";
      if (results) {
        results.style.display = "block";
        results.innerHTML = `
          <div class="card" style="background: #fef2f2; border-color: #fecaca; color: #991b1b; padding: 1.5rem;">
            <strong>Inference Request Failed:</strong> ${err}
          </div>
        `;
      }
    }
  });
}

// Render Top-5 recommendations with KAU guidelines and subsidies
function renderRecommendations(data) {
  const results = document.getElementById("recommenderResults");
  if (!results) return;

  const top1 = data.primary_recommendation;
  const alternatives = data.recommendations.slice(1);

  results.style.display = "block";
  results.innerHTML = `
    <!-- Top Recommendation Card -->
    <div class="card" style="background: linear-gradient(135deg, #f0fdf4 0%, #ffffff 100%); border: 2px solid #22c55e; margin-bottom: 1.25rem; box-shadow: var(--shadow-md);">
      <div style="display: flex; justify-content: space-between; align-items: start; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 0.75rem;">
        <div>
          <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.25rem;">
            <span class="crop-rank-badge rank-1">#1</span>
            <span style="font-size: 0.8rem; font-weight: 700; color: #166534; text-transform: uppercase; letter-spacing: 0.5px;">Highest Suited Crop</span>
          </div>
          <h2 style="font-size: 1.6rem; font-weight: 800; color: #064e3b; margin: 0;">
            ${top1.crop_name}
          </h2>
          <div style="font-size: 1.05rem; font-weight: 600; color: #059669; margin-top: 0.15rem;">
            ${top1.malayalam_name}
          </div>
        </div>
        <div style="text-align: right;">
          <div style="font-size: 1.75rem; font-weight: 900; color: #15803d;">
            ${top1.confidence_pct}%
          </div>
          <div style="font-size: 0.75rem; color: #166534; font-weight: 700;">Suitability Score</div>
        </div>
      </div>

      <!-- Confidence Progress Bar -->
      <div style="background: #e2e8f0; border-radius: 9999px; height: 10px; overflow: hidden; margin-bottom: 1rem;">
        <div style="background: linear-gradient(90deg, #10b981, #059669); height: 100%; width: ${Math.max(top1.confidence_pct, 5)}%; border-radius: 9999px;"></div>
      </div>

      <!-- Quick Metrics Grid -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 0.75rem; margin-bottom: 1rem;">
        <div style="background: white; padding: 0.6rem 0.8rem; border-radius: 8px; border: 1px solid #e2e8f0;">
          <div style="font-size: 0.75rem; color: #64748b;">Category</div>
          <strong style="font-size: 0.85rem; color: #1e293b;">${top1.category}</strong>
        </div>
        <div style="background: white; padding: 0.6rem 0.8rem; border-radius: 8px; border: 1px solid #e2e8f0;">
          <div style="font-size: 0.75rem; color: #64748b;">Kerala Season</div>
          <strong style="font-size: 0.85rem; color: #1e293b;">${top1.season_kerala}</strong>
        </div>
        <div style="background: white; padding: 0.6rem 0.8rem; border-radius: 8px; border: 1px solid #e2e8f0;">
          <div style="font-size: 0.75rem; color: #64748b;">Crop Duration</div>
          <strong style="font-size: 0.85rem; color: #1e293b;">${top1.duration_days}</strong>
        </div>
      </div>

      <!-- KAU Recommended Varieties -->
      <div style="background: white; padding: 0.85rem 1rem; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 0.85rem;">
        <div style="font-weight: 700; color: #065f46; font-size: 0.88rem; margin-bottom: 0.25rem;">
          🎓 KAU High-Yielding Varieties (ശുപാർശ ചെയ്യുന്ന ഇനങ്ങൾ):
        </div>
        <div style="font-size: 0.85rem; color: #334155;">
          ${top1.kau_varieties}
        </div>
      </div>

      <!-- KAU Cultivation Tips -->
      <div style="background: white; padding: 0.85rem 1rem; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 0.85rem;">
        <div style="font-weight: 700; color: #065f46; font-size: 0.88rem; margin-bottom: 0.25rem;">
          🌱 Scientific Cultivation & Fertilizer Schedule (KAU POP):
        </div>
        <div style="font-size: 0.85rem; color: #334155; line-height: 1.45;">
          ${top1.cultivation_tips}
        </div>
      </div>

      <!-- Related Subsidies & Schemes -->
      <div style="background: #f8fafc; padding: 0.85rem 1rem; border-radius: 8px; border: 1px solid #cbd5e1;">
        <div style="font-weight: 700; color: #1e3a8a; font-size: 0.88rem; margin-bottom: 0.4rem;">
          🏛️ Applicable Kerala Government Schemes & Subsidies:
        </div>
        <div style="display: flex; flex-direction: column; gap: 0.4rem;">
          ${top1.schemes.map(s => `
            <div style="display: flex; justify-content: space-between; align-items: center; background: white; padding: 0.5rem 0.75rem; border-radius: 6px; border: 1px solid #e2e8f0;">
              <div>
                <strong style="font-size: 0.85rem; color: #0f172a;">${s.title}</strong>
                <div style="font-size: 0.75rem; color: #059669; font-weight: 600;">${s.benefit}</div>
              </div>
              <a href="${s.portal}" target="_blank" style="font-size: 0.75rem; font-weight: 700; color: #4338ca; text-decoration: none; padding: 0.3rem 0.6rem; background: #eef2ff; border-radius: 4px; white-space: nowrap;">
                Apply Online &rarr;
              </a>
            </div>
          `).join("")}
        </div>
      </div>
    </div>

    <!-- Alternative Top-5 Recommended Crops -->
    <div class="card" style="margin-bottom: 0;">
      <h3 style="font-size: 1.1rem; font-weight: 700; color: #1e293b; margin-bottom: 0.75rem;">
        Alternative High-Scoring Crop Matches (മുൻഗണനാ പട്ടിക)
      </h3>
      <p style="font-size: 0.85rem; color: #64748b; margin-bottom: 1rem;">
        Secondary crop recommendations computed by Model B that match your soil and moisture conditions:
      </p>

      <div style="display: flex; flex-direction: column; gap: 0.75rem;">
        ${alternatives.map(alt => `
          <div style="background: white; border: 1px solid #e2e8f0; border-radius: 8px; padding: 0.85rem 1rem; display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap;">
            <div style="display: flex; align-items: center; gap: 0.75rem;">
              <span class="crop-rank-badge rank-${alt.rank}">#${alt.rank}</span>
              <div>
                <div style="font-weight: 700; color: #0f172a; font-size: 0.95rem;">
                  ${alt.crop_name} <span style="font-weight: 500; color: #059669; font-size: 0.85rem;">(${alt.malayalam_name})</span>
                </div>
                <div style="font-size: 0.75rem; color: #64748b; margin-top: 0.15rem;">
                  ${alt.category} &bull; ${alt.duration_days} &bull; ${alt.season_kerala}
                </div>
              </div>
            </div>
            <div style="text-align: right; min-width: 110px;">
              <div style="font-weight: 800; font-size: 1.1rem; color: #2563eb;">${alt.confidence_pct}%</div>
              <div style="background: #e2e8f0; border-radius: 9999px; height: 6px; width: 100px; margin-top: 0.2rem; overflow: hidden;">
                <div style="background: #3b82f6; height: 100%; width: ${Math.max(alt.confidence_pct, 4)}%;"></div>
              </div>
            </div>
          </div>
        `).join("")}
      </div>
    </div>
  `;

  // Smooth scroll to results
  results.scrollIntoView({ behavior: "smooth", block: "start" });
}

// --- DEMO / SCREENSHOT HOOK ---
window.__DEMO_MODE_ATTACHED__ = true;
window.addEventListener("DOMContentLoaded", () => {
  const params = new URLSearchParams(window.location.search);
  if (params.get("demo") === "1") {
    setTimeout(() => {
      const placeholder = document.getElementById("recommenderPlaceholder");
      if (placeholder) placeholder.style.display = "none";

      renderRecommendations({
        primary_recommendation: {
          crop: "Black Pepper",
          malayalam_name: "കുരുമുളക്",
          scientific_name: "Piper nigrum",
          category: "Spice & Plantation",
          confidence: 94.2,
          duration: "Perennial (3-4 years to economic bearing)",
          water_req: "1,500 - 2,500 mm rainfall (Well-distributed)",
          expected_yield: "2.0 - 3.5 kg dried berries / vine",
          growing_period: "Monsoon planting (June - August)",
          kau_guidelines: "Recommended varieties: Panniyur-1, Panniyur-5, IISR Thevam. Soil pH 5.5 - 6.5. Provide shade trees (Silver Oak or Erythrina). Apply Trichoderma-enriched FYM to prevent Phytophthora foot rot.",
          subsidies: [
            {
              name: "State Horticulture Mission (SHM) Spices Rejuvenation Scheme",
              amount: "₹20,000 / hectare for area expansion and bio-control inputs"
            },
            {
              name: "VFPCK Post-Harvest Processing & Marketing Assistance",
              amount: "50% capital subsidy on pepper threshers and solar dryers"
            }
          ]
        },
        recommendations: [
          {
            crop: "Black Pepper",
            confidence: 94.2,
            category: "Spice",
            duration: "3-4 years"
          },
          {
            crop: "Cardamom",
            confidence: 89.6,
            category: "Spice",
            duration: "2-3 years",
            kau_guidelines: "Thrives in Wayanad and Idukki high ranges above 900m MSL with loamy humic soil."
          },
          {
            crop: "Banana (Nendran)",
            confidence: 85.3,
            category: "Fruit / Cash Crop",
            duration: "10-11 months",
            kau_guidelines: "Planting pit of 50cm x 50cm with 10kg FYM; high potassium requirement."
          },
          {
            crop: "Coffee (Robusta)",
            confidence: 81.7,
            category: "Plantation",
            duration: "Perennial"
          },
          {
            crop: "Arecanut",
            confidence: 78.4,
            category: "Plantation",
            duration: "Perennial"
          }
        ]
      });
    }, 400);
  }
});
