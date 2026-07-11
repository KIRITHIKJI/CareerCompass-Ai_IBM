/* ═══════════════════════════════════════════════════════════════════
   CareerCompass AI – Frontend Application Logic (Multi-Page Restructure)
   ═══════════════════════════════════════════════════════════════════ */

"use strict";

// ── Utility ───────────────────────────────────────────────────────────────
function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

/**
 * Very lightweight markdown-to-HTML converter for chat bubbles.
 */
function markdownToHtml(text) {
  text = text.replace(/```[\w]*\n?([\s\S]*?)```/g, (_, c) =>
    `<pre><code>${escapeHtml(c.trim())}</code></pre>`
  );
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>");
  text = text.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*(.+?)\*/g, "<em>$1</em>");
  text = text.replace(/^### (.+)$/gm, "<h6 class='fw-bold mt-2 mb-1'>$1</h6>");
  text = text.replace(/^## (.+)$/gm,  "<h5 class='fw-bold mt-2 mb-1'>$1</h5>");
  text = text.replace(/^# (.+)$/gm,   "<h4 class='fw-bold mt-2 mb-1'>$1</h4>");
  text = text.replace(/^\s*[-*] (.+)$/gm, "<li>$1</li>");
  text = text.replace(/(<li>.*<\/li>)/s, "<ul class='mb-1'>$1</ul>");
  text = text.replace(/^\d+\. (.+)$/gm, "<li>$1</li>");
  text = text.split(/\n\n+/).map(para => {
    if (para.startsWith("<") ) return para;
    return `<p class="mb-1">${para.replace(/\n/g, "<br>")}</p>`;
  }).join("");
  return text;
}

function showToast(message, type = "info") {
  const container = document.querySelector(".toast-container") || (() => {
    const c = document.createElement("div");
    c.className = "toast-container";
    document.body.appendChild(c);
    return c;
  })();

  const bgMap = { success: "#22c55e", error: "#ef4444", info: "#3b5bdb", warning: "#f59e0b" };
  const toast = document.createElement("div");
  toast.className = "toast show align-items-center";
  toast.innerHTML = `
    <div class="d-flex align-items-center gap-2 p-3">
      <span style="width:8px;height:8px;border-radius:50%;background:${bgMap[type] || bgMap.info};flex-shrink:0"></span>
      <span style="flex:1;font-size:.88rem">${escapeHtml(message)}</span>
      <button type="button" class="btn-close btn-close-sm ms-2" onclick="this.closest('.toast').remove()"></button>
    </div>`;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 4500);
}

function setStatus(text, isError = false) {
  const dot  = document.getElementById("statusDot");
  const label = document.getElementById("statusText");
  if (label) label.textContent = text;
  if (dot) dot.classList.toggle("error", isError);
}

function getTimestamp() {
  return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function apiHeaders() {
  return {
    "Content-Type": "application/json",
  };
}


// ── Thinking Indicator ───────────────────────────────────────────────────
const thinkingIndicator = document.getElementById("thinking-indicator");

function showThinking() {
  thinkingIndicator?.classList.remove("d-none");
}
function hideThinking() {
  thinkingIndicator?.classList.add("d-none");
}


// ── Profile helpers ───────────────────────────────────────────────────────
const PROFILE_STORAGE_KEY = "careercompass_profile";

function getProfile() {
  try {
    const raw = localStorage.getItem(PROFILE_STORAGE_KEY);
    if (raw) return JSON.parse(raw);
  } catch (e) {
    console.warn("Failed to parse stored profile:", e);
  }
  return null;
}

function hasProfile() {
  const p = getProfile();
  return p && (p.name || p.domain || p.skills || p.goal);
}


// ── Profile Sidebar ──────────────────────────────────────────────────────
function populateProfileSidebar() {
  const profile = getProfile();
  const sidebar = document.getElementById("profile-sidebar");
  if (!sidebar) return;

  if (!profile || !profile.name) {
    sidebar.classList.add("d-none");
    return;
  }

  document.getElementById("sidebar-name").textContent = profile.name;
  document.getElementById("sidebar-goal").textContent =
    profile.goal
      ? (profile.goal.length > 100 ? profile.goal.substring(0, 100) + "…" : profile.goal)
      : "No goal set";

  const skillsEl = document.getElementById("sidebar-skills");
  if (profile.skills) {
    const skillList = profile.skills.split(/[,;\n]+/).map(s => s.trim()).filter(Boolean).slice(0, 6);
    skillsEl.innerHTML = skillList.map(s =>
      `<span class="sidebar-skill-badge">${escapeHtml(s)}</span>`
    ).join("");
  } else {
    skillsEl.innerHTML = '<span class="text-muted" style="font-size:0.75rem">No skills listed</span>';
  }

  sidebar.classList.remove("d-none");
}


// ── Dashboard builders (Fix 3: Dashboard UI specification) ────────────────
function buildSkillGaps(gaps) {
  const el = document.getElementById("skillGapList");
  if (!el) return;
  if (!gaps || !gaps.length) {
    el.innerHTML = '<p class="text-muted small mb-0">No skill gaps detected! Excellent alignment.</p>';
    return;
  }

  const bgClasses = {
    high: "bg-danger text-white",
    medium: "bg-warning text-dark",
    low: "bg-success text-white"
  };

  const percentages = {
    high: 90,
    medium: 55,
    low: 25
  };

  el.innerHTML = gaps.map(g => {
    const priority = (g.priority || "Medium").toLowerCase();
    const bgClass = bgClasses[priority] || "bg-warning text-dark";
    const pct = percentages[priority] || 55;

    return `
      <div class="skill-gap-row py-3">
        <div class="d-flex justify-content-between align-items-center mb-1">
          <span class="fw-bold text-primary">${escapeHtml(g.skill)}</span>
          <span class="badge rounded-pill ${bgClass}" style="font-size:0.75rem; text-transform: uppercase;">${escapeHtml(g.priority)} Priority</span>
        </div>
        <p class="text-muted small mb-2">Resource: ${escapeHtml(g.resource || "Self study & documentation")}</p>
        <div class="progress" style="height: 6px;">
          <div class="progress-bar" role="progressbar" style="width: ${pct}%;" aria-valuenow="${pct}" aria-valuemin="0" aria-valuemax="100"></div>
        </div>
      </div>`;
  }).join("");
}

function buildStrengths(strengths) {
  const el = document.getElementById("strengthsList");
  if (!el) return;
  if (!strengths || !strengths.length) {
    el.innerHTML = '<p class="text-muted small mb-0">Complete profile analysis to populate strengths.</p>';
    return;
  }
  el.innerHTML = strengths.map(s => `
    <span class="badge py-2 px-3 animate-in" style="background: var(--accent-green); color: #fff; border-radius: 99px; font-size: 0.85rem; font-weight: 500;">
      ✨ ${escapeHtml(s)}
    </span>
  `).join("");
}

function buildJobRolesList(roles) {
  const el = document.getElementById("jobRolesList");
  if (!el) return;
  if (!roles || !roles.length) {
    el.innerHTML = '<p class="text-muted small mb-0">No match-fit job roles suggestions found.</p>';
    return;
  }
  el.innerHTML = roles.map(r => `
    <div class="col-md-4 animate-in">
      <div class="card p-3 h-100 mb-0 shadow-sm border border-secondary" style="border-radius:12px;">
        <h6 class="fw-bold mb-1" style="font-size:0.95rem;">${escapeHtml(r.title)}</h6>
        <p class="small fw-semibold mb-2" style="color: var(--accent-cyan);">${escapeHtml(r.salary || "N/A")}</p>
        <p class="text-muted small mb-0" style="line-height: 1.5;">${escapeHtml(r.description)}</p>
      </div>
    </div>`).join("");
}

function buildNextSteps(recs) {
  const el = document.getElementById("nextStepsList");
  if (!el) return;
  if (!recs || !recs.length) {
    el.innerHTML = '<p class="text-muted small mb-0">Your roadmap has no pending recommendations.</p>';
    return;
  }
  el.innerHTML = recs.map((rec, i) => `
    <div class="rec-row py-3 d-flex align-items-start gap-3">
      <div class="circle-num flex-shrink-0">${i + 1}</div>
      <div class="text-primary small mb-0" style="font-size:0.92rem; line-height: 1.6;">${escapeHtml(rec)}</div>
    </div>`).join("");
}

function buildRawAnalysis(raw) {
  const nextSteps = document.getElementById("nextStepsList");
  if (nextSteps) {
    nextSteps.innerHTML = `<div class="card card-body text-secondary" style="white-space:pre-wrap; font-size:.88rem">${markdownToHtml(raw)}</div>`;
  }
}

// ── Readiness Ring SVG Animation ──────────────────────────────────────────
function animateReadinessRing(score) {
  const ring = document.getElementById("ring-progress");
  const scoreText = document.getElementById("readiness-score-text");
  if (!ring || !scoreText) return;

  const circumference = 2 * Math.PI * 52;
  const offset = circumference - (circumference * score / 100);

  setTimeout(() => {
    ring.style.strokeDashoffset = offset;
    let current = 0;
    const step = Math.max(1, Math.floor(score / 40));
    const counter = setInterval(() => {
      current = Math.min(current + step, score);
      scoreText.textContent = current + "%";
      if (current >= score) clearInterval(counter);
    }, 35);
  }, 300);
}

// ── Timeline Milestones ──────────────────────────────────────────────────
function buildTimeline(milestones) {
  if (!milestones) return;
  const m30  = document.getElementById("m30-text");
  const m90  = document.getElementById("m90-text");
  const m180 = document.getElementById("m180-text");

  if (m30)  m30.textContent  = milestones["30_days"] || "Assess immediate requirements";
  if (m90)  m90.textContent  = milestones["90_days"] || "Build core portfolio projects";
  if (m180) m180.textContent = milestones["6_months"] || "Start applying for target roles";
}


// ── Agentic Multi-Step Reasoning ──────────────────────────────────────────
function runAgenticSteps() {
  return new Promise((resolve) => {
    const agenticSection = document.getElementById("agentic-section");
    if (!agenticSection) {
      resolve();
      return;
    }
    agenticSection.style.display = "";
    agenticSection.scrollIntoView({ behavior: "smooth", block: "start" });

    const steps = [
      document.getElementById("step-1"),
      document.getElementById("step-2"),
      document.getElementById("step-3"),
      document.getElementById("step-4"),
      document.getElementById("step-5"),
    ];

    steps.forEach(s => {
      if (s) {
        s.classList.remove("step-active", "step-done");
        const statusEl = s.querySelector(".step-status");
        if (statusEl) statusEl.innerHTML = "";
      }
    });

    const activateStep = (index) => {
      if (index > 0 && steps[index - 1]) {
        steps[index - 1].classList.remove("step-active");
        steps[index - 1].classList.add("step-done");
        const prevStatus = steps[index - 1].querySelector(".step-status");
        if (prevStatus) prevStatus.innerHTML = '<span class="step-check">✅</span>';
      }
      if (index < steps.length && steps[index]) {
        steps[index].classList.add("step-active");
        const currStatus = steps[index].querySelector(".step-status");
        if (currStatus) currStatus.innerHTML = '<span class="step-spinner spinner-border spinner-border-sm text-info" style="width:12px; height:12px;"></span>';
      }
    };

    activateStep(0);
    setTimeout(() => activateStep(1), 1200);
    setTimeout(() => activateStep(2), 2400);
    setTimeout(() => activateStep(3), 3600);
    setTimeout(() => activateStep(4), 4800);

    setTimeout(() => {
      if (steps[4]) {
        steps[4].classList.remove("step-active");
        steps[4].classList.add("step-done");
        const lastStatus = steps[4].querySelector(".step-status");
        if (lastStatus) lastStatus.innerHTML = '<span class="step-check">✅</span>';
      }
      resolve();
    }, 6000);
  });
}


// ── Dashboard generation trigger ──────────────────────────────────────────
async function triggerDashboardAnalysis() {
  const genBtn = document.getElementById("generate-analysis-btn");
  if (!genBtn) return;

  genBtn.disabled = true;
  genBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analysing Profile…';
  setStatus("Generating Pathway Analysis…");
  showThinking();

  const dashboardContent = document.getElementById("dashboardContent");
  const greetingEl = document.getElementById("dashboardGreeting");

  if (dashboardContent) dashboardContent.style.display = "none";

  try {
    // Run agentic steps visual delay
    await runAgenticSteps();

    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: apiHeaders(),
      body: JSON.stringify({}),
    });

    const data = await res.json();
    
    // Hide agentic steps section, show dashboard
    const agenticSec = document.getElementById("agentic-section");
    if (agenticSec) agenticSec.style.display = "none";

    if (data.error) {
      showToast(data.error, "error");
      setStatus("Error", true);
      return;
    }

    if (dashboardContent) {
      dashboardContent.style.display = "";
      dashboardContent.classList.add("fade-in");
    }

    // Hide generated analysis btn wrapper after first analysis
    const genWrapper = document.getElementById("generate-dashboard-wrapper");
    if (genWrapper) genWrapper.style.display = "none";

    if (data.raw_analysis) {
      buildRawAnalysis(data.raw_analysis);
    } else {
      buildSkillGaps(data.skill_gaps);
      buildStrengths(data.strengths);
      buildJobRolesList(data.job_roles);
      buildNextSteps(data.recommendations);
      buildTimeline(data.timeline_milestones);
    }

    if (data.career_readiness_score !== undefined) {
      animateReadinessRing(parseInt(data.career_readiness_score) || 0);
    }

    setStatus("Dashboard Ready");
    showToast("Dashboard populated! 🎯", "success");

  } catch (err) {
    const agenticSec = document.getElementById("agentic-section");
    if (agenticSec) agenticSec.style.display = "none";
    showToast("Analysis trigger failed.", "error");
    setStatus("Error", true);
    console.error(err);
  } finally {
    genBtn.disabled = false;
    genBtn.innerHTML = '<i class="bi bi-cpu-fill me-2"></i>Generate Career Pathway Analysis';
    hideThinking();
  }
}


