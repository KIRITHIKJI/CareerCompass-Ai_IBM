/* ═══════════════════════════════════════════════════════════════════
   CareerCompass AI – Dashboard-specific Logic
   ═══════════════════════════════════════════════════════════════════ */
"use strict";

let scoreChart = null;
let lastChartHistory = [];

// ── Load Dashboard Stats ──────────────────────────────────────────────
async function loadDashboardStats() {
  try {
    const res = await fetch("/api/dashboard-stats", { headers: {"Content-Type":"application/json"} });
    const data = await res.json();

    // Card 1: Readiness
    const rv = document.getElementById("stat-readiness-value");
    const rd = document.getElementById("stat-readiness-date");
    if (rv) rv.textContent = data.latest_score != null ? data.latest_score + "%" : "—";
    if (rd) rd.textContent = data.latest_score_date ? "Last: " + data.latest_score_date : "Not analysed yet";

    // Card 2: Total Analyses
    const av = document.getElementById("stat-analyses-value");
    if (av) av.textContent = data.total_analyses || 0;

    // Card 3: Skills
    const sv = document.getElementById("stat-skills-value");
    if (sv) sv.textContent = data.skills_count || 0;

    // Card 4: Chats
    const cv = document.getElementById("stat-chats-value");
    if (cv) cv.textContent = data.chat_count || 0;

    // Card 5: Skill Readiness
    const srv = document.getElementById("stat-skill-readiness-value");
    const srcard = document.getElementById("stat-skill-readiness");
    if (srv && srcard) {
      const score = data.latest_skill_gap_score;
      if (score != null) {
        srv.textContent = score + "%";
        srcard.classList.remove("stat-card--red", "stat-card--orange", "stat-card--green");
        const scoreInt = parseInt(score) || 0;
        if (scoreInt <= 40) {
          srcard.classList.add("stat-card--red");
        } else if (scoreInt <= 70) {
          srcard.classList.add("stat-card--orange");
        } else {
          srcard.classList.add("stat-card--green");
        }
      } else {
        srv.textContent = "—";
        srcard.classList.remove("stat-card--red", "stat-card--orange", "stat-card--green");
      }
    }

    // Score History Chart
    buildScoreChart(data.score_history || []);

    // Milestone tracker
    updateMilestoneTracker(data.milestones || {}, data.milestones_text || {});

    // Auto-trigger analysis for first time user if they have profile data but 0 analyses run yet
    if ((data.total_analyses || 0) === 0 && typeof hasProfile === "function" && hasProfile()) {
      console.log("First-time profile detected with 0 analysis runs. Auto-generating pathway...");
      setTimeout(() => {
        triggerDashboardAnalysis();
      }, 500);
    }

  } catch (err) {
    console.error("Failed to load dashboard stats:", err);
  }
}

// ── Score History Chart ───────────────────────────────────────────────
function buildScoreChart(history) {
  lastChartHistory = history;
  const placeholder = document.getElementById("score-chart-placeholder");
  const wrapper = document.getElementById("score-chart-wrapper");
  const canvas = document.getElementById("scoreHistoryChart");
  if (!canvas) return;

  if (!history || history.length < 2) {
    if (placeholder) placeholder.style.display = "";
    if (wrapper) wrapper.style.display = "none";
    return;
  }

  if (placeholder) placeholder.style.display = "none";
  if (wrapper) wrapper.style.display = "";

  const labels = history.map(h => h.date);
  const scores = history.map(h => h.score);
  const ctx = canvas.getContext("2d");

  const gradient = ctx.createLinearGradient(0, 0, canvas.width, 0);
  gradient.addColorStop(0, "#7c3aed");
  gradient.addColorStop(1, "#06b6d4");

  const bgGradient = ctx.createLinearGradient(0, 0, 0, 280);
  bgGradient.addColorStop(0, "rgba(124,58,237,0.15)");
  bgGradient.addColorStop(1, "rgba(6,182,212,0.02)");

  if (scoreChart) scoreChart.destroy();

  const isDark = document.documentElement.getAttribute("data-bs-theme") === "dark";
  const gridColor = isDark ? "rgba(51,65,85,0.5)" : "rgba(226,232,240,0.8)";
  const textColor = isDark ? "#94a3b8" : "#64748b";

  scoreChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [{
        label: "Readiness Score",
        data: scores,
        borderColor: gradient,
        backgroundColor: bgGradient,
        fill: true,
        tension: 0.4,
        pointBackgroundColor: "#7c3aed",
        pointBorderColor: "#fff",
        pointBorderWidth: 2,
        pointRadius: 5,
        pointHoverRadius: 7,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: isDark ? "#1e293b" : "#fff",
          titleColor: textColor,
          bodyColor: isDark ? "#f1f5f9" : "#0f172a",
          borderColor: isDark ? "#334155" : "#e2e8f0",
          borderWidth: 1,
          padding: 12,
          cornerRadius: 8,
          callbacks: {
            label: function(ctx) { return "Score: " + ctx.parsed.y + "%"; }
          }
        }
      },
      scales: {
        y: {
          min: 0, max: 100,
          grid: { color: gridColor },
          ticks: { color: textColor, stepSize: 20, callback: v => v + "%" }
        },
        x: {
          grid: { color: gridColor },
          ticks: { color: textColor }
        }
      }
    }
  });
}

