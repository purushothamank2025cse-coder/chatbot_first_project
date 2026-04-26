/**
 * admin.js — Admin panel logic
 * Handles FAQ management and unanswered query review.
 */

const API_BASE = "/api";

// ── Load FAQs ─────────────────────────────────────────────────────────────────
async function loadFAQs() {
  const container = document.getElementById("faqList");
  container.innerHTML = '<p class="loading-text">Loading FAQs…</p>';

  try {
    const res  = await fetch(`${API_BASE}/faqs/`);
    const data = await res.json();

    if (!data.faqs || data.faqs.length === 0) {
      container.innerHTML = '<p class="empty-state">No FAQs yet. Add one using the form!</p>';
      return;
    }

    container.innerHTML = "";
    data.faqs.forEach((faq) => {
      container.appendChild(buildFAQItem(faq));
    });
  } catch (err) {
    container.innerHTML = '<p class="loading-text" style="color:#ef4444;">Failed to load FAQs.</p>';
  }
}

function buildFAQItem(faq) {
  const item = document.createElement("div");
  item.className = "faq-item";
  item.id = `faq-${faq.id}`;

  const content = document.createElement("div");
  content.className = "faq-content";
  content.innerHTML = `
    <div class="faq-q" title="${esc(faq.question)}">${esc(faq.question)}</div>
    <div class="faq-a"  title="${esc(faq.answer)}">${esc(faq.answer.substring(0, 80))}…</div>
    <div class="faq-tags">
      ${faq.keywords.slice(0, 5).map(k => `<span class="tag">${esc(k)}</span>`).join("")}
    </div>
  `;

  const btn = document.createElement("button");
  btn.className = "btn-danger";
  btn.textContent = "🗑 Delete";
  btn.onclick = () => deleteFAQ(faq.id);

  item.appendChild(content);
  item.appendChild(btn);
  return item;
}

// ── Add FAQ ───────────────────────────────────────────────────────────────────
async function addFAQ() {
  const question = document.getElementById("faqQuestion").value.trim();
  const answer   = document.getElementById("faqAnswer").value.trim();
  const rawKeys  = document.getElementById("faqKeywords").value.trim();
  const category = document.getElementById("faqCategory").value;
  const msgEl    = document.getElementById("faqMsg");

  if (!question || !answer) {
    showMsg(msgEl, "⚠️ Question and Answer are required.", "error");
    return;
  }

  const keywords = rawKeys
    ? rawKeys.split(",").map(k => k.trim()).filter(Boolean)
    : [];

  try {
    const res  = await fetch(`${API_BASE}/faqs/add/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ question, answer, keywords, category }),
    });
    const data = await res.json();

    if (res.ok) {
      showMsg(msgEl, "✅ FAQ added successfully!", "success");
      // Clear form
      ["faqQuestion","faqAnswer","faqKeywords"].forEach(id => {
        document.getElementById(id).value = "";
      });
      loadFAQs();
    } else {
      showMsg(msgEl, "❌ " + (data.error || "Failed to add FAQ."), "error");
    }
  } catch (err) {
    showMsg(msgEl, "❌ Network error.", "error");
  }
}

// ── Delete FAQ ────────────────────────────────────────────────────────────────
async function deleteFAQ(id) {
  if (!confirm("Delete this FAQ? This cannot be undone.")) return;

  try {
    const res = await fetch(`${API_BASE}/faqs/${id}/`, { method: "DELETE" });
    if (res.ok) {
      const el = document.getElementById(`faq-${id}`);
      if (el) el.remove();
    } else {
      alert("Failed to delete FAQ.");
    }
  } catch (err) {
    alert("Network error.");
  }
}

// ── Load Unanswered Queries ───────────────────────────────────────────────────
async function loadUnanswered() {
  const container = document.getElementById("unansweredList");
  container.innerHTML = '<p class="loading-text">Loading queries…</p>';

  try {
    const res  = await fetch(`${API_BASE}/unanswered/`);
    const data = await res.json();

    if (!data.queries || data.queries.length === 0) {
      container.innerHTML = '<p class="empty-state">🎉 No unanswered queries!</p>';
      return;
    }

    container.innerHTML = "";
    data.queries.forEach(q => container.appendChild(buildQueryItem(q)));
  } catch (err) {
    container.innerHTML = '<p class="loading-text" style="color:#ef4444;">Failed to load queries.</p>';
  }
}

function buildQueryItem(query) {
  const item = document.createElement("div");
  item.className = "query-item";
  item.id = `query-${query.id}`;

  const content = document.createElement("div");
  content.className = "query-content";
  content.innerHTML = `
    <div class="query-text">❓ ${esc(query.query_text)}</div>
    <div class="query-time">🕐 ${esc(query.timestamp)}</div>
  `;

  const actions = document.createElement("div");
  actions.style.display = "flex";
  actions.style.flexDirection = "column";
  actions.style.gap = "6px";

  const resolveBtn = document.createElement("button");
  resolveBtn.className = "btn-resolve";
  resolveBtn.textContent = "✓ Resolve";
  resolveBtn.onclick = () => resolveQuery(query.id);

  const useBtn = document.createElement("button");
  useBtn.className = "btn-sm";
  useBtn.textContent = "➕ Add FAQ";
  useBtn.onclick = () => prefillFAQ(query.query_text);

  actions.appendChild(resolveBtn);
  actions.appendChild(useBtn);

  item.appendChild(content);
  item.appendChild(actions);
  return item;
}

// ── Resolve query ─────────────────────────────────────────────────────────────
async function resolveQuery(id) {
  try {
    const res = await fetch(`${API_BASE}/unanswered/${id}/resolve/`, { method: "PATCH" });
    if (res.ok) {
      const el = document.getElementById(`query-${id}`);
      if (el) el.remove();
      const list = document.getElementById("unansweredList");
      if (!list.children.length) {
        list.innerHTML = '<p class="empty-state">🎉 No unanswered queries!</p>';
      }
    }
  } catch (err) {
    alert("Network error.");
  }
}

// ── Prefill FAQ form from an unanswered query ─────────────────────────────────
function prefillFAQ(text) {
  document.getElementById("faqQuestion").value = text;
  document.getElementById("faqAnswer").focus();
  document.querySelector(".admin-card").scrollIntoView({ behavior: "smooth" });
}

// ── Seed default FAQs ─────────────────────────────────────────────────────────
async function seedFAQs() {
  if (!confirm("This will insert default FAQs into MongoDB. Continue?")) return;

  try {
    const res  = await fetch(`${API_BASE}/seed/`, { method: "POST" });
    const data = await res.json();
    alert(data.message);
    loadFAQs();
  } catch (err) {
    alert("Seed failed.");
  }
}

// ── Utility ───────────────────────────────────────────────────────────────────
function esc(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function showMsg(el, msg, type) {
  el.textContent = msg;
  el.className   = `status-msg ${type}`;
  setTimeout(() => { el.textContent = ""; el.className = "status-msg"; }, 4000);
}

// ── Init ──────────────────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  loadFAQs();
  loadUnanswered();
});
