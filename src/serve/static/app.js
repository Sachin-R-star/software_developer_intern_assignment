// ==========================================================================
// FINOSAURAS TERMINAL — FRONTEND CLIENT SCRIPT
// Real-time Concall Ingestion, Verification & Financial Intelligence
// ==========================================================================

let socket = null;
let currentSummary = null;
let summariesMap = new Map();
let masterDirectory = [];
let wsAttempts = 0;
let pollingInterval = null;
let activeSectorFilter = "ALL";
let searchQuery = "";

// Sector dictionary mapping & normalization
const SECTOR_MAP = {
    "INFY": "Information Technology",
    "TCS": "Information Technology",
    "WIPRO": "Information Technology",
    "HCLTECH": "Information Technology",
    "TECHM": "Information Technology",
    "LTIM": "Information Technology",
    "ICICIBANK": "Banking & Financial Services",
    "HDFCBANK": "Banking & Financial Services",
    "SBIN": "Banking & Financial Services",
    "KOTAKBANK": "Banking & Financial Services",
    "AXISBANK": "Banking & Financial Services",
    "BAJFINANCE": "Banking & Financial Services",
    "BAJAJFINSV": "Banking & Financial Services",
    "SUNPHARMA": "Pharmaceuticals & Healthcare",
    "DRREDDY": "Pharmaceuticals & Healthcare",
    "CIPLA": "Pharmaceuticals & Healthcare",
    "APOLLOHOSP": "Pharmaceuticals & Healthcare",
    "DIVISLAB": "Pharmaceuticals & Healthcare",
    "MARUTI": "Automobile & Manufacturing",
    "TATAMOTORS": "Automobile & Manufacturing",
    "M&M": "Automobile & Manufacturing",
    "BAJAJ-AUTO": "Automobile & Manufacturing",
    "HEROMOTOCO": "Automobile & Manufacturing",
    "EICHERMOT": "Automobile & Manufacturing",
    "RELIANCE": "Conglomerate & Energy",
    "NTPC": "Energy & Power",
    "POWERGRID": "Energy & Power",
    "ONGC": "Energy & Power",
    "COALINDIA": "Energy & Power",
    "BPCL": "Energy & Power",
    "ITC": "FMCG & Consumer",
    "HINDUNILVR": "FMCG & Consumer",
    "NESTLEIND": "FMCG & Consumer",
    "BRITANNIA": "FMCG & Consumer",
    "TITAN": "FMCG & Consumer",
    "ASIANPAINT": "FMCG & Consumer",
    "TATASTEEL": "Metals & Mining",
    "JSWSTEEL": "Metals & Mining",
    "HINDALCO": "Metals & Mining",
    "BHARTIARTL": "Telecommunications",
    "LT": "Infrastructure & Engineering",
    "ULTRACEMCO": "Infrastructure & Materials",
    "GRASIM": "Infrastructure & Materials",
    "ADANIENT": "Conglomerate & Infra",
    "ADANIPORTS": "Infrastructure & Logistics",
    "ZOMATO": "New-Age Tech & Consumer"
};

function getCompanySector(sum) {
    if (sum && sum.sector && sum.sector !== "None" && String(sum.sector).trim()) {
        return sum.sector;
    }
    const sym = (sum.nse_symbol || sum.scrip_code || "").toUpperCase();
    if (SECTOR_MAP[sym]) return SECTOR_MAP[sym];
    const name = (sum.company || "").toLowerCase();
    if (name.includes("technol") || name.includes("infosys") || name.includes("tata consultancy") || name.includes("wipro") || name.includes("tcs") || name.includes("hcl")) return "Information Technology";
    if (name.includes("bank") || name.includes("financial") || name.includes("finserv")) return "Banking & Financial Services";
    if (name.includes("pharma") || name.includes("laborator") || name.includes("health") || name.includes("reddy") || name.includes("cipla")) return "Pharmaceuticals & Healthcare";
    if (name.includes("motor") || name.includes("maruti") || name.includes("auto") || name.includes("mahindra")) return "Automobile & Manufacturing";
    if (name.includes("reliance") || name.includes("energy") || name.includes("petro") || name.includes("power") || name.includes("ntpc") || name.includes("ongc")) return "Energy & Power";
    if (name.includes("unilever") || name.includes("itc") || name.includes("nestle") || name.includes("titan") || name.includes("fmcg") || name.includes("paint")) return "FMCG & Consumer";
    if (name.includes("steel") || name.includes("metal") || name.includes("mining") || name.includes("hindalco") || name.includes("jsw")) return "Metals & Mining";
    if (name.includes("airtel") || name.includes("telecom") || name.includes("bharti")) return "Telecommunications";
    if (name.includes("toubro") || name.includes("infra") || name.includes("engineer") || name.includes("cement")) return "Infrastructure & Engineering";
    return "General";
}

