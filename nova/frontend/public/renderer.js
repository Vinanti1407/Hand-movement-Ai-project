/**
 * Nova Desktop Assistant - Renderer Process
 * Handles UI interactions and communication with the backend.
 */

const API_BASE = "http://127.0.0.1:5000/api";

// State
let isListening = false;
let currentLanguage = "en";
let socket = null;

// ─────────────────────────────────────────────
// Window Controls (Electron IPC)
// ─────────────────────────────────────────────

function minimizeWindow() {
  if (window.require) {
    const { ipcRenderer } = window.require("electron");
    ipcRenderer.send("minimize-window");
  }
}

function maximizeWindow() {
  if (window.require) {
    const { ipcRenderer } = window.require("electron");
    ipcRenderer.send("maximize-window");
  }
}

function closeWindow() {
  if (window.require) {
    const { ipcRenderer } = window.require("electron");
    ipcRenderer.send("close-window");
  }
}

// ─────────────────────────────────────────────
// Voice Control
// ─────────────────────────────────────────────

function toggleVoice() {
  isListening = !isListening;
  const btn = document.getElementById("voiceBtn");
  const waves = document.getElementById("voiceWaves");

  if (isListening) {
    btn.classList.add("animate-pulse-glow");
    waves.classList.remove("hidden");
    startListening();
  } else {
    btn.classList.remove("animate-pulse-glow");
    waves.classList.add("hidden");
    stopListening();
  }
}

function startListening() {
  // Use Web Speech API for browser-based recognition
  if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;

    // Set language based on current selection
    const langMap = { en: "en-US", hi: "hi-IN", mr: "mr-IN" };
    recognition.lang = langMap[currentLanguage] || "en-US";

    recognition.onresult = (event) => {
      const text = event.results[0][0].transcript;
      document.getElementById("textInput").value = text;
      sendCommand();
    };

    recognition.onerror = (event) => {
      console.error("Speech recognition error:", event.error);
      toggleVoice();
    };

    recognition.onend = () => {
      if (isListening) {
        // Restart if still in listening mode
        recognition.start();
      }
    };

    recognition.start();
    window._recognition = recognition;
  }
}

function stopListening() {
  if (window._recognition) {
    window._recognition.stop();
    window._recognition = null;
  }
}

// ─────────────────────────────────────────────
// Language Selection
// ─────────────────────────────────────────────

function setLanguage(lang) {
  currentLanguage = lang;
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    if (btn.dataset.lang === lang) {
      btn.classList.remove("bg-white/5", "text-nova-muted", "border-white/10");
      btn.classList.add(
        "bg-nova-accent/20",
        "text-nova-glow",
        "border-nova-accent/30"
      );
    } else {
      btn.classList.remove(
        "bg-nova-accent/20",
        "text-nova-glow",
        "border-nova-accent/30"
      );
      btn.classList.add("bg-white/5", "text-nova-muted", "border-white/10");
    }
  });
}

// ─────────────────────────────────────────────
// Command Processing
// ─────────────────────────────────────────────

async function sendCommand() {
  const input = document.getElementById("textInput");
  const text = input.value.trim();
  if (!text) return;

  input.value = "";
  showResponse("Processing...", "");

  try {
    const response = await fetch(`${API_BASE}/command`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: currentLanguage }),
    });

    const data = await response.json();
    const langNames = { en: "English", hi: "Hindi", mr: "Marathi" };
    showResponse(
      data.response_text || "Command processed.",
      langNames[data.language] || ""
    );

    // Play audio if available
    if (data.audio_url) {
      playAudio(`${API_BASE.replace("/api", "")}${data.audio_url}`);
    }

    // Refresh dashboard data
    refreshData();
  } catch (error) {
    showResponse(
      "Cannot connect to Nova backend. Make sure the server is running.",
      ""
    );
  }
}

function showResponse(text, lang) {
  const area = document.getElementById("responseArea");
  const textEl = document.getElementById("responseText");
  const langEl = document.getElementById("responseLang");

  area.classList.remove("hidden");
  textEl.textContent = text;
  langEl.textContent = lang ? `Detected: ${lang}` : "";
}

function playAudio(url) {
  const audio = new Audio(url);
  audio.play().catch((err) => console.log("Audio playback error:", err));
}

// ─────────────────────────────────────────────
// Tab Switching
// ─────────────────────────────────────────────

function switchTab(tabName) {
  // Update tab buttons
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    if (btn.dataset.tab === tabName) {
      btn.classList.remove("text-nova-muted", "hover:bg-white/5");
      btn.classList.add("bg-nova-accent/20", "text-nova-glow");
    } else {
      btn.classList.remove("bg-nova-accent/20", "text-nova-glow");
      btn.classList.add("text-nova-muted", "hover:bg-white/5");
    }
  });

  // Show/hide content
  document.querySelectorAll(".tab-content").forEach((content) => {
    content.classList.add("hidden");
  });
  document.getElementById(`tab-${tabName}`).classList.remove("hidden");
}

// ─────────────────────────────────────────────
// Data Refresh
// ─────────────────────────────────────────────

async function refreshData() {
  await Promise.all([
    refreshSystemInfo(),
    refreshTasks(),
    refreshReminders(),
    refreshActivity(),
    refreshSuggestions(),
  ]);
}