// ── Milestone Tracker ─────────────────────────────────────────────────
function updateMilestoneTracker(milestones, milestonesText) {
  const keys = ["30_days", "90_days", "6_months"];
  keys.forEach(key => {
    const card = document.getElementById("ms-track-" + key);
    const checkbox = document.getElementById("ms-check-" + key);
    const status = document.getElementById("ms-status-" + key);
    const text = document.getElementById("ms-text-" + key);
    const ms = milestones[key] || {};

    if (text && milestonesText[key]) {
      text.textContent = milestonesText[key];
    }

    if (ms.completed) {
      if (card) card.classList.add("milestone--completed");
      if (checkbox) checkbox.checked = true;
      if (status) status.innerHTML = '<i class="bi bi-check-circle-fill" style="color:var(--accent-green)"></i> Completed' +
        (ms.completed_date ? " · " + ms.completed_date : "");
    } else {
      if (card) card.classList.remove("milestone--completed");
      if (checkbox) checkbox.checked = false;
      if (status) status.innerHTML = '<i class="bi bi-clock"></i> Pending';
    }
  });
}

async function toggleMilestone(key) {
  try {
    const res = await fetch("/api/milestone-complete", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify({ milestone: key }),
    });
    const data = await res.json();
    const card = document.getElementById("ms-track-" + key);
    const status = document.getElementById("ms-status-" + key);

    if (data.completed) {
      if (card) card.classList.add("milestone--completed");
      if (status) status.innerHTML = '<i class="bi bi-check-circle-fill" style="color:var(--accent-green)"></i> Completed · ' + data.completed_date;
      if (typeof showToast === "function") showToast("Milestone marked complete! 🎉", "success");
    } else {
      if (card) card.classList.remove("milestone--completed");
      if (status) status.innerHTML = '<i class="bi bi-clock"></i> Pending';
      if (typeof showToast === "function") showToast("Milestone unmarked.", "info");
    }
  } catch (err) {
    console.error("Milestone toggle failed:", err);
  }
}
window.toggleMilestone = toggleMilestone;

// Helper for relative time
function getRelativeTime(dateString) {
  if (!dateString) return "";
  try {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    if (isNaN(diffMs)) return "";

    const diffSec = Math.floor(diffMs / 1000);
    const diffMin = Math.floor(diffSec / 60);
    const diffHr  = Math.floor(diffMin / 60);
    const diffDays = Math.floor(diffHr / 24);

    if (diffSec < 60) return "Just now";
    if (diffMin < 60) return `${diffMin}m ago`;
    if (diffHr < 24) return `${diffHr}h ago`;
    if (diffDays === 1) return "Yesterday";
    if (diffDays < 7) return `${diffDays}d ago`;
    
    return date.toLocaleDateString([], { month: "short", day: "numeric" });
  } catch (e) {
    return "";
  }
}

