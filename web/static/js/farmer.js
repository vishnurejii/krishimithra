/**
 * KrishiMitra AI - Farmer Facing Portal Logic
 * Handles Malayalam/English bilingual switching, Voice-to-Text (SpeechRecognition),
 * Text-to-Speech audio readout, scheme search, eligibility check, and RAG Chatbot.
 */

let currentLang = 'en'; // 'en' or 'ml'
let isRecording = false;
let recognition = null;

const I18N = {
  en: {
    heroBadge: "Official Kerala & Central Government Coverage",
    heroTitleHtml: 'Kerala Agriculture<br>Scheme <span class="hero-accent">Intelligence</span>',
    heroDesc: "Discover, verify and apply for agricultural subsidies, crop insurance, and farmer welfare benefits across Kerala.",
    searchPlaceholder: "Ask anything... (e.g. Pepper subsidy, PM-KISAN, crop disease)",
    eligibilityTitle: "Check Your Eligibility",
    eligibilityDesc: "Input your land size and crops to find exact subsidies you can claim.",
    chatTitle: "KrishiMitra AI Assistant",
    chatPlaceholder: "Ask in Malayalam or English...",
    chatWelcome: "Namaskaram! I am KrishiMitra AI. Ask me about any Kerala or Central agriculture schemes, subsidies, or application guidelines.",
    allSchemes: "All Schemes",
    paddy: "Paddy (നെല്ല്)",
    coconut: "Coconut (തെങ്ങ്)",
    pepper: "Pepper (കുരുമുളക്)",
    cardamom: "Cardamom (ഏലം)",
    banana: "Banana (വാഴ)",
    dairy: "Dairy (ക്ഷീരം)"
  },
  ml: {
    heroBadge: "കേരള & കേന്ദ്ര സർക്കാർ ഔദ്യോഗിക പദ്ധതി വിവരങ്ങൾ",
    heroTitleHtml: 'കേരള കാർഷിക<br>പദ്ധതി <span class="hero-accent">വിവര സഹായി</span>',
    heroDesc: "കേരളത്തിലെ കർഷകർക്കുള്ള എല്ലാ സർക്കാർ സബ്സിഡികളും ആനുകൂല്യങ്ങളും കൃത്യമായി അറിയാനും അപേക്ഷിക്കാനും.",
    searchPlaceholder: "ചോദിക്കൂ (ഉദാ: കുരുമുളക് സബ്സിഡി, പി.എം കിസാൻ, വിള രോഗങ്ങൾ)...",
    eligibilityTitle: "നിങ്ങളുടെ അർഹത പരിശോധിക്കുക",
    eligibilityDesc: "ഭൂമിയുടെ അളവും വിളകളും നൽകി നിങ്ങൾക്ക് ലഭിക്കുന്ന സബ്സിഡികൾ കണ്ടെത്തൂ.",
    chatTitle: "കൃഷിമിത്ര എ.ഐ സഹായി",
    chatPlaceholder: "മലയാളത്തിലോ ഇംഗ്ലീഷിലോ ചോദിക്കൂ...",
    chatWelcome: "നമസ്കാരം! ഞാൻ കൃഷിമിത്ര എ.ഐ. കേരളത്തിലെയും കേന്ദ്രത്തിലെയും എല്ലാ കാർഷിക പദ്ധതികളെക്കുറിച്ചും സബ്സിഡികളെക്കുറിച്ചും ചോദിക്കാം.",
    allSchemes: "എല്ലാ പദ്ധതികളും",
    paddy: "നെല്ല്",
    coconut: "തെങ്ങ്",
    pepper: "കുരുമുളക്",
    cardamom: "ഏലം",
    banana: "വാഴ",
    dairy: "ക്ഷീരവികസനം"
  }
};

document.addEventListener("DOMContentLoaded", () => {
  setupLanguageToggle();
  setupVoiceInput();
  setupHeroSearchEnter();
  loadSchemesList();
  setupEligibilityForm();
  setupChatWidget();
});

function setupHeroSearchEnter() {
  const inp = document.getElementById("globalSearchInput");
  if (inp) {
    inp.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        e.preventDefault();
        performSearch();
      }
    });
  }
}

