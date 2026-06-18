const API_BASE = "http://localhost:8000";
let pollingInterval = null;
let currentAuditId = null;

async function startAudit() {
  const urlInput = document.getElementById("urlInput").value.trim();
  const errorMsg = document.getElementById("errorMsg");
  const statusBar = document.getElementById("statusBar");
  const startBtn = document.getElementById("startBtn");
  const summarySection = document.getElementById("summarySection");

  // Reset UI
  errorMsg.classList.remove("visible");
  summarySection.classList.remove("visible");
  document.getElementById("pagesList").innerHTML = "";

  // Validate input
  if (!urlInput) {
    showError("Please enter a URL.");
    return;
  }

  if (!urlInput.startsWith("http")) {
    showError("URL must start with http:// or https://");
    return;
  }

  // Disable button
  startBtn.disabled = true;
  startBtn.textContent = "Starting...";
  statusBar.classList.add("visible");

  try {
    // POST /audit
    const response = await fetch(`${API_BASE}/audit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: urlInput })
    });

    if (!response.ok) {
      const err = await response.json();
      throw new Error(err.detail || "Failed to start audit");
    }

    const data = await response.json();
    const auditId = data.audit_id;
    currentAuditId = auditId;

    startBtn.textContent = "Running...";

    // Start polling for results
    pollingInterval = setInterval(() => {
      pollAudit(auditId);
    }, 3000);

  } catch (err) {
    showError(err.message);
    resetButton();
  }
}


async function pollAudit(auditId) {
  try {
    const response = await fetch(`${API_BASE}/audit/${auditId}`);
    const data = await response.json();

    if (data.status === "completed") {
      clearInterval(pollingInterval);
      renderResults(data);
      resetButton();
    } else if (data.status === "failed") {
      clearInterval(pollingInterval);
      showError(data.error || "Audit failed.");
      resetButton();
    }
    // if "pending" or "running" → keep polling

  } catch (err) {
    clearInterval(pollingInterval);
    showError("Could not fetch audit results.");
    resetButton();
  }
}


function renderResults(data) {
  const statusBar = document.getElementById("statusBar");
  const summarySection = document.getElementById("summarySection");

  statusBar.classList.remove("visible");

  // Helper function to set color based on value
  function updateCard(id, value) {
    const el = document.getElementById(id);
    el.textContent = value;
    // Remove old classes
    el.classList.remove("bad", "good");
    // If 0 issues, it's good (green). If > 0 issues, it's bad (red).
    if (value === 0) {
      el.classList.add("good");
    } else {
      el.classList.add("bad");
    }
  }

  // Fill summary cards
  document.getElementById("cardPagesCrawled").textContent = data.pages_crawled; // Always black
  document.getElementById("cardPagesCrawled").className = "number"; // Reset class just in case
  
  updateCard("cardMissingTitle", data.summary.missing_title);
  updateCard("cardMissingMeta", data.summary.missing_meta_description);
  updateCard("cardMultipleH1", data.summary.multiple_h1);
  updateCard("cardNoindex", data.summary.noindex_pages);
  updateCard("cardNon200", data.summary.non_200_pages);

  // Render pages list
  const pagesList = document.getElementById("pagesList");
  pagesList.innerHTML = "";

  data.pages.forEach((page, index) => {
    const isOk = page.status_code === 200;
    const issueCount = page.issues.length;

    const item = document.createElement("div");
    item.className = "page-item";
    item.innerHTML = `
      <div class="page-header" onclick="togglePage(${index})">
        <span class="page-url">${page.url}</span>
        <div class="page-meta">
          <span class="status-badge ${isOk ? 'status-200' : 'status-error'}">
            ${page.status_code || 'ERR'}
          </span>
          <span class="issue-count">${issueCount} issue${issueCount !== 1 ? 's' : ''}</span>
          <span class="chevron" id="chevron-${index}">▼</span>
        </div>
      </div>
      <div class="page-details" id="details-${index}">
        <div class="detail-grid">
          <div class="detail-item"><strong>Title Length:</strong> ${page.title_length} chars</div>
          <div class="detail-item"><strong>Meta Desc Length:</strong> ${page.meta_description_length} chars</div>
          <div class="detail-item"><strong>H1 Count:</strong> ${page.h1_count}</div>
          <div class="detail-item"><strong>Canonical:</strong> ${page.canonical_present ? '✅ Yes' : '❌ No'}</div>
          <div class="detail-item"><strong>Noindex:</strong> ${page.noindex ? '⚠️ Yes' : '✅ No'}</div>
          <div class="detail-item"><strong>Page Size:</strong> ${page.page_size_kb} KB</div>
          <div class="detail-item"><strong>Internal Links:</strong> ${page.internal_links}</div>
        </div>
        ${renderIssues(page.issues)}
      </div>
    `;
    pagesList.appendChild(item);
  });

  summarySection.classList.add("visible");
}


function renderIssues(issues) {
  if (!issues || issues.length === 0) {
    return `<p class="no-issues">✅ No issues found</p>`;
  }
  const tags = issues.map(i => `<span class="issue-tag">${i}</span>`).join("");
  return `
    <div class="issues-list">
      <p>Issues Detected:</p>
      ${tags}
    </div>
  `;
}


function togglePage(index) {
  const details = document.getElementById(`details-${index}`);
  const chevron = document.getElementById(`chevron-${index}`);
  details.classList.toggle("open");
  chevron.classList.toggle("open");
}


function showError(message) {
  const errorMsg = document.getElementById("errorMsg");
  errorMsg.textContent = "❌ " + message;
  errorMsg.classList.add("visible");
  document.getElementById("statusBar").classList.remove("visible");
}


function resetButton() {
  const startBtn = document.getElementById("startBtn");
  startBtn.disabled = false;
  startBtn.textContent = "Run Audit";
}

function downloadCSV() {
  if (!currentAuditId) return;
  window.location.href = `${API_BASE}/audit/${currentAuditId}/export`;
}
