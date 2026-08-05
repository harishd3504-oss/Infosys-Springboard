const App = {
  currentUserProfile: null,

  async init() {
    VoiceStudio.initVisualizer();

    if (Auth.isAuthenticated()) {
      try {
        await this.refreshUserData();
        this.switchTab("path");
      } catch (err) {
        this.showAuthModal();
      }
    } else {
      this.showAuthModal();
    }
  },

  async refreshUserData() {
    this.currentUserProfile = await Auth.getProfile();
    this.updateHeaderStats();
  },

  updateHeaderStats() {
    const p = this.currentUserProfile;
    if (!p) return;

    document.getElementById("stat-xp").innerText = `${p.xp} XP`;
    document.getElementById("stat-streak").innerText = `${p.streak_days} 🔥`;
    document.getElementById("stat-lang").innerText = p.selected_language;
    document.getElementById("user-avatar-badge").innerText = p.avatar_emoji || "🚀";
    document.getElementById("user-name-label").innerText = `${p.full_name} (${p.level_tier})`;

    // Hide auth modal if active
    document.getElementById("auth-modal").classList.remove("active");
  },

  switchTab(tabName) {
    document.querySelectorAll(".tab-pane").forEach(pane => pane.classList.remove("active"));
    document.querySelectorAll(".nav-btn").forEach(btn => btn.classList.remove("active"));

    const targetPane = document.getElementById(`pane-${tabName}`);
    const targetNav = document.getElementById(`nav-${tabName}`);

    if (targetPane) targetPane.classList.add("active");
    if (targetNav) targetNav.classList.add("active");

    if (tabName === "path") {
      this.loadLearningPath();
    } else if (tabName === "diagnostic") {
      this.loadDiagnosticAssessment();
    } else if (tabName === "leaderboard") {
      this.loadLeaderboardAndBadges();
    }
  },

  loadLearningPath() {
    const lang = this.currentUserProfile ? this.currentUserProfile.selected_language : "Hindi";
    PathManager.renderPath(lang);
  },

  async loadDiagnosticAssessment() {
    const lang = this.currentUserProfile ? this.currentUserProfile.selected_language : "Hindi";
    const container = document.getElementById("diagnostic-questions-box");
    container.innerHTML = `<div style="text-align: center; padding: 2rem;">Loading diagnostic questions for ${lang}...</div>`;

    try {
      const res = await fetch(`${API_BASE}/assessments/initial/${encodeURIComponent(lang)}`);
      const questions = await res.json();

      if (!questions || questions.length === 0) {
        container.innerHTML = `<div>No questions found for ${lang}.</div>`;
        return;
      }

      container.innerHTML = `
        <form id="diag-form" onsubmit="App.submitDiagnostic(event)">
          ${questions.map((q, i) => `
            <div style="background: var(--bg-surface-elevated); padding: 1.25rem; border-radius: 12px; margin-bottom: 1rem; border: 1px solid var(--border-glass);">
              <h4 style="font-size: 1.1rem; margin-bottom: 0.75rem; color: var(--accent-cyan);">Q${i + 1}. ${q.question}</h4>
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem;">
                <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; padding: 0.6rem; background: rgba(0,0,0,0.2); border-radius: 6px;">
                  <input type="radio" name="q_${q.id}" value="A" required /> A. ${q.option_a}
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; padding: 0.6rem; background: rgba(0,0,0,0.2); border-radius: 6px;">
                  <input type="radio" name="q_${q.id}" value="B" /> B. ${q.option_b}
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; padding: 0.6rem; background: rgba(0,0,0,0.2); border-radius: 6px;">
                  <input type="radio" name="q_${q.id}" value="C" /> C. ${q.option_c}
                </label>
                <label style="display: flex; align-items: center; gap: 0.5rem; cursor: pointer; padding: 0.6rem; background: rgba(0,0,0,0.2); border-radius: 6px;">
                  <input type="radio" name="q_${q.id}" value="D" /> D. ${q.option_d}
                </label>
              </div>
            </div>
          `).join("")}
          <button type="submit" class="btn-primary" style="width: 100%; margin-top: 1rem;">Submit Diagnostic & Get Skill Evaluation</button>
        </form>
      `;
    } catch (err) {
      console.error(err);
      container.innerHTML = `<div style="color: #ef4444;">Error loading assessment.</div>`;
    }
  },

  async submitDiagnostic(e) {
    e.preventDefault();
    const form = document.getElementById("diag-form");
    const formData = new FormData(form);
    const answers = {};

    for (let [key, val] of formData.entries()) {
      if (key.startswith("q_")) {
        const qId = key.replace("q_", "");
        answers[qId] = val;
      }
    }

    const lang = this.currentUserProfile ? this.currentUserProfile.selected_language : "Hindi";

    try {
      const res = await fetch(`${API_BASE}/assessments/submit`, {
        method: "POST",
        headers: Auth.getAuthHeaders(),
        body: JSON.stringify({
          language: lang,
          answers
        })
      });
      if (!res.ok) throw new Error("Assessment submission failed");
      const result = await res.json();

      await this.refreshUserData();

      document.getElementById("diagnostic-questions-box").innerHTML = `
        <div style="text-align: center; padding: 2.5rem;" class="glass-card">
          <div style="font-size: 3.5rem; margin-bottom: 0.5rem;">🎓</div>
          <h2 style="color: var(--accent-saffron); font-size: 1.8rem;">Evaluation Result: ${result.recommended_level}</h2>
          <p style="font-size: 1.1rem; margin: 1rem 0; color: var(--text-main);">${result.message}</p>
          <div style="font-weight: 700; font-size: 1.2rem; color: var(--accent-primary); margin-bottom: 1.5rem;">Score: ${result.score_percentage}% (${result.correct_count}/${result.total_count})</div>
          <button class="btn-primary" onclick="App.switchTab('path')">Go to Personalized Learning Path</button>
        </div>
      `;
    } catch (err) {
      console.error(err);
      alert("Submission error. Please make sure all questions are answered.");
    }
  },

  async loadLeaderboardAndBadges() {
    // 1. Leaderboard
    try {
      const resLB = await fetch(`${API_BASE}/gamification/leaderboard`);
      const leaderboard = await resLB.json();
      const lbTable = document.getElementById("leaderboard-body");
      if (lbTable) {
        lbTable.innerHTML = leaderboard.map(e => `
          <tr>
            <td><strong>#${e.rank}</strong></td>
            <td>${e.avatar_emoji} ${e.username}</td>
            <td>${e.selected_language}</td>
            <td><span style="padding: 0.2rem 0.5rem; background: var(--bg-surface); border-radius: 4px; font-size: 0.8rem;">${e.level_tier}</span></td>
            <td><strong style="color: var(--accent-saffron);">${e.xp} XP</strong></td>
          </tr>
        `).join("");
      }
    } catch (e) {
      console.error(e);
    }

    // 2. Badges
    try {
      const resB = await fetch(`${API_BASE}/gamification/badges`, { headers: Auth.getAuthHeaders() });
      const badges = await resB.json();
      const bgGrid = document.getElementById("badge-grid-box");
      if (bgGrid) {
        bgGrid.innerHTML = badges.map(b => `
          <div class="badge-card ${b.unlocked ? 'unlocked' : 'locked'}">
            <div class="badge-icon">${b.icon}</div>
            <h4 style="margin-bottom: 0.2rem;">${b.name}</h4>
            <p style="font-size: 0.8rem; color: var(--text-muted);">${b.description}</p>
            <div style="margin-top: 0.5rem; font-weight: 700; color: var(--accent-saffron); font-size: 0.85rem;">+${b.xp_reward} XP</div>
          </div>
        `).join("");
      }
    } catch (e) {
      console.error(e);
    }
  },

  showAuthModal() {
    document.getElementById("auth-modal").classList.add("active");
  },

  async handleAuthSubmit(e) {
    e.preventDefault();
    const isRegister = document.getElementById("auth-is-register").value === "true";
    const email = document.getElementById("auth-email").value.trim();
    const username = document.getElementById("auth-username").value.trim();
    const password = document.getElementById("auth-password").value.trim();
    const fullName = document.getElementById("auth-fullname").value.trim();
    const lang = document.getElementById("auth-language").value;

    const errBox = document.getElementById("auth-error-msg");
    errBox.innerText = "";

    try {
      if (isRegister) {
        await Auth.register(email, username, password, fullName, lang);
      } else {
        await Auth.login(username || email, password);
      }
      await this.refreshUserData();
      this.switchTab("path");
    } catch (err) {
      errBox.innerText = err.message;
    }
  },

  toggleAuthMode() {
    const isRegisterInput = document.getElementById("auth-is-register");
    const isRegister = isRegisterInput.value === "true";

    isRegisterInput.value = !isRegister;
    document.getElementById("auth-modal-title").innerText = isRegister ? "Sign In to BhashaVibe" : "Join BhashaVibe";
    document.getElementById("auth-submit-btn").innerText = isRegister ? "Login" : "Create Account & Start";
    document.getElementById("auth-toggle-link").innerText = isRegister ? "Need an account? Register here" : "Already have an account? Login";
    
    document.getElementById("auth-register-fields").style.display = isRegister ? "none" : "block";
  },

  async changeLanguage(newLang) {
    if (!this.currentUserProfile) return;
    try {
      await Auth.updateProfile(this.currentUserProfile.full_name, newLang, this.currentUserProfile.avatar_emoji);
      await this.refreshUserData();
      this.loadLearningPath();
    } catch (e) {
      console.error(e);
    }
  }
};

window.addEventListener("DOMContentLoaded", () => App.init());