function toggleLanguage() {
  currentLang = currentLang === 'en' ? 'ml' : 'en';
  const langLabel = document.getElementById("langToggleLabel");
  if (langLabel) {
    langLabel.textContent = currentLang === 'en' ? 'മലയാളം' : 'English';
  } else {
    const btn = document.getElementById("langToggleBtn");
    if (btn) btn.textContent = currentLang === 'en' ? 'മലയാളം' : 'English';
  }
  
  const dict = I18N[currentLang];
  const badgeEl = document.getElementById("heroBadgeText");
  if (badgeEl) badgeEl.textContent = dict.heroBadge;
  const heroTitleEl = document.getElementById("heroTitle");
  if (heroTitleEl) heroTitleEl.innerHTML = dict.heroTitleHtml;
  const heroDescEl = document.getElementById("heroDesc");
  if (heroDescEl) heroDescEl.textContent = dict.heroDesc;
  const searchInp = document.getElementById("globalSearchInput");
  if (searchInp) searchInp.placeholder = dict.searchPlaceholder;
  const eligEl = document.getElementById("eligibilityCardTitle");
  if (eligEl) eligEl.textContent = dict.eligibilityTitle;
  const chatTitleEl = document.getElementById("chatTitleText");
  if (chatTitleEl) chatTitleEl.textContent = dict.chatTitle;
  const chatInputEl = document.getElementById("chatInputField");
  if (chatInputEl) chatInputEl.placeholder = dict.chatPlaceholder;
  
  if (document.getElementById("schemesListContainer")) {
    loadSchemesList();
  }
}

function setupLanguageToggle() {
  const btn = document.getElementById("langToggleBtn");
  if (btn) btn.addEventListener("click", toggleLanguage);
}

// Voice Recognition (Web Speech API)
function setupVoiceInput() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const voiceBtn = document.getElementById("voiceSearchBtn");
  
  if (!SpeechRecognition) {
    if (voiceBtn) voiceBtn.title = "Voice recognition not supported in this browser";
    return;
  }
  
  recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  
  recognition.onstart = () => {
    isRecording = true;
    voiceBtn.classList.add("recording");
  };
  
  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    document.getElementById("globalSearchInput").value = transcript;
    performSearch(transcript);
  };
  
  recognition.onerror = (e) => {
    console.warn("Speech recognition error:", e);
    isRecording = false;
    voiceBtn.classList.remove("recording");
  };
  
  recognition.onend = () => {
    isRecording = false;
    voiceBtn.classList.remove("recording");
  };
  
  voiceBtn.addEventListener("click", () => {
    if (isRecording) {
      recognition.stop();
    } else {
      recognition.lang = currentLang === 'ml' ? 'ml-IN' : 'en-IN';
      recognition.start();
    }
  });
}