function getSectorShortLabel(secName) {
    const s = (secName || "").toLowerCase();
    if (s.includes("technol") || s.includes("it") || s.includes("software")) return "IT";
    if (s.includes("bank") || s.includes("financial")) return "Banking";
    if (s.includes("auto") || s.includes("motor")) return "Auto";
    if (s.includes("pharma") || s.includes("health")) return "Pharma";
    if (s.includes("energy") || s.includes("power") || s.includes("oil") || s.includes("petro")) return "Energy";
    if (s.includes("fmcg") || s.includes("consumer") || s.includes("food") || s.includes("retail")) return "FMCG";
    if (s.includes("metal") || s.includes("steel") || s.includes("mining")) return "Metals";
    if (s.includes("telecom") || s.includes("airtel")) return "Telecom";
    if (s.includes("infra") || s.includes("engineer") || s.includes("cement")) return "Infra";
    return "Equity";
}

function updateSectorCounts() {
    const all = Array.from(summariesMap.values());
    let itCount = 0, bankCount = 0, autoCount = 0, pharmaCount = 0, energyCount = 0, fmcgCount = 0, metalsCount = 0;
    all.forEach(s => {
        const sec = getCompanySector(s).toLowerCase();
        if (sec.includes("technol") || sec.includes("it")) itCount++;
        else if (sec.includes("bank") || sec.includes("financial")) bankCount++;
        else if (sec.includes("auto") || sec.includes("motor")) autoCount++;
        else if (sec.includes("pharma") || sec.includes("health")) pharmaCount++;
        else if (sec.includes("energy") || sec.includes("power") || sec.includes("oil") || sec.includes("conglomerate")) energyCount++;
        else if (sec.includes("fmcg") || sec.includes("consumer") || sec.includes("food")) fmcgCount++;
        else if (sec.includes("metal") || sec.includes("steel") || sec.includes("infra") || sec.includes("telecom")) metalsCount++;
    });
    const cAll = document.getElementById("count-all");
    const cIt = document.getElementById("count-it");
    const cBank = document.getElementById("count-banking");
    const cAuto = document.getElementById("count-auto");
    const cPharma = document.getElementById("count-pharma");
    const cEnergy = document.getElementById("count-energy");
    const cFmcg = document.getElementById("count-fmcg");
    const cMetals = document.getElementById("count-metals");
    if (cAll) cAll.innerText = `(${all.length})`;
    if (cIt) cIt.innerText = `(${itCount})`;
    if (cBank) cBank.innerText = `(${bankCount})`;
    if (cAuto) cAuto.innerText = `(${autoCount})`;
    if (cPharma) cPharma.innerText = `(${pharmaCount})`;
    if (cEnergy) cEnergy.innerText = `(${energyCount})`;
    if (cFmcg) cFmcg.innerText = `(${fmcgCount})`;
    if (cMetals) cMetals.innerText = `(${metalsCount})`;
}

// DOM Elements
const wsStatus = document.getElementById("ws-status");
const wsLabel = document.getElementById("ws-label");
const companiesList = document.getElementById("companies-list");
const liveEventsLog = document.getElementById("live-events-log");
const statCompanies = document.getElementById("stat-companies");
const statFilings = document.getElementById("stat-filings");
const companiesCount = document.getElementById("companies-count");
const detailEmpty = document.getElementById("detail-empty");
const summaryView = document.getElementById("summary-view");
const marketClock = document.getElementById("market-clock");
const searchInput = document.getElementById("company-search-input");
const sectorChips = document.getElementById("sector-chips");
const kpiMetricStrip = document.getElementById("kpi-metric-strip");
const sentimentFill = document.getElementById("detail-sentiment-fill");