// ── Chat Counseling ──────────────────────────────────────────────────────
const chatMessages    = document.getElementById("chatMessages");
const chatInput       = document.getElementById("chatInput");
const sendBtn         = document.getElementById("sendBtn");
const typingIndicator = document.getElementById("typingIndicator");
const clearChatBtn    = document.getElementById("clearChatBtn");
let isThinking        = false;

function scrollChatToBottom() {
  if (chatMessages) {
    chatMessages.scrollTo({ top: chatMessages.scrollHeight, behavior: "smooth" });
  }
}

function appendMessage(role, content, timestamp = null, msgIndex = null) {
  if (!chatMessages) return null;

  const div = document.createElement("div");
  div.className = `chat-message ${role} fade-in`;
  if (msgIndex !== null) {
    div.id = `msg-${msgIndex}`;
  }

  const avatar = document.createElement("div");
  avatar.className = "chat-avatar";
  avatar.innerHTML = role === "user"
    ? '<i class="bi bi-person-fill"></i>'
    : '<i class="bi bi-robot"></i>';

  const bubble = document.createElement("div");
  bubble.className = "chat-bubble";

  const contentHtml = role === "assistant" ? markdownToHtml(content) : escapeHtml(content);

  let bubbleHtml = "";
  if (role === "assistant") {
    bubbleHtml += `<button class="copy-btn" title="Copy response">📋</button>`;
  }
  bubbleHtml += contentHtml;
  bubbleHtml += `<span class="msg-timestamp">${timestamp || getTimestamp()}</span>`;

  bubble.innerHTML = bubbleHtml;

  if (role === "assistant") {
    const copyBtn = bubble.querySelector(".copy-btn");
    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        navigator.clipboard.writeText(content).then(() => {
          copyBtn.textContent = "✅";
          copyBtn.classList.add("copied");
          setTimeout(() => {
            copyBtn.textContent = "📋";
            copyBtn.classList.remove("copied");
          }, 1500);
          showToast("Response copied to clipboard!", "success");
        }).catch(() => {
          showToast("Failed to copy.", "error");
        });
      });
    }
  }

  div.appendChild(avatar);
  div.appendChild(bubble);
  chatMessages.appendChild(div);

  requestAnimationFrame(() => {
    div.scrollIntoView({ behavior: "smooth", block: "end" });
  });

  return div;
}

