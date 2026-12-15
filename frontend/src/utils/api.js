// Fetch wrapper that scopes every API call to this browser's student profile (X-Student-Id).
const STUDENT_KEY = 'hh_student_id';
let createdThisSession = false;

// True when this browser got its student id just now (first visit or upgrade from the single-profile version).
export const isNewStudent = () => createdThisSession;

export function getStudentId() {
  let id = localStorage.getItem(STUDENT_KEY);
  if (!id || !/^[A-Za-z0-9_-]{1,64}$/.test(id)) {
    id = (crypto.randomUUID?.() || `${Date.now()}-${Math.random().toString(36).slice(2)}`).replace(/[^A-Za-z0-9_-]/g, '');
    localStorage.setItem(STUDENT_KEY, id);
    createdThisSession = true;
  }
  return id;
}

export function apiFetch(url, options = {}) {
  const headers = { ...(options.headers || {}), 'X-Student-Id': getStudentId() };
  if (options.body && !headers['Content-Type']) headers['Content-Type'] = 'application/json';
  return fetch(url, { ...options, headers });
}

export async function apiJson(url, options) {
  const res = await apiFetch(url, options);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
