import axios from "axios";

const api = axios.create({ baseURL: "/api" });

// Auth interceptors
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
      window.location.hash = "#/login";
    }
    return Promise.reject(err);
  }
);

// ═══ Auth ══════════════════════
export const authApi = {
  register: (data: any) => api.post("/auth/register", data),
  login: (data: any) => api.post("/auth/login", data),
  captchaUrl: (username: string) => `/api/auth/captcha?username=${username}`,
  sendSms: (phone: string) => api.post(`/auth/sms-code?phone=${phone}`),
  forgotSendCode: (username: string, phone: string) => api.post("/auth/forgot-password/send-code", { username, phone }),
  forgotReset: (username: string, phone: string, code: string, new_password: string) => api.post("/auth/forgot-password/reset", { username, phone, code, new_password }),
  loginByPhone: (phone: string, sms_code: string) => api.post("/auth/login/phone", { phone, sms_code }),
};

// ═══ Cities ════════════════════
export const cityApi = {
  list: () => api.get("/cities/"),
  create: (data: any) => api.post("/cities/", data),
  update: (id: number, data: any) => api.put(`/cities/${id}`, data),
  delete: (id: number) => api.delete(`/cities/${id}`),
};

// ═══ Content ══════════════════
export const contentApi = {
  attractions: (cityId?: number) => api.get("/attractions", { params: { city_id: cityId } }),
  restaurants: (cityId?: number) => api.get("/restaurants", { params: { city_id: cityId } }),
  upload: (file: File) => { const fd = new FormData(); fd.append("file", file); return api.post("/upload", fd); },

  // Notes
  notes: (params?: Record<string, any>) => api.get("/notes", { params }),
  createNote: (data: any) => api.post("/notes", data),
  updateNote: (id: number, data: any) => api.put(`/notes/${id}`, data),
  deleteNote: (id: number) => api.delete(`/notes/${id}`),

  // Comments
  comments: (noteId: number) => api.get(`/notes/${noteId}/comments`),
  addComment: (noteId: number, content: string, imageUrls?: string, parentId?: number, replyToUserId?: number) =>
    api.post(`/notes/${noteId}/comments`, { content, image_urls: imageUrls || "[]", parent_id: parentId || null, reply_to_user_id: replyToUserId || null }),

  // Likes & Favorites
  toggleLike: (noteId: number) => api.post(`/notes/${noteId}/like`),
  favorites: () => api.get("/favorites"),
  toggleFavorite: (itemType: string, itemId: number) => api.post(`/favorites?item_type=${itemType}&item_id=${itemId}`),
};

// ═══ AI Tools ═════════════════
export const aiApi = {
  weather: (city: string, days = 7) => api.get("/ai/weather", { params: { city, days } }),
  budget: (city: string, days: number, people = 1, budget = 3000) => api.get("/ai/budget", { params: { city, days, people, budget } }),
  packing: (city: string, days: number, season = "春季") => api.get("/ai/packing", { params: { city, days, season } }),
  itinerary: (city: string, days: number, interests = "综合") => api.get("/ai/itinerary", { params: { city, days, interests } }),
  food: (city: string, cuisine = "") => api.get("/ai/food", { params: { city, cuisine } }),
  knowledgeList: () => api.get("/ai/knowledge/list"),
  uploadKnowledge: (file: File) => { const fd = new FormData(); fd.append("file", file); return api.post("/ai/knowledge/upload", fd); },
  queryKnowledge: (question: string) => api.post("/ai/knowledge/query", { question }),
  deleteKnowledge: (id: number) => api.delete(`/ai/knowledge/${id}`),
  chat: (message: string, sessionId: string) => api.post("/ai/chat", { message, session_id: sessionId }),
  clearChat: (sessionId: string) => api.delete(`/ai/chat/${sessionId}`),
  translate: (text: string, target = "中文") => api.get("/ai/translate", { params: { text, target } }),
  visa: (nationality: string, destination: string) => api.get("/ai/visa", { params: { nationality, destination } }),
  toolbox: (params: Record<string, string>) => api.get("/ai/toolbox", { params }),
  calendar: (city: string, preference = "综合") => api.get("/ai/calendar", { params: { city, preference } }),
  emergency: (city: string) => api.get("/ai/emergency", { params: { city } }),
  search: (q: string) => api.get("/ai/search", { params: { q } }),
  notifications: () => api.get("/ai/notifications"),
  markAllRead: () => api.put("/ai/notifications/read-all"),
};

// ═══ Profile ══════════════════
export const profileApi = {
  get: () => api.get("/profile"),
  myNotes: (status = "published", page = 1, pageSize = 10) => api.get("/profile/notes", { params: { status, page, page_size: pageSize } }),
  updateProfile: (nickname: string) => api.put("/auth/profile", { nickname }),
  changePassword: (oldPassword: string, newPassword: string, captcha: string) => api.put("/auth/password", { old_password: oldPassword, new_password: newPassword, captcha }),
  profileCaptchaUrl: (token: string) => `/api/auth/profile/captcha?token=${token}`,
};

// ═══ Admin ═══════════════════
export const adminApi = {
  listUsers: () => api.get("/auth/admin/users"),
  banUser: (userId: number, days: number) => api.put(`/auth/admin/users/${userId}/ban?days=${days}`),
  unbanUser: (userId: number) => api.put(`/auth/admin/users/${userId}/unban`),
  deleteNote: (noteId: number) => api.delete(`/auth/admin/notes/${noteId}`),
  deleteComment: (commentId: number) => api.delete(`/auth/admin/comments/${commentId}`),
  dashboard: () => {
    const token = localStorage.getItem("token") || "";
    return fetch("/api/auth/admin/dashboard", { headers: { Authorization: `Bearer ${token}` } }).then(r => r.json());
  },
};