async function sendMessage(text) {
  if (isThinking || !text.trim()) return;

  const warning = document.getElementById("no-profile-warning");
  if (warning) {
    if (hasProfile()) {
      warning.classList.add("d-none");
    } else {
      warning.classList.remove("d-none");
    }
  }

  isThinking = true;
  if (sendBtn) sendBtn.disabled = true;
  setStatus("Thinking…");
  showThinking();

  appendMessage("user", text);
  if (chatInput) {
    chatInput.value = "";
    chatInput.style.height = "auto";
  }

  const prompts = document.getElementById("suggestedPrompts");
  if (prompts) prompts.style.display = "none";

  if (typingIndicator) typingIndicator.style.display = "flex";
  scrollChatToBottom();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: apiHeaders(),
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    if (typingIndicator) typingIndicator.style.display = "none";

    if (data.error) {
      appendMessage("assistant", `⚠️ ${data.error}`);
      setStatus("Error", true);
    } else {
      appendMessage("assistant", data.reply);
      setStatus("Ready");
    }
  } catch (err) {
    if (typingIndicator) typingIndicator.style.display = "none";
    appendMessage("assistant", "⚠️ Connection error. Please try again.");
    setStatus("Error", true);
    console.error(err);
  } finally {
    isThinking  = false;
    if (sendBtn) sendBtn.disabled = false;
    hideThinking();
    scrollChatToBottom();
    const prompts = document.getElementById("suggestedPrompts");
    if (prompts) prompts.style.display = "flex";
  }
}

