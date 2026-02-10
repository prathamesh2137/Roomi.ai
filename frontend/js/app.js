/* RoomiAI CHIS - Frontend App */
const API_BASE = window.ROOMIAI_API || 'http://localhost:8000';

function getToken() {
  return localStorage.getItem('roomiai_token');
}

function setToken(token) {
  localStorage.setItem('roomiai_token', token);
}

function clearToken() {
  localStorage.removeItem('roomiai_token');
}

async function api(method, path, body = null, auth = true) {
  const opts = { method, headers: { 'Content-Type': 'application/json' } };
  if (auth && getToken()) opts.headers['Authorization'] = `Bearer ${getToken()}`;
  if (body && (method === 'POST' || method === 'PUT' || method === 'PATCH')) opts.body = JSON.stringify(body);
  const res = await fetch(`${API_BASE}${path}`, opts);
  if (res.status === 401) {
    clearToken();
    if (window.location.pathname !== '/login.html' && !window.location.pathname.endsWith('login.html'))
      window.location.href = 'login.html';
    throw new Error('Unauthorized');
  }
  const text = await res.text();
  let data;
  try { data = text ? JSON.parse(text) : null; } catch (_) { data = null; }
  if (!res.ok) throw new Error(data?.detail || res.statusText);
  return data;
}

function redirectIfNotLoggedIn() {
  if (!getToken()) {
    window.location.href = 'login.html';
    return false;
  }
  return true;
}

function formatPrice(n) {
  return new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n || 0);
}