// Load Schemes List
async function loadSchemesList(crop = '', district = '') {
  const container = document.getElementById("schemesListContainer");
  container.innerHTML = `<div style="text-align:center; padding: 2rem; color: #64748b;">Loading schemes from official registry...</div>`;
  
  let url = `/api/schemes/?`;
  if (crop) url += `crop=${encodeURIComponent(crop)}&`;
  if (district) url += `district=${encodeURIComponent(district)}&`;
  
  try {
    const resp = await fetch(url);
    const data = await resp.json();
    
    if (!data.schemes || data.schemes.length === 0) {
      container.innerHTML = `
        <div style="background: white; padding: 2rem; border-radius: 14px; text-align: center; border: 1px solid #e2e8f0;">
          <p style="font-weight: 600; color: #64748b;">No schemes found matching the selected filter.</p>
        </div>`;
      return;
    }
    
    // Client-side deduplication by scheme ID / name
    const uniqueSchemes = [];
    const seenSchemeIds = new Set();
    for (const s of data.schemes) {
      const key = (s.id || s.name || "").trim().toLowerCase();
      if (!seenSchemeIds.has(key)) {
        seenSchemeIds.add(key);
        uniqueSchemes.push(s);
      }
    }

    container.innerHTML = uniqueSchemes.map(s => {
      const cropsList = Array.isArray(s.crops) ? s.crops : (typeof s.crops === 'string' ? s.crops.replace(/^\{|\}$/g, '').split(',').map(c => c.trim().replace(/^"|"$/g, '')).filter(Boolean) : []);
      const docsList = Array.isArray(s.required_documents) ? s.required_documents : (typeof s.required_documents === 'string' ? s.required_documents.replace(/^\{|\}$/g, '').split(',').map(d => d.trim().replace(/^"|"$/g, '')).filter(Boolean) : []);

      return `
      <div class="scheme-card" id="scheme-${s.id}">
        <div class="scheme-card-header">
          <h3 class="scheme-card-title">${currentLang === 'ml' && s.malayalam_name ? s.malayalam_name : s.name}</h3>
          <span class="badge ${s.status === 'ACTIVE' ? 'badge-active' : 'badge-pending'}">${s.status}</span>
        </div>
        <p style="font-size: 0.9rem; color: #475569;">${s.department} &bull; ${s.level} Level</p>
        <div class="scheme-benefit-highlight">
          <strong>Benefit:</strong> ${s.benefits_summary}
        </div>
        <div class="scheme-meta">
          <span><strong>Eligible Crops:</strong> ${cropsList.length ? cropsList.join(', ') : 'Allied Crops'}</span>
          <span><strong>Verified:</strong> ${s.last_verified || 'Pending'}</span>
        </div>
        <div style="margin-top: 0.65rem; padding: 0.5rem 0.75rem; background: #f8fafc; border: 1px dashed #cbd5e1; border-radius: 8px; font-size: 0.8rem; color: #334155;">
          <strong style="color: #0f172a;">📄 ${currentLang === 'ml' ? 'ആവശ്യമായ രേഖകൾ:' : 'Required Documents:'}</strong>
          ${docsList.length ? docsList.join(" • ") : "Aadhaar Card • Current Land Tax Receipt • Bank Passbook"}
        </div>
        <div style="margin-top: 1rem; display: flex; gap: 0.75rem;">
          ${s.portal_url ? `<a href="${s.portal_url}" target="_blank" style="font-size: 0.85rem; font-weight: 700; color: #059669; text-decoration: none;">Apply on Official Portal &rarr;</a>` : ''}
          <button onclick="askAboutScheme('${escape(s.name)}')" style="background:none; border:none; color: #4338ca; font-size: 0.85rem; font-weight: 700; cursor: pointer;">Ask KrishiMitra AI</button>
        </div>
      </div>
    `;
    }).join("");
    
  } catch (err) {
    container.innerHTML = `<div style="color: red; padding: 1rem;">Failed to load schemes: ${err}</div>`;
  }
}

function filterByCrop(cropName, btnElem) {
  document.querySelectorAll(".pill").forEach(p => p.classList.remove("active"));
  if (btnElem) {
    btnElem.classList.add("active");
  } else {
    const matchingPill = document.querySelector(`.pill[data-crop="${cropName}"]`);
    if (matchingPill) matchingPill.classList.add("active");
  }
  loadSchemesList(cropName);
}

function selectCropCard(cropName, cardElem) {
  document.querySelectorAll(".crop-photo-card").forEach(c => c.classList.remove("active"));
  if (cardElem) cardElem.classList.add("active");
  filterByCrop(cropName, null);
  const schemesSection = document.getElementById("schemesSection");
  if (schemesSection) {
    schemesSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function quickPopularSearch(text) {
  const inp = document.getElementById("globalSearchInput");
  if (inp) inp.value = text;
  performSearch(text);
}

function focusAssistant() {
  const sec = document.getElementById("assistantSection");
  if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'center' });
  const chatInput = document.getElementById("chatInputField");
  if (chatInput) setTimeout(() => chatInput.focus(), 350);
}

function showDiseasePendingNotice() {
  const toast = document.getElementById("diseasePendingToast");
  if (toast) {
    toast.style.display = "flex";
  }
}

// Search
function performSearch(query) {
  if (!query) query = document.getElementById("globalSearchInput").value.trim();
  if (!query) return;
  
  // Submit to chat assistant & scroll smoothly to show reply
  addChatMessage(query, 'user');
  queryAssistant(query);
  focusAssistant();
}

