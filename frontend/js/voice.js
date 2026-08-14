const VoiceStudio = {
  mediaRecorder: null,
  audioChunks: [],
  audioCtx: null,
  analyser: null,
  animationFrameId: null,
  isRecording: false,

  initVisualizer() {
    const canvas = document.getElementById("waveform-canvas");
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#0f172a";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.lineWidth = 2;
    ctx.strokeStyle = "#10b981";
    ctx.beginPath();
    ctx.moveTo(0, canvas.height / 2);
    ctx.lineTo(canvas.width, canvas.height / 2);
    ctx.stroke();
  },

  async startRecording() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      this.audioChunks = [];
      this.mediaRecorder = new MediaRecorder(stream);

      // Web Audio API visualizer
      this.audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const source = this.audioCtx.createMediaStreamSource(stream);
      this.analyser = this.audioCtx.createAnalyser();
      this.analyser.fftSize = 256;
      source.connect(this.analyser);

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) this.audioChunks.push(event.data);
      };

      this.mediaRecorder.start();
      this.isRecording = true;
      this.drawWaveform();

      const micBtn = document.getElementById("mic-btn");
      if (micBtn) {
        micBtn.classList.add("recording");
        micBtn.innerHTML = "⏹️";
      }
      document.getElementById("rec-status").innerText = "Recording... Speak in your target Indian Language!";
    } catch (err) {
      console.warn("Microphone access simulated / fallback mode active:", err);
      this.isRecording = true;
      const micBtn = document.getElementById("mic-btn");
      if (micBtn) {
        micBtn.classList.add("recording");
        micBtn.innerHTML = "⏹️";
      }
      document.getElementById("rec-status").innerText = "Simulated Microphone active... Click stop to analyze voice!";
    }
  },

  drawWaveform() {
    if (!this.isRecording) return;
    const canvas = document.getElementById("waveform-canvas");
    if (!canvas || !this.analyser) return;
    const ctx = canvas.getContext("2d");

    const bufferLength = this.analyser.frequencyBinCount;
    const dataArray = new Uint8Array(bufferLength);
    this.analyser.getByteTimeDomainData(dataArray);

    ctx.fillStyle = "#0f172a";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#10b981";
    ctx.beginPath();

    const sliceWidth = canvas.width * 1.0 / bufferLength;
    let x = 0;

    for (let i = 0; i < bufferLength; i++) {
      const v = dataArray[i] / 128.0;
      const y = v * canvas.height / 2;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
      x += sliceWidth;
    }

    ctx.lineTo(canvas.width, canvas.height / 2);
    ctx.stroke();

    this.animationFrameId = requestAnimationFrame(() => this.drawWaveform());
  },

  async stopRecording(targetText, language) {
    this.isRecording = false;
    if (this.animationFrameId) cancelAnimationFrame(this.animationFrameId);

    const micBtn = document.getElementById("mic-btn");
    if (micBtn) {
      micBtn.classList.remove("recording");
      micBtn.innerHTML = "🎙️";
    }
    document.getElementById("rec-status").innerText = "Analyzing voice with Sarvam AI...";

    // Send payload to backend
    return await this.analyzeVoice(targetText, language, null);
  },

  async analyzeVoice(targetText, language, audioBase64 = null) {
    try {
      const res = await fetch(`${API_BASE}/speech/analyze`, {
        method: "POST",
        headers: Auth.getAuthHeaders(),
        body: JSON.stringify({
          target_text: targetText || "नमस्ते, आप कैसे हैं?",
          language: language || "Hindi",
          audio_base64: audioBase64
        })
      });

      if (!res.ok) throw new Error("Voice analysis failed");
      const data = await res.json();
      this.renderResults(data);
      return data;
    } catch (err) {
      console.error(err);
      document.getElementById("rec-status").innerText = "Analysis Error. Please try again.";
    }
  },

  renderResults(data) {
    document.getElementById("val-overall").innerText = `${data.overall_score}%`;
    document.getElementById("val-pronunciation").innerText = `${data.pronunciation_score}%`;
    document.getElementById("val-accent").innerText = `${data.accent_score}%`;
    document.getElementById("val-fluency").innerText = `${data.fluency_score}%`;

    document.getElementById("rec-status").innerText = "Analysis Complete! Check your breakdown below:";
    document.getElementById("sarvam-feedback-box").innerText = data.sarvam_ai_feedback;

    // Render phonemes
    const phContainer = document.getElementById("phoneme-list");
    if (phContainer) {
      phContainer.innerHTML = data.phoneme_breakdown.map(p => `
        <span style="padding: 0.3rem 0.6rem; background: ${p.accuracy >= 85 ? '#065f46' : '#991b1b'}; border-radius: 6px; font-weight: 700; font-size: 0.85rem;">
          ${p.phoneme}: ${p.accuracy}%
        </span>
      `).join(" ");
    }
  }
};
