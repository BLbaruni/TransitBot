// ============================================================
//  script.js — TransitBot Frontend
//  Handles UI interactions, message rendering, and API calls
// ============================================================

// ── DOM references ───────────────────────────────────────
const messagesEl      = document.getElementById("messages");
const userInputEl     = document.getElementById("userInput");
const sendBtnEl       = document.getElementById("sendBtn");
const typingEl        = document.getElementById("typingIndicator");
const clearBtnEl      = document.getElementById("clearBtn");
const quickActionsEl  = document.getElementById("quickActions");

// ── Generate a simple client-side session ID ─────────────
//    This lets the Flask server keep separate conversation
//    states per browser tab / reload.
const SESSION_ID = "sess_" + Math.random().toString(36).slice(2, 10);

// ── Welcome message shown on page load ───────────────────
const WELCOME_MSG =
  "👋 Welcome to <strong>TransitBot</strong>!\n\n" +
  "I can help you:\n" +
  "  🎫 <strong>book</strong> — Reserve a bus ticket\n" +
  "  🔍 <strong>track</strong> — Track your bus by code\n" +
  "  💰 <strong>price</strong> — View ticket fares\n" +
  "  🗺️ <strong>routes</strong> — See available routes\n\n" +
  "How can I help you today?";


// ════════════════════════════════════════════════════════
//  Message rendering helpers
// ════════════════════════════════════════════════════════

/**
 * Append a message bubble to the chat window.
 * @param {string} text   - Message content (may contain basic HTML)
 * @param {"bot"|"user"} role
 */
function appendMessage(text, role) {
  const wrapper = document.createElement("div");
  wrapper.classList.add("message", role);

  // Avatar circle
  const avatar = document.createElement("div");
  avatar.classList.add("msg-avatar");
  avatar.textContent = role === "bot" ? "TB" : "ME";

  // Bubble
  const bubble = document.createElement("div");
  bubble.classList.add("msg-bubble");
  // We allow limited HTML tags from the backend (strong, br)
  bubble.innerHTML = text;

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubble);
  messagesEl.appendChild(wrapper);

  // Auto-scroll to bottom
  messagesEl.scrollTop = messagesEl.scrollHeight;
}


// ════════════════════════════════════════════════════════
//  Typing indicator helpers
// ════════════════════════════════════════════════════════

function showTyping() {
  typingEl.classList.add("active");
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function hideTyping() {
  typingEl.classList.remove("active");
}


// ════════════════════════════════════════════════════════
//  API call
// ════════════════════════════════════════════════════════

/**
 * Send a message to the Flask /chat endpoint and return the reply.
 * @param {string} message
 * @returns {Promise<string>}
 */
async function fetchBotReply(message) {
  const response = await fetch("/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, session_id: SESSION_ID })
  });

  if (!response.ok) {
    throw new Error(`Server error: ${response.status}`);
  }

  const data = await response.json();
  return data.reply || "Sorry, I didn't get a response.";
}


// ════════════════════════════════════════════════════════
//  Send message flow
// ════════════════════════════════════════════════════════

/**
 * Triggered when user clicks Send or presses Enter.
 */
async function handleSend() {
  const text = userInputEl.value.trim();
  if (!text) return;

  // 1. Render user bubble
  appendMessage(text, "user");
  userInputEl.value = "";
  sendBtnEl.disabled = true;

  // 2. Show typing indicator while waiting
  showTyping();

  try {
    // Small artificial delay so the typing indicator feels natural
    await delay(600);

    // 3. Fetch bot reply from server
    const reply = await fetchBotReply(text);

    hideTyping();
    appendMessage(reply, "bot");

  } catch (err) {
    hideTyping();
    appendMessage(
      "⚠️ Oops! Couldn't connect to the server.\nMake sure the Flask app is running.",
      "bot"
    );
    console.error("Chat error:", err);
  }

  sendBtnEl.disabled = false;
  userInputEl.focus();
}


// ════════════════════════════════════════════════════════
//  Utility
// ════════════════════════════════════════════════════════

/** Simple Promise-based delay helper */
function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}


// ════════════════════════════════════════════════════════
//  Event listeners
// ════════════════════════════════════════════════════════

// Send on button click
sendBtnEl.addEventListener("click", handleSend);

// Send on Enter key (Shift+Enter = new line is not needed here)
userInputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
});

// Quick-action chips — inject their data-msg as user input and send
quickActionsEl.addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  userInputEl.value = chip.dataset.msg;
  handleSend();
});

// Clear chat button
clearBtnEl.addEventListener("click", () => {
  // Remove all message nodes
  messagesEl.innerHTML = "";
  // Re-show welcome message
  appendMessage(WELCOME_MSG, "bot");
});


// ════════════════════════════════════════════════════════
//  Initialise on page load
// ════════════════════════════════════════════════════════

window.addEventListener("DOMContentLoaded", () => {
  // Show welcome message with a slight delay for polish
  setTimeout(() => appendMessage(WELCOME_MSG, "bot"), 400);
  userInputEl.focus();
});