// Eligibility Checker
function setupEligibilityForm() {
  const form = document.getElementById("eligibilityForm");
  if (!form) return;
  
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const resultBox = document.getElementById("eligibilityResultBox");
    resultBox.style.display = "block";
    resultBox.innerHTML = `<div style="padding: 1rem; text-align: center; color: #64748b;">Evaluating schemes against your profile...</div>`;
    
    const payload = {
      district: document.getElementById("elDistrict").value,
      farmer_type: document.getElementById("elFarmerType").value,
      total_land_acres: parseFloat(document.getElementById("elLandAcres").value) || 1.0,
      primary_crops: [document.getElementById("elCrop").value],
      annual_income: 150000.0,
      caste_category: document.getElementById("elCategory").value
    };
    
    try {
      const resp = await fetch("/api/eligibility/evaluate/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      const data = await resp.json();
      const res = data.result;
      
      // Deduplicate schemes by ID / name
      const uniqueEligible = [];
      const seenEligibleIds = new Set();
      for (const s of (res.eligible_schemes || [])) {
        const key = (s.scheme_id || s.scheme_name || "").trim().toLowerCase();
        if (!seenEligibleIds.has(key)) {
          seenEligibleIds.add(key);
          uniqueEligible.push(s);
        }
      }

      if (uniqueEligible.length === 0) {
        resultBox.innerHTML = `
          <div style="background: #fef2f2; border: 1px solid #fecaca; padding: 1rem; border-radius: 8px; color: #991b1b; font-size: 0.9rem;">
            No direct matches found. Please consult your local Krishi Bhavan for customized local-body projects.
          </div>`;
        return;
      }
      
      resultBox.innerHTML = `
        <div style="background: #f0fdf4; border: 1px solid #86efac; padding: 1rem; border-radius: 8px; margin-bottom: 0.75rem;">
          <h4 style="color: #166534; font-weight: 700; margin-bottom: 0.25rem;">You qualify for ${uniqueEligible.length} Verified Scheme(s)!</h4>
          <p style="font-size: 0.85rem; color: #15803d;">Matched criteria: Landholding, District notification, and Crops.</p>
        </div>
        ${uniqueEligible.map(s => `
          <div style="background: white; border: 1px solid #cbd5e1; border-radius: 8px; padding: 1rem; margin-bottom: 0.75rem;">
            <div style="font-weight: 700; color: #064e3b; font-size: 0.95rem;">${s.scheme_name}</div>
            <div style="font-size: 0.85rem; color: #059669; font-weight: 600; margin: 0.25rem 0;">${s.estimated_benefit}</div>
            <div style="font-size: 0.8rem; color: #475569;"><strong>Required:</strong> ${Array.isArray(s.required_documents) ? s.required_documents.join(", ") : (s.required_documents || 'Aadhaar Card, Land Tax Receipt, Bank Passbook')}</div>
            <a href="${s.official_application_portal}" target="_blank" style="display:inline-block; margin-top: 0.5rem; font-size: 0.8rem; font-weight: 700; color: #4338ca; text-decoration: none;">Apply Online &rarr;</a>
          </div>
        `).join("")}
      `;
    } catch (err) {
      resultBox.innerHTML = `<div style="color: red;">Error: ${err}</div>`;
    }
  });
}

// Multi-turn Conversational Memory
let conversationHistory = [];

// Chat Assistant Widget Setup
function setupChatWidget() {
  const sendBtn = document.getElementById("chatSendBtn");
  const input = document.getElementById("chatInputField");
  const expandBtn = document.getElementById("chatExpandBtn");
  
  if (expandBtn) {
    expandBtn.addEventListener("click", () => {
      const chatWin = document.querySelector(".chat-window");
      if (chatWin) {
        chatWin.classList.toggle("chat-expanded");
        const isExp = chatWin.classList.contains("chat-expanded");
        expandBtn.textContent = isExp ? "✕ Close Wide View" : "⛶ Wide View";
      }
    });
  }

  if (!sendBtn || !input) return;
  
  sendBtn.addEventListener("click", () => {
    const text = input.value.trim();
    if (!text) return;
    input.value = "";
    addChatMessage(text, 'user');
    queryAssistant(text);
  });
  
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      sendBtn.click();
    }
  });
}

