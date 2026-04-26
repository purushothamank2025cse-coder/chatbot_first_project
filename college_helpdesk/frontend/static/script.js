/**
 * script.js — College Helpdesk Chatbot frontend logic
 * Handles user input, API calls, and message rendering.
 */

const chatWindow = document.getElementById("chatWindow");
const userInput  = document.getElementById("userInput");
const sendBtn    = document.getElementById("sendBtn");

const API_BASE = "/api";

// ── Helpers ──────────────────────────────────────────────────────────────────

function now() {
  return new Date().toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
}

function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

// ── Render a single message bubble ───────────────────────────────────────────
function appendMessage(text, sender /* "user" | "bot" */) {
  const row = document.createElement("div");
  row.className = `message-row ${sender}`;

  const avatar = document.createElement("div");
  avatar.className = "msg-avatar";
  avatar.textContent = sender === "user" ? "👤" : "🎓";

  const bubbleWrap = document.createElement("div");

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;

  const ts = document.createElement("div");
  ts.className = "timestamp";
  ts.textContent = now();

  bubbleWrap.appendChild(bubble);
  bubbleWrap.appendChild(ts);

  row.appendChild(avatar);
  row.appendChild(bubbleWrap);

  chatWindow.appendChild(row);
  scrollToBottom();

  return row;
}

// ── Typing indicator ──────────────────────────────────────────────────────────
function showTyping() {
  const row = document.createElement("div");
  row.className = "message-row bot";
  row.id = "typingIndicator";

  const avatar = document.createElement("div");
  avatar.className = "msg-avatar";
  avatar.textContent = "🎓";

  const bubble = document.createElement("div");
  bubble.className = "bubble bot";

  const dots = document.createElement("div");
  dots.className = "typing-dots";
  dots.innerHTML = "<span></span><span></span><span></span>";

  bubble.appendChild(dots);
  row.appendChild(avatar);
  row.appendChild(bubble);

  chatWindow.appendChild(row);
  scrollToBottom();
}

function hideTyping() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
}

// ── Send a message ────────────────────────────────────────────────────────────
async function sendMessage() {
  const message = userInput.value.trim();
  if (!message) return;

  userInput.value = "";
  sendBtn.disabled = true;

  appendMessage(message, "user");
  showTyping();

  try {
    const res = await fetch(`${API_BASE}/chat/`, {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ message }),
    });

    const data = await res.json();
    hideTyping();

    if (res.ok) {
      appendMessage(data.bot_reply, "bot");
    } else {
      appendMessage("⚠️ Server error: " + (data.error || "Unknown error"), "bot");
    }
  } catch (err) {
    hideTyping();
    appendMessage("❌ Could not connect to the server. Is Django running?", "bot");
    console.error(err);
  }

  sendBtn.disabled = false;
  userInput.focus();
}

// ── Chip shortcut ─────────────────────────────────────────────────────────────
function sendChip(text) {
  userInput.value = text;
  sendMessage();
}

// ── Enter key ─────────────────────────────────────────────────────────────────
userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// ── Welcome message ───────────────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  appendMessage(
    "👋 Hello! I'm the College Helpdesk Assistant.\n" +
    "I can answer questions about admissions, fees, exams, placement, hostel, and more.\n\n" +
    "Try clicking a quick question above or type your own!",
    "bot"
  );
});
