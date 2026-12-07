import http from 'k6/http';
import { check, sleep } from 'k6';

const settings = {
  ci: { vus: 5, duration: '20s' },
  baseline: { vus: 8, duration: '30s' },
  stress: { stages: [
    { duration: '20s', target: 8 }, { duration: '25s', target: 20 },
    { duration: '25s', target: 40 }, { duration: '25s', target: 80 },
    { duration: '25s', target: 120 }, { duration: '10s', target: 0 },
  ] },
  spike: { stages: [
    { duration: '10s', target: 8 }, { duration: '1s', target: 80 },
    { duration: '20s', target: 80 }, { duration: '1s', target: 8 },
    { duration: '10s', target: 0 },
  ] },
  soak: { vus: 12, duration: '3m' },
};

const mode = __ENV.MODE || 'baseline';
const fixedUsers = Number(__ENV.FIXED_USERS || 0);
if (!(mode in settings) || ![0, 8, 20, 40, 80, 120].includes(fixedUsers)) throw new Error('Unknown load test profile');

export const options = {
  ...(fixedUsers ? { vus: fixedUsers, duration: '15s' } : settings[mode]),
  thresholds: { http_req_duration: ['p(95)<500'], http_req_failed: ['rate<0.01'], checks: ['rate>0.99'] },
};

export default function () {
  const base = 'http://127.0.0.1:8080';
  const health = http.get(`${base}/health`);
  const arithmetic = http.get(`${base}/multiply?a=6&b=7`);
  check(health, { 'health is 200': r => r.status === 200 });
  check(arithmetic, { 'result is 42': r => r.status === 200 && r.json('result') === 42 });
  sleep(0.05);
}