function renderBotMessageHtml(text) {
  if (!text) return "";

  // 1. Extract and preserve mermaid blocks
  const mermaidBlocks = [];
  let processed = text.replace(/```mermaid([\s\S]*?)```/g, (match, code) => {
    const idx = mermaidBlocks.length;
    mermaidBlocks.push(code.trim());
    return `%%%MERMAID_${idx}%%%`;
  });

  // 2. Headings
  processed = processed.replace(/^### (.*$)/gim, '<h3>$1</h3>');
  processed = processed.replace(/^#### (.*$)/gim, '<h4>$1</h4>');

  // Bold
  processed = processed.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
  
  // Links [text](url) -> Button or Link
  processed = processed.replace(/\[([^\]]+)\]\((https?:\/\/[^\)]+)\)/g, (match, label, url) => {
    if (label.includes("അപേക്ഷിക്കൂ") || label.includes("Apply Online") || label.includes("Portal")) {
      return `<a href="${url}" target="_blank" rel="noopener noreferrer" class="portal-apply-btn">${label}</a>`;
    }
    return `<a href="${url}" target="_blank" rel="noopener noreferrer" style="color:#059669; font-weight:700;">${label}</a>`;
  });

  // Horizontal rules
  processed = processed.replace(/^---$/gim, '<hr style="border:none; border-top:1px dashed #cbd5e1; margin:1rem 0;">');

  // Line breaks
  processed = processed.replace(/\n/g, '<br>');

  // 3. Re-inject mermaid blocks
  mermaidBlocks.forEach((code, idx) => {
    const htmlBlock = `
      <div class="mermaid-wrapper">
        <div class="mermaid">${code}</div>
      </div>
    `;
    processed = processed.replace(`%%%MERMAID_${idx}%%%`, htmlBlock);
  });

  return processed;
}

function addChatMessage(content, sender, isRawHtml = false) {
  const container = document.getElementById("chatMessagesContainer");
  const msgDiv = document.createElement("div");
  msgDiv.className = `message message-${sender}`;
  
  if (isRawHtml) {
    msgDiv.innerHTML = content;
  } else {
    msgDiv.innerHTML = renderBotMessageHtml(content);
  }
  
  container.appendChild(msgDiv);
  container.scrollTop = container.scrollHeight;

  // Render Mermaid diagrams dynamically if available
  if (sender === 'bot' && window.mermaid) {
    try {
      const mermaidElements = msgDiv.querySelectorAll('.mermaid');
      if (mermaidElements.length > 0) {
        window.mermaid.run({ nodes: mermaidElements });
      }
    } catch (err) {
      console.warn("Mermaid rendering warning:", err);
    }
  }
}

async function queryAssistant(query) {
  const container = document.getElementById("chatMessagesContainer");
  
  // Track user message in conversation history
  conversationHistory.push({ role: 'user', content: query });

  // Loading placeholder
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "message message-bot";
  loadingDiv.id = "chatLoadingMsg";
  loadingDiv.innerHTML = currentLang === 'ml' 
    ? "🌾 ഔദ്യോഗിക സർക്കാർ മാർഗ്ഗരേഖകൾ പരിശോധിക്കുന്നു..." 
    : "🌾 Consulting verified government scheme orders & guidelines...";
  container.appendChild(loadingDiv);
  container.scrollTop = container.scrollHeight;
  
  try {
    const resp = await fetch("/api/chat/ask/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ 
        query: query, 
        language: currentLang,
        history: conversationHistory.slice(-8)
      })
    });
    const data = await resp.json();
    loadingDiv.remove();
    
    if (data.status === "success") {
      const res = data.response;
      
      // Save assistant answer in history for continuous conversation
      conversationHistory.push({ role: 'assistant', content: res.answer });
      
      let formattedHtml = renderBotMessageHtml(res.answer);
      
      if (res.citations && res.citations.length > 0) {
        formattedHtml += `<div class="citation-box"><strong>🏛️ Official Government Citations:</strong><br>`;
        formattedHtml += res.citations.map(c => `
          &bull; <strong>${c.scheme_name}</strong>: ${c.source_document} (Page ${c.page_number}) &mdash; <a href="${c.source_url}" target="_blank" style="color:#059669; font-weight:700;">Verified Document</a> (Updated: ${c.verified_at})
        `).join("<br>");
        formattedHtml += `</div>`;
      }
      
      addChatMessage(formattedHtml, 'bot', true);
    } else {
      addChatMessage("ക്ഷമിക്കണം, വിവരങ്ങൾ കണ്ടെത്താനായില്ല. ദയവായി വീണ്ടും ശ്രമിക്കുക.", 'bot');
    }
  } catch (err) {
    loadingDiv.remove();
    addChatMessage(`Connection error: ${err}`, 'bot');
  }
}

