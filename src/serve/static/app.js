// Finosauras Real-time Concall Pipeline Frontend Client

let socket = null;
let currentSummary = null;
let summariesMap = new Map();
let wsAttempts = 0;
let pollingInterval = null;

function startHttpPolling() {
    if (pollingInterval) return;
    wsStatus.className = "status-pill connected";
    wsLabel.innerText = "LIVE (HTTP POLLING)";
    addLog("ℹ️ Operating in serverless mode — live sync active (10s)", "info");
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

// Tab Switching
document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".tab-pane").forEach(p => p.classList.remove("active"));
        btn.classList.add("active");
        const tabId = btn.getAttribute("data-tab");
        const pane = document.getElementById(tabId);
        if (pane) pane.classList.add("active");
    });
});

// Clipboard Actions
document.getElementById("copy-json-btn").addEventListener("click", () => {
    if (currentSummary) {
        navigator.clipboard.writeText(JSON.stringify(currentSummary, null, 2));
        alert("Summary JSON copied to clipboard!");
    }
});

document.getElementById("copy-md-btn").addEventListener("click", () => {
    if (detailMarkdownText) {
        navigator.clipboard.writeText(detailMarkdownText.innerText);
        alert("Markdown summary copied to clipboard!");
    }
});

// Trigger Poll Now
document.getElementById("trigger-poll-btn").addEventListener("click", async () => {
    try {
        addLog("⚡ Triggering manual exchange poll cycle...", "info");
        await fetch("/api/watcher/trigger", { method: "POST" });
    } catch (err) {
        console.error("Poll error:", err);
    }
});

// Trigger Backfill
document.getElementById("backfill-btn").addEventListener("click", async () => {
    const symbol = document.getElementById("backfill-select").value;
    try {
        addLog(`⏳ Triggered on-demand backfill for ${symbol}...`, "info");
        await fetch(`/api/backfill/${symbol}`, { method: "POST" });
    } catch (err) {
        console.error("Backfill error:", err);
    }
});

// Real-time Event Logger
function addLog(text, type = "info") {
    const item = document.createElement("div");
    item.className = `log-item ${type}`;
    const time = new Date().toLocaleTimeString();
    item.innerText = `[${time}] ${text}`;
    liveEventsLog.prepend(item);
    if (liveEventsLog.children.length > 50) {
        liveEventsLog.removeChild(liveEventsLog.lastChild);
    }
}

// WebSocket Connection
function connectWebSocket() {
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//${window.location.host}/ws`;

    wsStatus.className = "status-pill disconnected";
    wsLabel.innerText = "Connecting...";

    socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        wsStatus.className = "status-pill connected";
        wsLabel.innerText = "STREAM CONNECTED";
        addLog("✅ Connected to Real-Time Concall WebSocket Feed", "success");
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
            wsStatus.className = "status-pill disconnected";
            wsLabel.innerText = "Reconnecting...";
            addLog("⚠️ WebSocket disconnected. Reconnecting in 3s...", "warning");
            setTimeout(connectWebSocket, 3000);
        }
    };

    socket.onerror = (err) => {
        console.error("WebSocket error:", err);
    };
}

// Handle WebSocket Events
function handleWsEvent(msg) {
    const evt = msg.event;
    const data = msg.data || {};

    if (evt === "CONNECTED") {
        addLog("📡 Stream synchronization active", "info");
    } else if (evt === "FILING_DETECTED") {
        addLog(`🚨 [${data.source}] New Transcript: ${data.company} (${data.symbol}) [${data.quarter}]`, "warning");
        statFilings.innerText = parseInt(statFilings.innerText || 0) + 1;
    } else if (evt === "AUDIO_ONLY_FILED") {
        addLog(`🎙️ [${data.source}] Audio recording filed: ${data.company} (Transcript awaited)`, "info");
        statFilings.innerText = parseInt(statFilings.innerText || 0) + 1;
    } else if (evt === "EXTRACTION_COMPLETE") {
        addLog(`📄 Extracted ${data.page_count} pages (${data.char_count} chars) for ${data.company}`, "info");
    } else if (evt === "NEW_SUMMARY") {
        const sum = data.summary;
        addLog(`⚡ Summary ready for ${sum.company} (${sum.quarter})!`, "success");
        summariesMap.set(`${sum.nse_symbol}_${sum.quarter}`, sum);
        renderCompaniesList();
        selectCompany(sum);
    } else if (evt === "WATCHER_HEARTBEAT") {
        if (data.recent_filings_count) {
            statFilings.innerText = data.recent_filings_count;
        }
    }
}