// Send on button click
if (sendBtn) {
  sendBtn.addEventListener("click", () => sendMessage(chatInput.value));
}

// Send on Enter
if (chatInput) {
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage(chatInput.value);
    }
  });

  chatInput.addEventListener("input", function () {
    this.style.height = "auto";
    this.style.height = Math.min(this.scrollHeight, 140) + "px";
  });
}

// Suggested prompt click helper
function sendSuggestedPrompt(btn) {
  if (chatInput) {
    chatInput.value = btn.textContent;
    sendMessage(btn.textContent);
  }
}
window.sendSuggestedPrompt = sendSuggestedPrompt;

// Clear Chat button logic
if (clearChatBtn) {
  clearChatBtn.addEventListener("click", async () => {
    try {
      await fetch("/api/clear", {
        method: "POST",
        headers: apiHeaders(),
      });
    } catch (err) {
      console.warn("Failed to clear chat on server:", err);
    }
    if (chatMessages) {
      chatMessages.innerHTML = "";
      appendMessage("assistant", "Chat cleared. How can I help you with your career journey? 🧭");
      const prompts = document.getElementById("suggestedPrompts");
      if (prompts) prompts.style.display = "flex";
      showToast("Conversation history cleared.", "info");
    }
  });
}


// ── Labor Market Trends ───────────────────────────────────────────────────
function getDemandBadge(demand) {
  const d = (demand || "Stable").toLowerCase();
  if (d === "hot" || d.includes("hot"))      return { cls: "demand-hot",    icon: "🔥", text: "Hot" };
  if (d === "rising" || d.includes("rising")) return { cls: "demand-rising", icon: "📈", text: "Rising" };
  return { cls: "demand-stable", icon: "✅", text: "Stable" };
}

