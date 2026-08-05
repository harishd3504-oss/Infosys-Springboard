const TutorAgent = {
  chatHistory: [],

  async sendMessage(customText = null) {
    const inputEl = document.getElementById("chat-input");
    const message = customText || (inputEl ? inputEl.value.trim() : "");
    if (!message) return;

    if (inputEl) inputEl.value = "";

    // Render User Message
    this.renderMessage(message, "user");

    const profile = App.currentUserProfile || { selected_language: "Hindi", level_tier: "Beginner" };

    try {
      const res = await fetch(`${API_BASE}/tutor/chat`, {
        method: "POST",
        headers: Auth.getAuthHeaders(),
        body: JSON.stringify({
          message,
          language: profile.selected_language || "Hindi",
          user_level: profile.level_tier || "Beginner"
        })
      });

      if (!res.ok) throw new Error("Tutor response failed");
      const data = await res.json();
      this.renderTutorReply(data);
    } catch (err) {
      console.error(err);
      this.renderMessage("Sorry, Sarvam AI Tutor service was unable to process the request. Please try again.", "tutor");
    }
  },

  renderMessage(text, sender) {
    const box = document.getElementById("chat-history");
    if (!box) return;

    const div = document.createElement("div");
    div.className = `msg-bubble ${sender}`;
    div.innerText = text;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  },

  renderTutorReply(data) {
    const box = document.getElementById("chat-history");
    if (!box) return;

    const div = document.createElement("div");
    div.className = "msg-bubble tutor";
    div.innerHTML = `
      <div style="font-weight: 700; font-size: 1.05rem; color: var(--accent-cyan); margin-bottom: 0.3rem;">🤖 Sarvam AI Tutor</div>
      <div>${data.reply}</div>
      <div style="font-size: 0.85rem; color: var(--text-muted); margin-top: 0.4rem; font-style: italic;">💡 Translation: ${data.translated_text}</div>
      ${data.grammar_tip ? `<div style="font-size: 0.8rem; color: var(--accent-saffron); margin-top: 0.3rem;">📌 Tip: ${data.grammar_tip}</div>` : ""}
      ${data.suggested_replies && data.suggested_replies.length ? `
        <div style="display: flex; gap: 0.5rem; margin-top: 0.75rem; flex-wrap: wrap;">
          ${data.suggested_replies.map(r => `
            <button class="btn-secondary" onclick="TutorAgent.sendMessage('${r.replace(/'/g, "\\'")}')" style="padding: 0.3rem 0.75rem; font-size: 0.8rem;">
              💬 ${r}
            </button>
          `).join("")}
        </div>
      ` : ""}
    `;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }
};