// Render Companies List
function renderCompaniesList() {
    companiesList.innerHTML = "";
    const list = Array.from(summariesMap.values());
    statCompanies.innerText = list.length;
    companiesCount.innerText = list.length;

    if (list.length === 0) {
        companiesList.innerHTML = '<div class="empty-state">No concalls processed yet. Click Backfill above to fetch.</div>';
        return;
    }

    list.forEach(sum => {
        const card = document.createElement("div");
        card.className = "company-card";
        if (currentSummary && currentSummary.nse_symbol === sum.nse_symbol && currentSummary.quarter === sum.quarter) {
            card.classList.add("active");
        }

        const scoreColor = (sum.sentiment_score || 0) >= 0 ? "var(--accent-green)" : "var(--accent-red)";

        card.innerHTML = `
            <div class="card-top">
                <div class="card-title">${sum.company}</div>
                <div class="card-symbol">${sum.nse_symbol || sum.scrip_code}</div>
            </div>
            <div class="card-meta">
                <span class="pill-badge pill-quarter">${sum.quarter}</span>
                <span class="pill-badge pill-source">${sum.source}</span>
                <span style="color: ${scoreColor}; font-weight: 600;">${sum.management_tone || 'Neutral'} (${sum.sentiment_score ? (sum.sentiment_score > 0 ? '+' : '') + sum.sentiment_score.toFixed(2) : '0.00'})</span>
            </div>
        `;

        card.addEventListener("click", () => {
            selectCompany(sum);
        });

        companiesList.appendChild(card);
    });
}

// Select Company to view
function selectCompany(sum) {
    currentSummary = sum;
    renderCompaniesList(); // Refresh active state

    detailEmpty.classList.add("hidden");
    summaryView.classList.remove("hidden");

    // Populate Headers
    detailCompany.innerText = sum.company;
    detailQuarter.innerText = sum.quarter;
    detailSource.innerText = sum.source;
    detailSymbol.innerText = sum.nse_symbol || "N/A";
    detailScrip.innerText = sum.scrip_code || "N/A";
    detailDate.innerText = sum.call_date || "N/A";
    detailPdfLink.href = sum.source_url || "#";

    const tone = sum.management_tone || "Neutral";
    const score = sum.sentiment_score ? (sum.sentiment_score > 0 ? `+${sum.sentiment_score.toFixed(2)}` : sum.sentiment_score.toFixed(2)) : "0.00";
    detailTone.innerText = `${tone} (${score})`;

    // Populate TL;DR
    detailTldr.innerHTML = (sum.tldr || []).map(b => `<li>${b}</li>`).join("");

    // Populate Risks
    detailRisks.innerHTML = (sum.risks || []).map(r => `<li>${r}</li>`).join("");

    // Populate Segments
    detailSegments.innerHTML = (sum.segment_performance || []).map(seg => `
        <div class="segment-item">
            <h4>${seg.segment}</h4>
            <p>${seg.notes}</p>
        </div>
    `).join("");

    // Populate Key Metrics
    detailMetricsTable.innerHTML = (sum.key_metrics || []).map(km => `
        <tr>
            <td><strong>${km.metric}</strong></td>
            <td><code>${km.value}</code></td>
            <td>${km.context}</td>
        </tr>
    `).join("");

    // Populate Management Highlights
    detailCommentary.innerHTML = (sum.management_commentary || []).map(c => `<li>${c}</li>`).join("");

    // Populate Guidance
    detailGuidance.innerHTML = (sum.guidance || []).map(g => `<li>${g}</li>`).join("");

    // Populate Notable Q&A
    detailQaList.innerHTML = (sum.notable_qa || []).map(qa => `
        <div class="qa-item">
            <div class="qa-q">Q: ${qa.question}</div>
            <div class="qa-asker">Asked by: ${qa.asked_by}</div>
            <div class="qa-a"><strong>Management:</strong> ${qa.answer}</div>
        </div>
    `).join("");

    // Populate Raw JSON
    detailJsonText.innerText = JSON.stringify(sum, null, 2);

    // Fetch or Generate Markdown View
    fetchMarkdown(sum.nse_symbol || sum.scrip_code);
}

async function fetchMarkdown(symbol) {
    try {
        const res = await fetch(`/api/summaries/${symbol}/markdown`);
        if (res.ok) {
            const md = await res.text();
            detailMarkdownText.innerText = md;
        }
    } catch (e) {
        detailMarkdownText.innerText = "# Markdown view unavailable";
    }
}

// Initial Data Load
async function initApp() {
    try {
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

window.addEventListener("DOMContentLoaded", initApp);
