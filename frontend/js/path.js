const PathManager = {
  lessons: [],

  async renderPath(language) {
    const container = document.getElementById("path-nodes-container");
    if (!container) return;

    container.innerHTML = `<div style="text-align: center; color: var(--text-muted); padding: 2rem;">Loading learning path for ${language}...</div>`;

    try {
      const res = await fetch(`${API_BASE}/learning-path?language=${encodeURIComponent(language)}`, {
        headers: Auth.getAuthHeaders()
      });
      if (!res.ok) throw new Error("Failed to load learning path");
      this.lessons = await res.json();
      this.drawNodes();
    } catch (e) {
      console.error(e);
      container.innerHTML = `<div style="color: #ef4444; text-align: center;">Failed to load path. Please check authentication.</div>`;
    }
  },

  drawNodes() {
    const container = document.getElementById("path-nodes-container");
    if (!container) return;

    if (!this.lessons || this.lessons.length === 0) {
      container.innerHTML = `<div style="text-align: center; color: var(--text-muted); padding: 2rem;">No lessons found for this language. Switch language or take initial assessment!</div>`;
      return;
    }

    let html = `<div class="path-container">`;

    this.lessons.forEach((l, idx) => {
      // Determine node status
      let statusClass = "locked";
      let icon = "🔒";

      if (l.is_completed) {
        statusClass = "completed";
        icon = "⭐";
      } else if (idx === 0 || (this.lessons[idx - 1] && this.lessons[idx - 1].is_completed)) {
        statusClass = "unlocked";
        icon = l.category === "Voice" ? "🎙️" : "📖";
      }

      // Curved zigzag offset calculation
      const offset = (idx % 2 === 0) ? -40 : 40;

      html += `
        <div class="path-node-wrapper" style="transform: translateX(${offset}px);">
          <div class="path-node ${statusClass}" onclick="PathManager.onNodeClick(${l.id})">
            ${icon}
          </div>
          <div class="node-title">${l.title}</div>
          <div class="node-desc">${l.category} • ${l.difficulty}</div>
        </div>
      `;
    });

    html += `</div>`;
    container.innerHTML = html;
  },

  onNodeClick(lessonId) {
    const lesson = this.lessons.find(l => l.id === lessonId);
    if (!lesson) return;

    // Check unlock condition
    const idx = this.lessons.findIndex(l => l.id === lessonId);
    const isUnlocked = idx === 0 || lesson.is_completed || (this.lessons[idx - 1] && this.lessons[idx - 1].is_completed);

    if (!isUnlocked) {
      alert("🔒 Complete previous lessons to unlock this milestone!");
      return;
    }

    QuizEngine.startLesson(lesson);
  }
};