// Detail DOM elements
const detailCompany = document.getElementById("detail-company");
const detailQuarter = document.getElementById("detail-quarter");
const detailSector = document.getElementById("detail-sector");
const detailSource = document.getElementById("detail-source");
const detailTone = document.getElementById("detail-tone");
const detailSymbol = document.getElementById("detail-symbol");
const detailScrip = document.getElementById("detail-scrip");
const detailDate = document.getElementById("detail-date");
const detailPdfLink = document.getElementById("detail-pdf-link");

const detailTldr = document.getElementById("detail-tldr");
const detailRisks = document.getElementById("detail-risks");
const detailSegments = document.getElementById("detail-segments");
const detailMetricsTable = document.getElementById("detail-metrics-table");
const detailCommentary = document.getElementById("detail-commentary");
const detailGuidance = document.getElementById("detail-guidance");
const detailQaList = document.getElementById("detail-qa-list");
const detailMarkdownText = document.getElementById("detail-markdown-text");
const detailJsonText = document.getElementById("detail-json-text");

// 1. Live IST Clock
function updateMarketClock() {
    try {
        const now = new Date();
        const options = { timeZone: "Asia/Kolkata", hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" };
        if (marketClock) {
            marketClock.innerText = now.toLocaleTimeString("en-IN", options) + " IST";
        }
    } catch (e) {
        if (marketClock) marketClock.innerText = new Date().toLocaleTimeString() + " IST";
    }
}
setInterval(updateMarketClock, 1000);
updateMarketClock();

// 2. HTTP Polling Fallback (For Serverless / Vercel)
function startHttpPolling() {
    if (pollingInterval) return;
    if (wsStatus) {
        wsStatus.className = "status-pill connected";
    }
    if (wsLabel) {
        wsLabel.innerText = "STREAM LIVE (10s)";
    }
    addLog("Operating in resilient serverless sync mode (10s cycle)", "info");
    pollingInterval = setInterval(async () => {
        try {
            const res = await fetch("/api/summaries");
            if (res.ok) {
                const list = await res.json();
                list.forEach(sum => {
                    summariesMap.set(`${sum.nse_symbol}_${sum.quarter}`, sum);
                });
                renderCompaniesList();
            }
        } catch (e) {}
    }, 10000);
}

// 3. Tab Switching
document.querySelectorAll(".s-tab").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".s-tab").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".s-pane").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        const tabId = btn.getAttribute("data-tab");
        const pane = document.getElementById(tabId);
        if (pane) pane.classList.add("active");
    });
});

// Mobile Segmented View Switcher (< 860px)
const mobileViewNav = document.getElementById("mobile-view-nav");
function setMobileView(viewClass) {
    if (window.innerWidth > 860) return;
    const colWatchlist = document.querySelector(".col-watchlist");
    const colIntelligence = document.querySelector(".col-intelligence");
    const colTelemetry = document.querySelector(".col-telemetry");

    [colWatchlist, colIntelligence, colTelemetry].forEach(col => {
        if (col) col.classList.remove("mobile-active");
    });

    const target = document.querySelector(`.${viewClass}`);
    if (target) target.classList.add("mobile-active");

    if (mobileViewNav) {
        mobileViewNav.querySelectorAll(".mvn-btn").forEach(btn => {
            if (btn.getAttribute("data-view") === viewClass) {
                btn.classList.add("active");
            } else {
                btn.classList.remove("active");
            }
        });
    }
}

if (mobileViewNav) {
    mobileViewNav.querySelectorAll(".mvn-btn").forEach(btn => {
        btn.addEventListener("click", () => {
            const viewClass = btn.getAttribute("data-view");
            setMobileView(viewClass);
        });
    });
}

// 4. Sector Filter Chips
if (sectorChips) {
    sectorChips.querySelectorAll(".chip").forEach(chip => {
        chip.addEventListener("click", () => {
            sectorChips.querySelectorAll(".chip").forEach(c => c.classList.remove("active"));
            chip.classList.add("active");
            activeSectorFilter = chip.getAttribute("data-sector") || "ALL";
            renderCompaniesList();
        });
    });
}

// 5. Search Filtering
if (searchInput) {
    searchInput.addEventListener("input", (e) => {
        searchQuery = (e.target.value || "").trim().toLowerCase();
        renderCompaniesList();
    });
}