function toggleMobileChats(show) {
  const container = document.getElementById("chats-sidebar-container");
  if (container) {
    if (show) {
      container.classList.add("active");
    } else {
      container.classList.remove("active");
    }
  }
}
window.toggleMobileChats = toggleMobileChats;

// ── Chat History Sidebar ──────────────────────────────────────────────
async function loadChatHistory() {
  const listEl = document.getElementById("chats-sidebar-list");
  if (!listEl) return;

  try {
    const res = await fetch("/api/chat-history", { headers: {"Content-Type":"application/json"} });
    if (!res.ok) return;
    const data = await res.json();
    const msgs = data.messages || [];

    if (!msgs.length) {
      listEl.innerHTML = `
        <div class="text-center py-4 text-muted">
          <i class="bi bi-chat-square" style="font-size:1.5rem; opacity:0.3;"></i>
          <p class="mt-2 mb-3 small">No chats yet — ask Compass something!</p>
          <a href="/chat" class="btn btn-outline-info btn-sm" style="font-size:0.8rem; border-color:var(--accent-cyan); color:var(--accent-cyan);">
            <i class="bi bi-chat-dots me-1"></i>Start Chatting
          </a>
        </div>`;
      return;
    }

    // We want the last 10 messages, but newest at the top (reverse chronological)
    const reversedMsgs = [...msgs].reverse();

    listEl.innerHTML = reversedMsgs.map((msg, index) => {
      const isUser = msg.role === "user";
      const badgeText = isUser ? "You" : "Compass";
      const badgeClass = isUser ? "chat-sidebar-badge--user" : "chat-sidebar-badge--ai";
      
      const content = msg.content || "";
      const previewText = content.length > 60 ? content.substring(0, 60) + "..." : content;
      const relativeTime = getRelativeTime(msg.timestamp);

      // Find the index of this message in the original chronological order
      const origIndex = msgs.length - 1 - index;

      return `
        <a href="/chat#msg-${origIndex}" class="chat-sidebar-entry">
          <div class="chat-sidebar-entry__header">
            <span class="chat-sidebar-badge ${badgeClass}">${badgeText}</span>
            <span class="chat-sidebar-time">${relativeTime}</span>
          </div>
          <div class="chat-sidebar-preview">${escapeHtml(previewText)}</div>
        </a>`;
    }).join("");
  } catch (err) {
    console.error("Failed to load chat history:", err);
  }
}

// ── Dashboard Form Analysis Trigger ───────────────────────────────────
async function triggerDashboardAnalysis(e) {
  if (e) e.preventDefault();
  const genBtn = document.getElementById("generate-analysis-btn");
  if (!genBtn) return;

  genBtn.disabled = true;
  genBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analysing Profile…';
  if (typeof setStatus === "function") setStatus("Generating Pathway Analysis…");
  if (typeof showThinking === "function") showThinking();

  const dashboardContent = document.getElementById("dashboardContent");
  if (dashboardContent) dashboardContent.style.display = "none";

  const formData = {
    name: (document.getElementById("form-name") || {}).value || "",
    domain: (document.getElementById("form-domain") || {}).value || "",
    experience: (document.getElementById("form-experience") || {}).value || "",
    skills: (document.getElementById("form-skills") || {}).value || "",
    goal: (document.getElementById("form-goal") || {}).value || "",
    timeline: (document.getElementById("form-timeline") || {}).value || "6 Months",
    work_type: (document.getElementById("form-worktype") || {}).value || "Any",
  };

  try {
    await runAgenticSteps();

    const res = await fetch("/api/analyze", {
      method: "POST",
      headers: {"Content-Type":"application/json"},
      body: JSON.stringify(formData),
    });
    const data = await res.json();

    const agenticSec = document.getElementById("agentic-section");
    if (agenticSec) agenticSec.style.display = "none";

    if (data.error) {
      if (typeof showToast === "function") showToast(data.error, "error");
      if (typeof setStatus === "function") setStatus("Error", true);
      return;
    }

    if (dashboardContent) {
      dashboardContent.style.display = "";
      dashboardContent.classList.add("fade-in");
    }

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

    // Refresh stats and milestone data
    loadDashboardStats();

    if (typeof setStatus === "function") setStatus("Dashboard Ready");
    if (typeof showToast === "function") showToast("Dashboard populated! 🎯", "success");

  } catch (err) {
    const agenticSec = document.getElementById("agentic-section");
    if (agenticSec) agenticSec.style.display = "none";
    if (typeof showToast === "function") showToast("Analysis trigger failed.", "error");
    if (typeof setStatus === "function") setStatus("Error", true);
    console.error(err);
  } finally {
    genBtn.disabled = false;
    genBtn.innerHTML = '<i class="bi bi-cpu-fill me-2"></i>Generate Pathway';
    if (typeof hideThinking === "function") hideThinking();
  }
}

