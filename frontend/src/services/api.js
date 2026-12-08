const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");
const TOKEN_KEY = "kisanleaf_token";

export function getStoredToken() {
  return sessionStorage.getItem(TOKEN_KEY) || localStorage.getItem(TOKEN_KEY) || "";
}

export function saveStoredToken(token, rememberMe = false) {
  sessionStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(TOKEN_KEY);
  if (!token) return;
  if (rememberMe) {
    localStorage.setItem(TOKEN_KEY, token);
  } else {
    sessionStorage.setItem(TOKEN_KEY, token);
  }
}

export function clearStoredToken() {
  sessionStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(TOKEN_KEY);
}

export function buildApiUrl(path) {
  return `${API_BASE_URL}${path}`;
}

export function buildUploadUrl(filename) {
  if (!filename) return "";
  return `${API_BASE_URL}/uploads/${encodeURIComponent(filename)}`;
}

export function buildProductImageUrl(imageUrl) {
  if (!imageUrl) return "";
  if (
    imageUrl.startsWith("http://") ||
    imageUrl.startsWith("https://") ||
    imageUrl.startsWith("/images/")
  ) {
    return imageUrl;
  }
  return `${API_BASE_URL}${imageUrl}`;
}

function authHeaders(extra = {}) {
  const token = getStoredToken();
  return token ? { ...extra, Authorization: `Bearer ${token}` } : extra;
}

async function safeFetch(url, options) {
  try {
    return await fetch(url, options);
  } catch (networkErr) {
    const err = new Error(
      "Cannot connect to the KisanLeaf AI backend server (port 8000). Please start or restart it using run_app.bat."
    );
    err.code = "BACKEND_UNREACHABLE";
    throw err;
  }
}

async function parseJsonResponse(response) {
  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    const detail = data?.detail;
    const err = new Error(
      (typeof detail === "object" && detail?.message) ||
        (typeof detail === "string" && detail) ||
        `Request failed with status ${response.status}`
    );
    err.status = response.status;
    err.code = (typeof detail === "object" && detail?.code) || "API_ERROR";
    err.messageTe = (typeof detail === "object" && detail?.message_te) || "";
    if (response.status === 401 && err.code === "SESSION_EXPIRED") {
      clearStoredToken();
    }
    throw err;
  }
  return data;
}

// --- Authentication APIs ---

export async function registerAccount(payload) {
  const res = await fetch(buildApiUrl("/api/auth/register"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function loginEmail(payload) {
  const res = await fetch(buildApiUrl("/api/auth/login/email"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function loginMobileStart(payload) {
  const res = await fetch(buildApiUrl("/api/auth/login/mobile"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function requestMobileOtp(payload) {
  const res = await fetch(buildApiUrl("/api/auth/otp/request"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function verifyMobileOtp(payload) {
  const res = await fetch(buildApiUrl("/api/auth/otp/verify"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function forgotPassword(payload) {
  const res = await fetch(buildApiUrl("/api/auth/forgot-password"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function resetPassword(payload) {
  const res = await fetch(buildApiUrl("/api/auth/reset-password"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function getCurrentUser() {
  const res = await fetch(buildApiUrl("/api/auth/me"), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function logoutUser() {
  try {
    await fetch(buildApiUrl("/api/auth/logout"), {
      method: "POST",
      headers: authHeaders(),
    });
  } finally {
    clearStoredToken();
  }
}

// --- Crop Disease & Advisory APIs ---

export async function getHealth() {
  const res = await fetch(buildApiUrl("/api/health"));
  return parseJsonResponse(res);
}

export async function predictDisease(imageFile) {
  const formData = new FormData();
  formData.append("file", imageFile);

  const res = await fetch(buildApiUrl("/api/predict"), {
    method: "POST",
    headers: authHeaders(),
    body: formData,
  });
  return parseJsonResponse(res);
}

export async function getGeneralAdvisory() {
  const res = await fetch(buildApiUrl("/api/advisory"), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function getDiseaseAdvisory(diseaseName) {
  const res = await fetch(
    buildApiUrl(`/api/advisory/${encodeURIComponent(diseaseName)}`),
    { headers: authHeaders() }
  );
  return parseJsonResponse(res);
}

export async function getHistory({ limit = 50, offset = 0, search = "", disease = "", status = "" } = {}) {
  const params = new URLSearchParams();
  params.set("limit", String(limit));
  params.set("offset", String(offset));
  if (search) params.set("search", search);
  if (disease && disease !== "all") params.set("disease", disease);
  if (status && status !== "all") params.set("status", status);

  const res = await fetch(buildApiUrl(`/api/history?${params.toString()}`), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function getHistoryDetail(detectionId) {
  const res = await fetch(buildApiUrl(`/api/history/${detectionId}`), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function deleteHistoryRecord(detectionId) {
  const res = await fetch(buildApiUrl(`/api/history/${detectionId}`), {
    method: "DELETE",
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function clearAllHistory() {
  const res = await fetch(buildApiUrl("/api/history"), {
    method: "DELETE",
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function getDashboardStats() {
  const res = await fetch(buildApiUrl("/api/stats"), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

// --- Products & Recommendations APIs ---

export async function getProducts({
  category = "",
  crop = "",
  disease = "",
  search = "",
  sort = "",
  section = "",
} = {}) {
  const params = new URLSearchParams();
  if (category && category !== "all") params.set("category", category);
  if (crop && crop !== "all") params.set("crop", crop);
  if (disease && disease !== "all") params.set("disease", disease);
  if (search) params.set("search", search);
  if (sort) params.set("sort", sort);
  if (section && section !== "all") params.set("section", section);

  const res = await safeFetch(buildApiUrl(`/api/products?${params.toString()}`), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function searchProducts({
  q = "",
  category = "",
  crop = "",
  disease = "",
  sort = "",
} = {}) {
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  if (category && category !== "all") params.set("category", category);
  if (crop && crop !== "all") params.set("crop", crop);
  if (disease && disease !== "all") params.set("disease", disease);
  if (sort) params.set("sort", sort);

  const res = await safeFetch(buildApiUrl(`/api/products/search?${params.toString()}`), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function getProductById(productId) {
  const res = await fetch(buildApiUrl(`/api/products/${productId}`), {
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function createProduct(payload) {
  const res = await fetch(buildApiUrl("/api/products"), {
    method: "POST",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function updateProduct(productId, payload) {
  const res = await fetch(buildApiUrl(`/api/products/${productId}`), {
    method: "PUT",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}

export async function uploadProductPhoto(productId, imageFile) {
  const formData = new FormData();
  formData.append("file", imageFile);
  const res = await fetch(buildApiUrl(`/api/products/${productId}/image`), {
    method: "POST",
    headers: authHeaders(),
    body: formData,
  });
  return parseJsonResponse(res);
}

export async function deleteProduct(productId) {
  const res = await fetch(buildApiUrl(`/api/products/${productId}`), {
    method: "DELETE",
    headers: authHeaders(),
  });
  return parseJsonResponse(res);
}

export async function postRecommendations(payload) {
  const res = await fetch(buildApiUrl("/api/recommendations"), {
    method: "POST",
    headers: authHeaders({ "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
  return parseJsonResponse(res);
}