function askAboutScheme(schemeName) {
  const query = `What are the eligibility conditions and benefits for ${unescape(schemeName)}?`;
  addChatMessage(query, 'user');
  queryAssistant(query);
  document.getElementById("chatInputField").scrollIntoView({ behavior: 'smooth' });
}

// --- DEMO / SCREENSHOT HOOK ---
window.__DEMO_MODE_ATTACHED__ = true;
window.addEventListener("DOMContentLoaded", () => {
  const params = new URLSearchParams(window.location.search);
  if (params.get("chat") === "1") {
    setTimeout(() => {
      const container = document.getElementById("chatMessagesContainer");
      if (container) {
        container.innerHTML = `
          <div class="message message-user" style="margin-bottom: 0.75rem; text-align: right;">
            <div style="display: inline-block; background: #2563eb; color: white; padding: 0.6rem 0.9rem; border-radius: 12px; font-size: 0.85rem; max-width: 85%; text-align: left;">
              നെല്ലിനുള്ള പ്രധാന സബ്സിഡികളും ആനുകൂല്യങ്ങളും എന്തൊക്കെയാണ്? (What are the major paddy subsidies in Kerala?)
            </div>
          </div>
          <div class="message message-bot" style="margin-bottom: 0.75rem;">
            <div style="display: inline-block; background: #f8fafc; border: 1px solid #e2e8f0; color: #1e293b; padding: 0.75rem 1rem; border-radius: 12px; font-size: 0.82rem; line-height: 1.5; max-width: 95%;">
              <div style="font-weight: 700; color: #15803d; margin-bottom: 0.4rem;">🌾 കൃഷിമിത്ര എ.ഐ കാർഷിക ഉപദേശം (KrishiMitra AI Advisory)</div>
              കേരള കൃഷി വികസന കർഷക ക്ഷേമ വകുപ്പിന്റെ ഔദ്യോഗിക ഉത്തരവുകൾ (G.O. Guidelines) പ്രകാരം നെൽകർഷകർക്ക് ലഭ്യമാകുന്ന പ്രധാന ആനുകൂല്യങ്ങൾ:<br><br>
              <strong>1. റോയൽറ്റി ധനസഹായം (Paddy Land Royalty)</strong>: നിലവിൽ കൃഷി ചെയ്യുന്ന ഉടമകൾക്കും കർഷകർക്കും ഹെക്ടറിന് <strong>₹5,500</strong> നിരക്കിൽ ബാങ്ക് അക്കൗണ്ടിലേക്ക് നേരിട്ട് DBT ആയി ലഭിക്കുന്നു.<br>
              <strong>2. സുഭിക്ഷ കേരളം തരിശുരഹിത പദ്ധതി</strong>: തരിശുഭൂമിയിലെ നെൽകൃഷിക്ക് ഹെക്ടറിന് <strong>₹40,000</strong> വരെ ഉൽപ്പാദന ധനസഹായം.<br>
              <strong>3. സസ്യസംരക്ഷണ സഹായം (AIMS)</strong>: കീടരോഗ പ്രതിരോധ മരുന്നുകൾക്ക് ഹെക്ടറിന് <strong>₹1,500</strong> സബ്സിഡി.<br><br>
              <em>ആവശ്യമായ രേഖകൾ:</em> നടപ്പുസാമ്പത്തിക വർഷത്തെ കരം അടച്ച രസീത്, ആധാർ കാർഡ്, ബാങ്ക് പാസ്ബുക്ക്. AIMS പോർട്ടൽ (aims.kerala.gov.in) വഴിയോ കൃഷിഭവൻ വഴിയോ അപേക്ഷിക്കാം.
            </div>
          </div>
        `;
        container.scrollTop = container.scrollHeight;
      }
    }, 400);
  }
});