// 6. Action Buttons
const copyJsonBtn = document.getElementById("copy-json-btn");
if (copyJsonBtn) {
    copyJsonBtn.addEventListener("click", () => {
        if (currentSummary) {
            navigator.clipboard.writeText(JSON.stringify(currentSummary, null, 2));
            showToast("Structured JSON schema copied to clipboard!");
        }
    });
}

const copyMdBtn = document.getElementById("copy-md-btn");
if (copyMdBtn) {
    copyMdBtn.addEventListener("click", () => {
        if (detailMarkdownText && detailMarkdownText.innerText) {
            navigator.clipboard.writeText(detailMarkdownText.innerText);
            showToast("Clean Markdown report copied to clipboard!");
        }
    });
}

function showToast(msg) {
    const existing = document.getElementById("term-toast");
    if (existing) existing.remove();

    const toast = document.createElement("div");
    toast.id = "term-toast";
    toast.innerText = msg;
    toast.style.position = "fixed";
    toast.style.bottom = "24px";
    toast.style.right = "24px";
    toast.style.background = "#10b981";
    toast.style.color = "#ffffff";
    toast.style.padding = "10px 18px";
    toast.style.borderRadius = "8px";
    toast.style.fontSize = "0.8rem";
    toast.style.fontWeight = "600";
    toast.style.boxShadow = "0 8px 24px rgba(0,0,0,0.5)";
    toast.style.zIndex = "9999";
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 2500);
}

// Trigger Manual Poll
const triggerPollBtn = document.getElementById("trigger-poll-btn");
if (triggerPollBtn) {
    triggerPollBtn.addEventListener("click", async () => {
        try {
            addLog("Executing manual exchange scan cycle (NSE & BSE)...", "info");
            await fetch("/api/watcher/trigger", { method: "POST" });
            showToast("Exchange scan triggered!");
        } catch (err) {
            console.error("Poll error:", err);
        }
    });
}

// Trigger On-Demand Backfill
const backfillBtn = document.getElementById("backfill-btn");
if (backfillBtn) {
    backfillBtn.addEventListener("click", async () => {
        const sel = document.getElementById("backfill-select");
        const symbol = sel ? sel.value : "INFY";
        try {
            addLog(`Scheduling on-demand concall backfill for ${symbol}...`, "warning");
            await fetch(`/api/backfill/${symbol}`, { method: "POST" });
            showToast(`Backfill initiated for ${symbol}`);
        } catch (err) {
            console.error("Backfill error:", err);
        }
    });
}

// 7. Real-time Console Log Stream
function addLog(text, type = "info") {
    if (!liveEventsLog) return;
    const item = document.createElement("div");
    item.className = `stream-line ${type}`;
    const time = new Date().toLocaleTimeString("en-IN", { hour12: false });
    item.innerText = `[${time}] ${text}`;
    liveEventsLog.prepend(item);
    if (liveEventsLog.children.length > 60) {
        liveEventsLog.removeChild(liveEventsLog.lastChild);
    }
}