function stripEstimatePrefix(text) {
  if (!text) return "";
  return text.replaceAll("[Estimated — no live data available]", "").replaceAll("[Estimated — no live data available] ", "").trim();
}

function renderTrends(data) {
  const contentEl = document.getElementById("trends-content");
  if (!contentEl) return;
  contentEl.classList.remove("d-none");

  // Helper to parse citations
  function parseCitations(text, sources) {
    if (!text) return "";
    return text.replace(/\[(\d+)\]/g, (match, p1) => {
      const idx = parseInt(p1);
      const source = (sources || []).find(s => s.index === idx);
      if (source) {
        return `<sup class="citation-chip" data-url="${escapeHtml(source.url)}" style="color: var(--accent-cyan) !important; cursor: pointer; font-weight: 600; margin: 0 2px;" title="${escapeHtml(source.title)}">[${idx}]</sup>`;
      }
      return match;
    });
  }

  // Job Roles List
  const rolesContainer = document.getElementById("roles-container");
  if (rolesContainer) {
    const roles = data.job_roles || [];
    if (roles.length) {
      rolesContainer.innerHTML = roles.map(role => `
        <div class="col-md-6 col-lg-4 animate-in">
          <div class="trend-card h-100 p-3 shadow-sm border" style="border-radius:12px;">
            <h6 class="fw-bold mb-0" style="font-size:0.95rem;">${escapeHtml(stripEstimatePrefix(role))}</h6>
          </div>
        </div>`).join("");
    } else {
      rolesContainer.innerHTML = '<p class="text-muted small">No job roles found.</p>';
    }
  }

  // Skills List
  const skillsContainer = document.getElementById("skills-container");
  if (skillsContainer) {
    const skills = data.skills || [];
    if (skills.length) {
      skillsContainer.innerHTML = skills.map(skill => `
        <span class="badge py-2 px-3 animate-in" style="background: var(--bg-secondary); border: 1px solid var(--border-color); color: var(--accent-cyan); border-radius: 99px; font-size: 0.85rem; font-weight: 500;">
          ${escapeHtml(stripEstimatePrefix(skill))}
        </span>`).join("");
    } else {
      skillsContainer.innerHTML = '<p class="text-muted small">No skills found.</p>';
    }
  }

  // Salaries
  const salaries = data.salaries || {};
  const fresherEl = document.getElementById("salary-fresher");
  const midEl = document.getElementById("salary-mid");
  const seniorEl = document.getElementById("salary-senior");
  if (fresherEl) fresherEl.textContent = stripEstimatePrefix(salaries.fresher) || "—";
  if (midEl) midEl.textContent = stripEstimatePrefix(salaries.mid) || "—";
  if (seniorEl) seniorEl.textContent = stripEstimatePrefix(salaries.senior) || "—";

  // Outlook
  const outlookEl = document.getElementById("outlook-text");
  if (outlookEl) {
    const rawOutlook = data.outlook || "No outlook data available.";
    outlookEl.innerHTML = parseCitations(escapeHtml(stripEstimatePrefix(rawOutlook)), data.sources || []);
  }

  // Action Tip
  const actionTipEl = document.getElementById("action-tip-text");
  if (actionTipEl) {
    const rawActionTip = data.action_tip || "No action tip available.";
    actionTipEl.innerHTML = parseCitations(escapeHtml(stripEstimatePrefix(rawActionTip)), data.sources || []);
  }

  // Sources
  const sourcesContainer = document.getElementById("sources-container");
  const sourcesCard = document.getElementById("sources-card");
  const sourcesToggleContainer = document.getElementById("sources-toggle-container");
  const sourcesToggleBtn = document.getElementById("sources-toggle-btn");

  if (sourcesContainer) {
    const sources = data.sources || [];
    if (sources.length) {
      sourcesContainer.innerHTML = sources.map((src, idx) => {
        const isExtra = idx >= 3;
        const extraClass = isExtra ? "extra-source d-none" : "";
        return `
          <li class="list-group-item bg-transparent px-0 border-secondary small py-2 d-flex align-items-start gap-2 ${extraClass}">
            <span class="fw-bold" style="color: var(--accent-cyan); min-width: 20px;">[${src.index}]</span>
            <div>
              <a href="${escapeHtml(src.url)}" target="_blank" rel="noopener noreferrer" style="color: var(--accent-cyan); font-weight: 500;">
                ${escapeHtml(src.title || src.url)}
              </a>
              <div class="text-muted" style="font-size: 0.75rem; word-break: break-all;">${escapeHtml(src.url)}</div>
            </div>
          </li>`;
      }).join("");

      const total = sources.length;

      if (total > 3) {
        if (sourcesToggleContainer && sourcesToggleBtn) {
          let isExpanded = false;
          sourcesToggleBtn.innerHTML = `<i class="bi bi-chevron-down me-1"></i>Show More (${total - 3})`;
          sourcesToggleContainer.classList.remove("d-none");

          // Clone node to clear prior event listeners
          const newBtn = sourcesToggleBtn.cloneNode(true);
          sourcesToggleBtn.parentNode.replaceChild(newBtn, sourcesToggleBtn);

          newBtn.addEventListener("click", () => {
            isExpanded = !isExpanded;
            const extraItems = sourcesContainer.querySelectorAll(".extra-source");
            if (isExpanded) {
              extraItems.forEach(item => item.classList.remove("d-none"));
              newBtn.innerHTML = '<i class="bi bi-chevron-up me-1"></i>Show Less';
            } else {
              extraItems.forEach(item => item.classList.add("d-none"));
              newBtn.innerHTML = `<i class="bi bi-chevron-down me-1"></i>Show More (${total - 3})`;
              // Smooth scroll back to top of Verified Sources card
              if (sourcesCard) {
                sourcesCard.scrollIntoView({ behavior: "smooth", block: "start" });
              }
            }
          });
        }
      } else {
        if (sourcesToggleContainer) {
          sourcesToggleContainer.classList.add("d-none");
        }
      }

      if (sourcesCard) sourcesCard.classList.remove("d-none");
    } else {
      if (sourcesCard) sourcesCard.classList.add("d-none");
    }
  }

  // Hook click behavior for superscript citation chips
  document.querySelectorAll(".citation-chip").forEach(chip => {
    chip.addEventListener("click", function() {
      const url = this.getAttribute("data-url");
      if (url) {
        window.open(url, "_blank");
      }
    });
  });
}

