import { afterEach, vi } from 'vitest';
import { cleanup } from '@testing-library/react';

// jsdom has no <dialog> modal API and no speech synthesis
if (!HTMLDialogElement.prototype.showModal) {
  HTMLDialogElement.prototype.showModal = function showModal() { this.setAttribute('open', ''); };
  HTMLDialogElement.prototype.close = function close() { this.removeAttribute('open'); };
}
window.scrollTo = () => {};

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

// Route-based fetch mock: mockApi({ 'GET /api/exams': [...], 'POST /api/exams/submit': (body) => ({...}) })
export function mockApi(routes) {
  const calls = [];
  const fetchMock = vi.fn(async (url, options = {}) => {
    const method = (options.method || 'GET').toUpperCase();
    const path = String(url);
    const body = options.body ? JSON.parse(options.body) : undefined;
    calls.push({ method, path, body, headers: options.headers || {} });
    const key = Object.keys(routes).find((k) => k === `${method} ${path}` || k === `${method} ${path.split('?')[0]}`);
    if (!key) return new Response(JSON.stringify({ detail: 'not mocked' }), { status: 404 });
    const value = typeof routes[key] === 'function' ? routes[key](body, path) : routes[key];
    return new Response(JSON.stringify(value), { status: 200, headers: { 'Content-Type': 'application/json' } });
  });
  vi.stubGlobal('fetch', fetchMock);
  return calls;
}