// 8. WebSocket Connection
function connectWebSocket() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws`;

    if (wsStatus) wsStatus.className = "status-pill disconnected";
    if (wsLabel) wsLabel.innerText = "CONNECTING...";

    try {
        socket = new WebSocket(wsUrl);

        socket.onopen = () => {
            if (wsStatus) wsStatus.className = "status-pill connected";
            if (wsLabel) wsLabel.innerText = "STREAM LIVE";
            addLog("Connected to Real-Time Exchange WebSocket Feed", "success");
        };

        socket.onmessage = (event) => {
            try {
                const msg = JSON.parse(event.data);
                handleWsEvent(msg);
            } catch (e) {
                console.error("Error parsing WS message:", e);
            }
        };

        socket.onclose = () => {
            wsAttempts++;
            if (wsAttempts >= 2) {
                startHttpPolling();
            } else {
                if (wsStatus) wsStatus.className = "status-pill disconnected";
                if (wsLabel) wsLabel.innerText = "RECONNECTING...";
                setTimeout(connectWebSocket, 3000);
            }
        };

        socket.onerror = () => {
            wsAttempts++;
            if (wsAttempts >= 2) startHttpPolling();
        };
    } catch (e) {
        startHttpPolling();
    }
}

function handleWsEvent(msg) {
    const evt = msg.event;
    const data = msg.data || {};

    if (evt === "CONNECTED") {
        addLog("Exchange feed synchronizer active", "info");
    } else if (evt === "FILING_DETECTED") {
        addLog(`[${data.source}] Transcript detected: ${data.company} (${data.symbol}) [${data.quarter}]`, "warning");
        if (statFilings) statFilings.innerText = parseInt(statFilings.innerText || 0) + 1;
    } else if (evt === "AUDIO_ONLY_FILED") {
        addLog(`[${data.source}] Audio disclosure filed: ${data.company} (Transcript pending)`, "info");
        if (statFilings) statFilings.innerText = parseInt(statFilings.innerText || 0) + 1;
    } else if (evt === "EXTRACTION_COMPLETE") {
        addLog(`Cleaned ${data.page_count} pages (${data.char_count} chars) for ${data.company}`, "info");
    } else if (evt === "NEW_SUMMARY") {
        const sum = data.summary;
        addLog(`Summary synthesized for ${sum.company} (${sum.quarter})!`, "success");
        summariesMap.set(`${sum.nse_symbol}_${sum.quarter}`, sum);
        renderCompaniesList();
        selectCompany(sum);
    } else if (evt === "WATCHER_HEARTBEAT") {
        if (data.recent_filings_count && statFilings) {
            statFilings.innerText = data.recent_filings_count;
        }
    }
}

const SEARCH_SYNONYMS = {
    "sbi": ["sbin", "state bank", "state bank of india"],
    "state bank": ["sbin", "sbi"],
    "reliance": ["reliance", "ril", "reliance industries"],
    "ril": ["reliance", "ril"],
    "bajaj finance": ["bajfinance", "bajaj finance"],
    "bajaj fin": ["bajfinance", "bajaj finance"],
    "bajfinance": ["bajaj finance", "bajaj fin"],
    "bajaj": ["bajfinance", "bajaj-auto", "bajaj auto", "bajaj"],
    "tata": ["tcs", "tatamotors", "tatasteel", "titan"],
    "hdfc": ["hdfcbank", "hdfc bank"],
    "icici": ["icicibank", "icici bank"],
    "kotak": ["kotakbank", "kotak mahindra"],
    "airtel": ["bhartiartl", "bharti airtel"],
    "l&t": ["lt", "larsen & toubro", "larsen"],
    "lt": ["larsen & toubro", "larsen", "lt"],
    "m&m": ["m&m", "mahindra"],
    "mahindra": ["m&m", "mahindra & mahindra"]
};

function matchesSearchItem(item, q) {
    if (!q) return true;
    const comp = (item.company || "").toLowerCase();
    const sym = (item.nse_symbol || "").toLowerCase();
    const scrip = (item.scrip_code || "").toLowerCase();
    const qtr = (item.quarter || "").toLowerCase();
    const sec = (item.sector || (typeof getCompanySector === "function" ? getCompanySector(item) : "") || "").toLowerCase();

    if (comp.includes(q) || sym.includes(q) || scrip.includes(q) || qtr.includes(q) || sec.includes(q)) {
        return true;
    }

    for (const [key, aliases] of Object.entries(SEARCH_SYNONYMS)) {
        if (q.includes(key) || key.includes(q)) {
            for (const alias of aliases) {
                if (comp.includes(alias) || sym.includes(alias) || alias.includes(sym)) {
                    return true;
                }
            }
        }
    }
    return false;
}

// 9. Render Companies List with Search & Sector Filter
function renderCompaniesList() {
    if (!companiesList) return;
    companiesList.innerHTML = "";
    
    let list = Array.from(summariesMap.values());
    updateSectorCounts();
    if (statCompanies) statCompanies.innerText = list.length;
    if (companiesCount) companiesCount.innerText = list.length;

    // Apply Sector Filter
    if (activeSectorFilter !== "ALL") {
        const filter = activeSectorFilter.toLowerCase();
        list = list.filter(s => {
            const sec = getCompanySector(s).toLowerCase();
            if (filter === "it") return sec.includes("technol") || sec.includes("it");
            if (filter === "banking") return sec.includes("bank") || sec.includes("financial");
            if (filter === "auto") return sec.includes("auto") || sec.includes("motor");
            if (filter === "pharma") return sec.includes("pharma") || sec.includes("health");
            if (filter === "energy") return sec.includes("energy") || sec.includes("power") || sec.includes("oil") || sec.includes("conglomerate");
            if (filter === "fmcg") return sec.includes("fmcg") || sec.includes("consumer") || sec.includes("food");
            if (filter === "metals") return sec.includes("metal") || sec.includes("steel") || sec.includes("infra") || sec.includes("telecom") || sec.includes("engineer");
            return sec.includes(filter);
        });
    }

    // Apply Search Query with Synonyms
    if (searchQuery) {
        list = list.filter(s => matchesSearchItem(s, searchQuery));
    }

    // Sort list alphabetically by ticker symbol
    list.sort((a, b) => (a.nse_symbol || "").localeCompare(b.nse_symbol || ""));

    // Discover uningested matching securities from Master Directory
    let uningestedMatches = [];
    if (searchQuery && masterDirectory && masterDirectory.length > 0) {
        const existingSymbols = new Set(Array.from(summariesMap.values()).map(s => s.nse_symbol));
        uningestedMatches = masterDirectory.filter(m => 
            !existingSymbols.has(m.nse_symbol) && matchesSearchItem(m, searchQuery)
        );
    }

    if (list.length === 0 && uningestedMatches.length === 0) {
        companiesList.innerHTML = '<div style="padding: 1.5rem; text-align: center; color: var(--text-muted); font-size: 0.78rem;">No listed securities match current query.</div>';
        return;
    }

    // Render active concall summaries
    list.forEach(sum => {
        const card = document.createElement("div");
        card.className = "pro-company-card";
        if (currentSummary && currentSummary.nse_symbol === sum.nse_symbol && currentSummary.quarter === sum.quarter) {
            card.classList.add("active");
        }

        const score = sum.sentiment_score || 0;
        const scoreColor = score >= 0 ? "var(--accent-emerald)" : "var(--accent-rose)";
        const toneLabel = sum.management_tone || "Neutral";
        const scoreTxt = (score > 0 ? "+" : "") + score.toFixed(2);
        const srcBadgeClass = (sum.source === "BSE") ? "bse-tag" : "nse-tag";
        const secLabel = getSectorShortLabel(getCompanySector(sum));

        card.innerHTML = `
            <div class="pcc-top">
                <div class="pcc-ticker-row">
                    <span class="pcc-ticker">${sum.nse_symbol || sum.scrip_code}</span>
                    <span class="pcc-quarter">${sum.quarter}</span>
                </div>
                <div style="display: flex; gap: 4px; align-items: center;">
                    <span class="sector-tag">${secLabel}</span>
                    <span class="exchange-tag ${srcBadgeClass}">${sum.source || 'NSE'}</span>
                </div>
            </div>
            <div class="pcc-name" title="${sum.company}">${sum.company}</div>
            <div class="pcc-footer">
                <div class="pcc-sentiment-bar">
                    <span class="pcc-dot" style="background: ${scoreColor}; box-shadow: 0 0 6px ${scoreColor};"></span>
                    <span style="color: ${scoreColor}; font-weight: 700;">${toneLabel} (${scoreTxt})</span>
                </div>
                <span class="pcc-date">${sum.call_date || ''}</span>
            </div>
        `;

        card.addEventListener("click", () => {
            selectCompany(sum, true);
        });

        companiesList.appendChild(card);
    });

    // Render discovered uningested securities with 1-click Ingest
    if (uningestedMatches.length > 0) {
        const divider = document.createElement("div");
        divider.style.padding = "8px 12px";
        divider.style.fontSize = "0.68rem";
        divider.style.color = "var(--fin-ochre-light)";
        divider.style.fontWeight = "700";
        divider.style.borderTop = "1px solid var(--border-subtle)";
        divider.style.marginTop = "8px";
        divider.innerText = `AVAILABLE ON NSE/BSE FOR ON-DEMAND INGESTION (${uningestedMatches.length}):`;
        companiesList.appendChild(divider);

        uningestedMatches.forEach(mItem => {
            const discCard = document.createElement("div");
            discCard.className = "pro-company-card";
            discCard.style.border = "1px dashed rgba(245, 158, 11, 0.35)";
            discCard.style.background = "rgba(245, 158, 11, 0.03)";

            discCard.innerHTML = `
                <div class="pcc-top">
                    <div class="pcc-ticker-row">
                        <span class="pcc-ticker" style="color: var(--fin-ochre-light);">${mItem.nse_symbol}</span>
                        <span class="pcc-quarter">${mItem.cap || 'NSE/BSE'}</span>
                    </div>
                    <span class="sector-tag">${getSectorShortLabel(mItem.sector)}</span>
                </div>
                <div class="pcc-name" style="color: #cbd5e1;">${mItem.company}</div>
                <div class="pcc-footer" style="margin-top: 6px; justify-content: space-between; align-items: center;">
                    <span style="font-size: 0.65rem; color: var(--text-muted);">Scrip: ${mItem.scrip_code}</span>
                    <button class="ctrl-btn btn-primary" style="padding: 3px 8px; font-size: 0.65rem;" onclick="triggerDirectIngest('${mItem.nse_symbol}', event)">
                        ⚡ INGEST CONCALL
                    </button>
                </div>
            `;
            companiesList.appendChild(discCard);
        });
    }
}

// 10. Select Company & Render Intelligence Dashboard
function selectCompany(sum, userTriggered = false) {
    currentSummary = sum;
    renderCompaniesList(); // Refresh active state

    if (detailEmpty) detailEmpty.classList.add("hidden");
    if (summaryView) summaryView.classList.remove("hidden");

    if (userTriggered && window.innerWidth <= 860) {
        setMobileView("col-intelligence");
    }

    // Populate Headers
    if (detailCompany) detailCompany.innerText = sum.company;
    if (detailQuarter) detailQuarter.innerText = sum.quarter;
    if (detailSector) detailSector.innerText = getCompanySector(sum);
    if (detailSource) detailSource.innerText = sum.source || "NSE";
    if (detailSymbol) detailSymbol.innerText = sum.nse_symbol || "N/A";
    if (detailScrip) detailScrip.innerText = sum.scrip_code || "N/A";
    if (detailDate) detailDate.innerText = sum.call_date || "N/A";
    if (detailPdfLink) detailPdfLink.href = sum.source_url || "#";

    // Tone & Sentiment Meter
    const tone = sum.management_tone || "Neutral";
    const score = sum.sentiment_score ? sum.sentiment_score : 0;
    const scoreFormatted = (score > 0 ? `+${score.toFixed(2)}` : score.toFixed(2));
    if (detailTone) {
        detailTone.innerText = `${tone} (${scoreFormatted})`;
        detailTone.className = score >= 0 ? "sw-rating text-bullish" : "sw-rating text-cautious";
    }

    if (sentimentFill) {
        // Map -1.0..+1.0 to 10%..95%
        const pct = Math.max(10, Math.min(95, Math.round(((score + 1) / 2) * 100)));
        sentimentFill.style.width = `${pct}%`;
        sentimentFill.style.background = score >= 0 
            ? "linear-gradient(90deg, #10b981, #34d399)" 
            : "linear-gradient(90deg, #f59e0b, #ef4444)";
    }

    // Populate Top 4 KPI Metrics
    renderKpiCards(sum.key_metrics || []);

    // Populate TL;DR
    if (detailTldr) {
        detailTldr.innerHTML = (sum.tldr || []).map(b => `<li>${b}</li>`).join("");
    }

    // Populate Risks
    if (detailRisks) {
        detailRisks.innerHTML = (sum.risks || []).map(r => `<li>${r}</li>`).join("");
    }

    // Populate Segments
    if (detailSegments) {
        detailSegments.innerHTML = (sum.segment_performance || []).map(seg => `
            <div class="segment-item">
                <h4>${seg.segment}</h4>
                <p>${seg.notes}</p>
            </div>
        `).join("");
    }

    // Populate Key Metrics Table
    if (detailMetricsTable) {
        detailMetricsTable.innerHTML = (sum.key_metrics || []).map(km => `
            <tr>
                <td class="metric-title-cell">${km.metric}</td>
                <td class="metric-val-cell">${km.value}</td>
                <td class="metric-context-cell">${km.context}</td>
            </tr>
        `).join("");
    }

    // Populate Management Highlights
    if (detailCommentary) {
        detailCommentary.innerHTML = (sum.management_commentary || []).map(c => `<li>${c}</li>`).join("");
    }

    // Populate Guidance
    if (detailGuidance) {
        detailGuidance.innerHTML = (sum.guidance || []).map(g => `<li>${g}</li>`).join("");
    }

    // Populate Notable Q&A
    if (detailQaList) {
        detailQaList.innerHTML = (sum.notable_qa || []).map(qa => `
            <div class="qa-turn-card">
                <div class="qa-question-block">
                    <span class="qa-role-badge role-analyst">ANALYST</span>
                    <div>
                        <div class="qa-q-text">${qa.question}</div>
                        <div class="qa-asker-meta">Inquired by: ${qa.asked_by || 'Institutional Participant'}</div>
                    </div>
                </div>
                <div class="qa-answer-block">
                    <span class="qa-role-badge role-mgmt">MANAGEMENT</span>
                    <div class="qa-a-text">${qa.answer}</div>
                </div>
            </div>
        `).join("");
    }

    // Populate Raw JSON
    if (detailJsonText) {
        detailJsonText.innerText = JSON.stringify(sum, null, 2);
    }

    // Fetch or Generate Markdown View
    fetchMarkdown(sum.nse_symbol || sum.scrip_code);
}

// 11. Render Dynamic Top KPI Cards
function renderKpiCards(metrics) {
    if (!kpiMetricStrip) return;
    kpiMetricStrip.innerHTML = "";
    
    // Choose top 4 metrics
    const top = metrics.slice(0, 4);
    if (top.length === 0) {
        kpiMetricStrip.style.display = "none";
        return;
    }
    kpiMetricStrip.style.display = "grid";

    top.forEach(m => {
        const card = document.createElement("div");
        card.className = "kpi-card";
        card.innerHTML = `
            <div class="kpi-title">${m.metric}</div>
            <div class="kpi-value">${m.value}</div>
            <div class="kpi-context" title="${m.context}">${m.context}</div>
        `;
        kpiMetricStrip.appendChild(card);
    });
}

async function fetchMarkdown(symbol) {
    try {
        const res = await fetch(`/api/summaries/${symbol}/markdown`);
        if (res.ok) {
            const md = await res.text();
            if (detailMarkdownText) detailMarkdownText.innerText = md;
        }
    } catch (e) {
        if (detailMarkdownText) detailMarkdownText.innerText = "# Markdown report unavailable";
    }
}

// 12. App Initialization
async function initApp() {
    try {
        // Fetch Master Equities Directory
        try {
            const mRes = await fetch("/api/companies/master");
            if (mRes.ok) {
                masterDirectory = await mRes.json();
                populateBackfillSelect(masterDirectory);
            }
        } catch (me) {
            console.error("Master directory error:", me);
        }

        // Fetch Processed Concall Summaries
        const res = await fetch("/api/summaries");
        if (res.ok) {
            const list = await res.json();
            list.forEach(sum => {
                summariesMap.set(`${sum.nse_symbol}_${sum.quarter}`, sum);
            });
            renderCompaniesList();
            if (list.length > 0) {
                selectCompany(list[0]);
            }
        }
    } catch (err) {
        console.error("Init app error:", err);
    }
    connectWebSocket();
}

function populateBackfillSelect(companies) {
    const sel = document.getElementById("backfill-select");
    if (!sel || !companies || companies.length === 0) return;
    sel.innerHTML = "";
    const sorted = [...companies].sort((a, b) => a.company.localeCompare(b.company));
    sorted.forEach(c => {
        const opt = document.createElement("option");
        opt.value = c.nse_symbol;
        opt.innerText = `${c.nse_symbol} (${c.company})`;
        sel.appendChild(opt);
    });
}

window.triggerDirectIngest = async function(symbol, evt) {
    if (evt) evt.stopPropagation();
    try {
        addLog(`Scheduling on-demand concall ingestion for ${symbol} from exchange disclosures...`, "warning");
        await fetch(`/api/backfill/${symbol}`, { method: "POST" });
        showToast(`Backfill initiated for ${symbol}`);
    } catch (err) {
        console.error("Ingest error:", err);
    }
};

window.addEventListener("DOMContentLoaded", initApp);