async function refreshSystemInfo() {
  try {
    const res = await fetch(`${API_BASE}/system-info`);
    const data = await res.json();

    document.getElementById("cpuUsage").textContent = `${data.cpu_percent}%`;
    document.getElementById("memUsage").textContent = `${data.memory.percent}%`;
    document.getElementById("diskUsage").textContent = `${data.disk.percent}%`;
    document.getElementById("osInfo").textContent = data.os || "--";
  } catch (e) {
    // Backend not available
  }
}

async function refreshTasks() {
  try {
    const res = await fetch(`${API_BASE}/tasks`);
    const data = await res.json();
    const list = document.getElementById("tasksList");

    if (data.tasks && data.tasks.length > 0) {
      list.innerHTML = data.tasks
        .map(
          (task) => `
        <div class="flex items-center gap-2 p-2 rounded-lg bg-white/5">
          <div class="w-2 h-2 rounded-full ${task.completed ? "bg-nova-success" : "bg-nova-warning"}"></div>
          <span class="text-xs flex-1 ${task.completed ? "line-through text-nova-muted" : ""}">${task.title}</span>
          <span class="text-xs text-nova-muted px-2 py-0.5 rounded bg-white/5">${task.priority}</span>
        </div>
      `
        )
        .join("");
    }
  } catch (e) {
    // Backend not available
  }
}

async function refreshReminders() {
  try {
    const res = await fetch(`${API_BASE}/reminders`);
    const data = await res.json();
    const list = document.getElementById("remindersList");

    if (data.reminders && data.reminders.length > 0) {
      list.innerHTML = data.reminders
        .map(
          (r) => `
        <div class="flex items-center gap-2 p-2 rounded-lg bg-white/5">
          <svg class="w-4 h-4 text-nova-warning flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"/>
          </svg>
          <span class="text-xs flex-1">${r.message}</span>
          <span class="text-xs text-nova-muted">${new Date(r.remind_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
        </div>
      `
        )
        .join("");
    }
  } catch (e) {
    // Backend not available
  }
}

async function refreshActivity() {
  try {
    const res = await fetch(`${API_BASE}/activity?limit=20`);
    const data = await res.json();
    const list = document.getElementById("activityList");

    if (data.activities && data.activities.length > 0) {
      list.innerHTML = data.activities
        .map(
          (a) => `
        <div class="flex items-center gap-2 p-2 rounded-lg bg-white/5">
          <div class="w-1.5 h-1.5 rounded-full bg-nova-accent"></div>
          <span class="text-xs flex-1">${a.action}: ${a.details || ""}</span>
          <span class="text-xs text-nova-muted">${new Date(a.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
        </div>
      `
        )
        .join("");
    }
  } catch (e) {
    // Backend not available
  }
}

async function refreshSuggestions() {
  try {
    const res = await fetch(`${API_BASE}/suggestions`);
    const data = await res.json();
    const area = document.getElementById("suggestionsArea");

    if (data.suggestions && data.suggestions.length > 0) {
      area.innerHTML = data.suggestions
        .map(
          (s) => `
        <div class="flex items-center gap-2 p-2 rounded-lg bg-white/5 cursor-pointer hover:bg-white/10 transition-colors">
          <svg class="w-4 h-4 text-nova-accent flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"/>
          </svg>
          <span class="text-xs flex-1">${s.message}</span>
        </div>
      `
        )
        .join("");
    }
  } catch (e) {
    // Backend not available
  }
}

// ─────────────────────────────────────────────
// Task & Reminder UI helpers
// ─────────────────────────────────────────────

function showAddTask() {
  const title = prompt("Task title:");
  if (title) {
    fetch(`${API_BASE}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, priority: "medium" }),
    }).then(() => refreshTasks());
  }
}

function showAddReminder() {
  const message = prompt("Reminder message:");
  if (message) {
    const time = prompt("Remind at (e.g., '7 PM' or '2024-01-15T19:00:00'):");
    if (time) {
      fetch(`${API_BASE}/reminders`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, remind_at: time, language: currentLanguage }),
      }).then(() => refreshReminders());
    }
  }
}

// ─────────────────────────────────────────────
// WebSocket Connection
// ─────────────────────────────────────────────

function connectWebSocket() {
  try {
    // Try to load socket.io client
    const script = document.createElement("script");
    script.src = "https://cdn.socket.io/4.7.2/socket.io.min.js";
    script.onload = () => {
      socket = io("http://127.0.0.1:5000");
      socket.on("connected", (data) => {
        console.log("Nova WebSocket connected:", data);
      });
      socket.on("command_response", (data) => {
        showResponse(data.response_text, data.language);
        if (data.audio_url) {
          playAudio(`http://127.0.0.1:5000${data.audio_url}`);
        }
      });
      socket.on("reminder_alert", (data) => {
        data.reminders.forEach((r) => {
          showResponse(r.text, r.language);
        });
      });
    };
    document.head.appendChild(script);
  } catch (e) {
    console.log("WebSocket not available, using REST API");
  }
}

// ─────────────────────────────────────────────
// Initialization
// ─────────────────────────────────────────────

document.addEventListener("DOMContentLoaded", () => {
  // Initial data load
  refreshData();

  // Connect WebSocket
  connectWebSocket();

  // Periodic refresh (every 30 seconds)
  setInterval(refreshData, 30000);

  // Check reminders every minute
  setInterval(() => {
    if (socket && socket.connected) {
      socket.emit("check_reminders");
    }
  }, 60000);
});
