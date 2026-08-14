const API_BASE = "http://127.0.0.1:8000/api";

const Auth = {
  getToken() {
    return localStorage.getItem("bhashavibe_jwt");
  },

  setToken(token) {
    localStorage.setItem("bhashavibe_jwt", token);
  },

  clearToken() {
    localStorage.removeItem("bhashavibe_jwt");
    localStorage.removeItem("bhashavibe_user");
  },

  isAuthenticated() {
    return !!this.getToken();
  },

  getAuthHeaders() {
    const token = this.getToken();
    return {
      "Content-Type": "application/json",
      "Authorization": token ? `Bearer ${token}` : ""
    };
  },

  async register(email, username, password, fullName, selectedLanguage) {
    const res = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email,
        username,
        password,
        full_name: fullName || "Learner",
        selected_language: selectedLanguage || "Hindi"
      })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Registration failed");
    }
    const data = await res.json();
    this.setToken(data.access_token);
    return data;
  },

  async login(usernameOrEmail, password) {
    const res = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username_or_email: usernameOrEmail,
        password
      })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Login failed");
    }
    const data = await res.json();
    this.setToken(data.access_token);
    return data;
  },

  async getProfile() {
    const res = await fetch(`${API_BASE}/auth/me`, {
      headers: this.getAuthHeaders()
    });
    if (!res.ok) {
      if (res.status === 401) {
        this.clearToken();
      }
      throw new Error("Failed to fetch user profile");
    }
    return await res.json();
  },

  async updateProfile(fullName, selectedLanguage, avatarEmoji) {
    const res = await fetch(`${API_BASE}/profile/update`, {
      method: "PUT",
      headers: this.getAuthHeaders(),
      body: JSON.stringify({
        full_name: fullName,
        selected_language: selectedLanguage,
        avatar_emoji: avatarEmoji
      })
    });
    if (!res.ok) throw new Error("Failed to update profile");
    return await res.json();
  }
};
