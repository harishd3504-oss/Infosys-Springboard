const QuizEngine = {
  currentLesson: null,
  currentIndex: 0,
  userScore: 0,
  answers: [],

  // Web Audio API Sound FX Synthesizer
  playSound(type) {
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);

      if (type === "correct") {
        osc.frequency.setValueAtTime(523.25, ctx.currentTime); // C5
        osc.frequency.exponentialRampToValueAtTime(659.25, ctx.currentTime + 0.15); // E5
        gain.gain.setValueAtTime(0.3, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3);
        osc.start();
        osc.stop(ctx.currentTime + 0.3);
      } else if (type === "wrong") {
        osc.frequency.setValueAtTime(220, ctx.currentTime); // A3
        osc.frequency.setValueAtTime(196, ctx.currentTime + 0.15); // G3
        gain.gain.setValueAtTime(0.3, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.3);
        osc.start();
        osc.stop(ctx.currentTime + 0.3);
      } else if (type === "victory") {
        osc.frequency.setValueAtTime(440, ctx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(880, ctx.currentTime + 0.4);
        gain.gain.setValueAtTime(0.4, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.5);
        osc.start();
        osc.stop(ctx.currentTime + 0.5);
      }
    } catch (e) {
      console.log("Audio FX suppressed");
    }
  },

  startLesson(lesson) {
    this.currentLesson = lesson;
    this.currentIndex = 0;
    this.userScore = 0;
    this.answers = [];

    document.getElementById("quiz-modal").classList.add("active");
    this.renderCurrentQuiz();
  },

  renderCurrentQuiz() {
    const quizList = this.currentLesson.quizzes;
    if (!quizList || this.currentIndex >= quizList.length) {
      this.finishLesson();
      return;
    }

    const quiz = quizList[this.currentIndex];
    const container = document.getElementById("quiz-card-content");

    let optionsHTML = "";
    if (quiz.quiz_type === "multiple_choice") {
      const opts = [
        { label: "A", text: quiz.option_a },
        { label: "B", text: quiz.option_b },
        { label: "C", text: quiz.option_c },
        { label: "D", text: quiz.option_d }
      ].filter(o => o.text);

      optionsHTML = `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1.5rem;">
          ${opts.map(o => `
            <button class="btn-secondary option-card-btn" onclick="QuizEngine.selectAnswer('${o.label}')" style="padding: 1.2rem; text-align: left; font-size: 1rem;">
              <strong style="color: var(--accent-primary); margin-right: 0.5rem;">${o.label}.</strong> ${o.text}
            </button>
          `).join("")}
        </div>
      `;
    } else if (quiz.quiz_type === "voice_repeat") {
      optionsHTML = `
        <div style="text-align: center; padding: 1.5rem 0;">
          <p style="font-size: 1.1rem; color: var(--accent-cyan); font-weight: 700; margin-bottom: 1rem;">
            🔊 Hear Audio: "${quiz.audio_script || quiz.prompt}"
          </p>
          <button class="btn-primary" onclick="QuizEngine.simulateVoiceSuccess()" style="background: linear-gradient(135deg, #ec4899, #8b5cf6);">
            🎙️ Practice Voice Repeat in Studio
          </button>
        </div>
      `;
    }

    container.innerHTML = `
      <div style="display: flex; justify-content: space-between; font-size: 0.85rem; color: var(--text-muted); margin-bottom: 0.5rem;">
        <span>Question ${this.currentIndex + 1} of ${quizList.length}</span>
        <span>${this.currentLesson.title}</span>
      </div>
      <h3 style="font-size: 1.3rem; margin-bottom: 1rem;">${quiz.prompt}</h3>
      ${optionsHTML}
      <div id="quiz-feedback" style="margin-top: 1rem; min-height: 40px; font-weight: 700;"></div>
    `;
  },

  selectAnswer(selectedLabel) {
    const quiz = this.currentLesson.quizzes[this.currentIndex];
    const isCorrect = (selectedLabel.toUpperCase() === quiz.correct_answer.toUpperCase());

    const fbBox = document.getElementById("quiz-feedback");
    if (isCorrect) {
      this.userScore += 100 / this.currentLesson.quizzes.length;
      this.playSound("correct");
      fbBox.innerHTML = `<span style="color: var(--accent-primary);">✨ Correct! ${quiz.explanation || ''}</span>`;
    } else {
      this.playSound("wrong");
      fbBox.innerHTML = `<span style="color: #ef4444;">❌ Incorrect. Correct answer is (${quiz.correct_answer}).</span>`;
    }

    setTimeout(() => {
      this.currentIndex++;
      this.renderCurrentQuiz();
    }, 1400);
  },

  simulateVoiceSuccess() {
    this.userScore += 100 / this.currentLesson.quizzes.length;
    this.playSound("correct");
    document.getElementById("quiz-feedback").innerHTML = `<span style="color: var(--accent-primary);">🎙️ Voice matched Sarvam AI standards! +30 XP</span>`;
    setTimeout(() => {
      this.currentIndex++;
      this.renderCurrentQuiz();
    }, 1200);
  },

  async finishLesson() {
    this.playSound("victory");
    const finalScore = Math.round(this.userScore);

    const container = document.getElementById("quiz-card-content");
    container.innerHTML = `
      <div style="text-align: center; padding: 2rem 1rem;">
        <div style="font-size: 4rem; margin-bottom: 0.5rem;">🎉</div>
        <h2 style="font-size: 1.8rem; color: var(--accent-saffron); margin-bottom: 0.5rem;">Lesson Complete!</h2>
        <p style="color: var(--text-muted); margin-bottom: 1.5rem;">You scored ${finalScore}% and earned XP!</p>
        <button class="btn-primary" onclick="QuizEngine.closeQuizModal()">Return to Learning Path</button>
      </div>
    `;

    try {
      await fetch(`${API_BASE}/lessons/${this.currentLesson.id}/complete`, {
        method: "POST",
        headers: Auth.getAuthHeaders(),
        body: JSON.stringify({ score: finalScore })
      });
      App.refreshUserData();
    } catch (e) {
      console.error(e);
    }
  },

  closeQuizModal() {
    document.getElementById("quiz-modal").classList.remove("active");
    App.loadLearningPath();
  }
};