// ── Init on DOM Load ──────────────────────────────────────────────────
window.addEventListener("DOMContentLoaded", () => {
  // Only run on dashboard page
  if (!document.getElementById("stat-cards-grid")) return;

  loadDashboardStats();

  // Auto-populate form fields from careercompass_profile
  try {
    const rawProfile = localStorage.getItem("careercompass_profile");
    if (rawProfile) {
      const profile = JSON.parse(rawProfile);
      
      const nameInput = document.getElementById("form-name");
      if (nameInput && !nameInput.value && profile.name) {
        nameInput.value = profile.name;
      }
      
      const domainSelect = document.getElementById("form-domain");
      if (domainSelect && profile.domain) {
        for (let i = 0; i < domainSelect.options.length; i++) {
          if (domainSelect.options[i].value === profile.domain || domainSelect.options[i].text === profile.domain) {
            domainSelect.selectedIndex = i;
            break;
          }
        }
      }
      
      const expSelect = document.getElementById("form-experience");
      if (expSelect && profile.experience) {
        const expVal = profile.experience.toLowerCase();
        let targetVal = "";
        if (expVal.includes("student") || expVal.includes("academic")) {
          targetVal = "Student / No Experience";
        } else if (expVal.includes("entry") || expVal.includes("0-2") || expVal.includes("junior") || expVal.includes("fresher")) {
          targetVal = "Fresher (0-1 year)";
        } else if (expVal.includes("mid") || expVal.includes("2-5")) {
          targetVal = "Mid-Level (3-5 years)";
        } else if (expVal.includes("senior") || expVal.includes("5+")) {
          targetVal = "Senior (5-8 years)";
        }
        
        if (targetVal) {
          for (let i = 0; i < expSelect.options.length; i++) {
            if (expSelect.options[i].value === targetVal || expSelect.options[i].text === targetVal) {
              expSelect.selectedIndex = i;
              break;
            }
          }
        }
      }

      const goalText = document.getElementById("form-goal");
      if (goalText && !goalText.value && profile.goal) {
        goalText.value = profile.goal;
      }

      const skillsInput = document.getElementById("form-skills");
      if (skillsInput && !skillsInput.value && profile.skills) {
        skillsInput.value = profile.skills;
      }
    }
  } catch (e) {
    console.error("Error auto-populating from profile:", e);
  }
  loadChatHistory();

  const form = document.getElementById("pathway-form");
  if (form) {
    form.addEventListener("submit", triggerDashboardAnalysis);
  }

  // Dismiss Re-engagement Message Click Handler
  const dismissBtn = document.getElementById("dismiss-re-engagement-btn");
  if (dismissBtn) {
    dismissBtn.addEventListener("click", async () => {
      try {
        await fetch("/api/dismiss-engagement", {
          method: "POST",
          headers: { "Content-Type": "application/json" }
        });
        if (typeof showToast === "function") {
          showToast("Greeting dismissed.", "info");
        }
      } catch (err) {
        console.error("Failed to dismiss re-engagement message:", err);
      }
    });
  }
});


// Redraw chart on theme toggle to dynamically adapt grid/text colors
document.addEventListener("DOMContentLoaded", () => {
  const themeToggle = document.getElementById("darkModeToggle");
  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      setTimeout(() => {
        if (scoreChart && lastChartHistory && lastChartHistory.length) {
          buildScoreChart(lastChartHistory);
        }
      }, 80);
    });
  }
});