async function loadTrends() {
  const loadBtn    = document.getElementById("load-trends-btn");
  const loadingEl  = document.getElementById("trends-loading");
  const errorEl    = document.getElementById("trends-error");
  const contentEl  = document.getElementById("trends-content");

  if (!loadBtn) return;

  loadBtn.disabled = true;
  loadBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analysing Field Trends…';
  if (loadingEl) loadingEl.classList.remove("d-none");
  if (errorEl) errorEl.classList.add("d-none");
  if (contentEl) contentEl.classList.add("d-none");
  showThinking();

  try {
    const res = await fetch("/api/trends", {
      method: "GET",
      headers: apiHeaders(),
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    const data = await res.json();

    if (data.error) {
      throw new Error(data.error);
    }

    if (loadingEl) loadingEl.classList.add("d-none");
    renderTrends(data);
    showToast("Field trends successfully loaded! 📈", "success");

  } catch (err) {
    if (loadingEl) loadingEl.classList.add("d-none");
    if (errorEl) {
      errorEl.textContent = "Could not load market trends. (" + err.message + ")";
      errorEl.classList.remove("d-none");
    }
    showToast("Failed to load trends.", "error");
    console.error(err);
  } finally {
    loadBtn.disabled = false;
    loadBtn.innerHTML = '<i class="bi bi-arrow-repeat me-2"></i>Analyze Live Market Trends';
    hideThinking();
  }
}


async function loadChatHistoryForPage() {
  const chatMessages = document.getElementById("chatMessages");
  if (!chatMessages) return;

  try {
    const res = await fetch("/api/chat-history", { headers: apiHeaders() });
    if (!res.ok) return;
    const data = await res.json();
    const msgs = data.messages || [];

    if (msgs.length > 0) {
      // Keep only the welcoming greeting (first message)
      const greeting = chatMessages.firstElementChild;
      chatMessages.innerHTML = "";
      if (greeting) {
        chatMessages.appendChild(greeting);
      }

      msgs.forEach((msg, idx) => {
        const role = msg.role === "user" ? "user" : "assistant";
        const timeStr = msg.timestamp 
          ? new Date(msg.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
          : null;
        appendMessage(role, msg.content, timeStr, idx);
      });

      // Render left history sidebar
      const historyList = document.getElementById("chat-history-list");
      if (historyList) {
        historyList.innerHTML = "";
        
        const groups = {
          "Today": [],
          "Yesterday": [],
          "Older": []
        };
        
        const today = new Date();
        const yesterday = new Date();
        yesterday.setDate(today.getDate() - 1);
        
        const todayStr = today.toDateString();
        const yesterdayStr = yesterday.toDateString();
        
        msgs.forEach((msg, idx) => {
          const d = msg.timestamp ? new Date(msg.timestamp) : new Date();
          const dateStr = d.toDateString();
          
          const timeStr = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
          const preview = msg.content.substring(0, 50) + (msg.content.length > 50 ? "..." : "");
          const badgeClass = msg.role === "user" ? "chat-sidebar-badge--user" : "chat-sidebar-badge--ai";
          const badgeLabel = msg.role === "user" ? "YOU" : "COMPASS";
          
          const itemObj = { idx, timeStr, preview, badgeClass, badgeLabel };
          
          if (dateStr === todayStr) {
            groups["Today"].push(itemObj);
          } else if (dateStr === yesterdayStr) {
            groups["Yesterday"].push(itemObj);
          } else {
            groups["Older"].push(itemObj);
          }
        });
        
        let html = "";
        ["Today", "Yesterday", "Older"].forEach(groupKey => {
          const items = groups[groupKey];
          if (items.length > 0) {
            html += `<div class="chat-history-group mb-3">`;
            html += `<div class="text-muted small fw-bold text-uppercase mb-2" style="font-size:0.72rem; letter-spacing:0.04em;">${groupKey}</div>`;
            items.forEach(item => {
              html += `
                <div class="chat-history-item" data-index="${item.idx}" onclick="selectHistoryItem(this, ${item.idx})">
                  <div class="d-flex align-items-center justify-content-between">
                    <span class="chat-sidebar-badge ${item.badgeClass}">${item.badgeLabel}</span>
                    <span class="chat-sidebar-time">${item.timeStr}</span>
                  </div>
                  <div class="chat-history-preview text-muted text-truncate mt-1" style="font-size: 0.78rem; max-width: 100%;">${escapeHtml(item.preview)}</div>
                </div>`;
            });
            html += `</div>`;
          }
        });
        
        historyList.innerHTML = html;
        
        // Auto-highlight the most recent message as active
        if (msgs.length > 0) {
          const lastIdx = msgs.length - 1;
          const lastEl = historyList.querySelector(`[data-index="${lastIdx}"]`);
          if (lastEl) lastEl.classList.add("active");
        }
      }

      // Scroll to hash target if present, else scroll to bottom
      const hash = window.location.hash;
      if (hash) {
        setTimeout(() => {
          const target = document.querySelector(hash);
          if (target) {
            target.scrollIntoView({ behavior: "smooth", block: "center" });
            target.classList.add("highlight-pulse");
          } else {
            scrollChatToBottom();
          }
        }, 300);
      } else {
        scrollChatToBottom();
      }
    }
  } catch (err) {
    console.error("Failed to load chat history on page:", err);
  }
}

// ── Page Load Initialization ──────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", async () => {
  // Sync profile parameters with database on every page load
  try {
    const res = await fetch("/api/user-profile");
    if (res.ok) {
      const profileData = await res.json();
      if (profileData && Object.keys(profileData).length > 0) {
        localStorage.setItem("careercompass_profile", JSON.stringify(profileData));
      }
    }
  } catch (err) {
    console.warn("Failed to sync profile from DB:", err);
  }

  // If we are on chat page, restore sidebar and load chat history
  if (document.getElementById("chatMessages")) {
    populateProfileSidebar();
    await loadChatHistoryForPage();
    if (!hasProfile()) {
      const warning = document.getElementById("no-profile-warning");
      if (warning) warning.classList.remove("d-none");
    }

    const urlParams = new URLSearchParams(window.location.search);
    const teaserQuery = urlParams.get('q');
    if (teaserQuery) {
      const inputEl = document.getElementById("chatInput");
      if (inputEl) {
        inputEl.value = teaserQuery;
        window.history.replaceState({}, document.title, window.location.pathname);
        setTimeout(() => {
          sendMessage(teaserQuery);
        }, 500);
      }
    }
  }

  // Bind trends page trigger
  const trendsBtn = document.getElementById("load-trends-btn");
  if (trendsBtn) {
    trendsBtn.addEventListener("click", loadTrends);
  }

  // Bind dashboard trigger is handled by dashboard.js

  // Health check API call
  try {
    const res = await fetch("/api/health", { headers: apiHeaders() });
    const data = await res.json();
    if (data.status === "ok") {
      setStatus("AI Ready");
      console.info("CareerCompass AI – Primary model:", data.primary_model, "| MongoDB:", data.mongodb);
    }
  } catch {
    setStatus("Offline", true);
  }
});


// Global select history item helper
window.selectHistoryItem = function(element, index) {
  // Clear active classes from history items
  document.querySelectorAll(".chat-history-item").forEach(item => {
    item.classList.remove("active");
  });
  
  // Mark current active
  element.classList.add("active");
  
  // Scroll to main chat message target
  const target = document.getElementById("msg-" + index);
  if (target) {
    target.scrollIntoView({ behavior: "smooth", block: "center" });
    target.classList.add("highlight-pulse");
    setTimeout(() => {
      target.classList.remove("highlight-pulse");
    }, 2000);
  }
};
