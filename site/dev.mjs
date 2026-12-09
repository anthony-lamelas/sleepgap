// Runs the Python chat API and the Vite dev server together. Ctrl-C stops both.
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';

const venv = new URL('../.venv/bin/python', import.meta.url).pathname;
const python = existsSync(venv) ? venv : 'python3';
const API_PORT = process.env.API_PORT || '8000';

const procs = [
  spawn(python, ['dev_server.py'], { stdio: 'inherit', env: { ...process.env, PORT: API_PORT } }),
  spawn('npx', ['vite'], { stdio: 'inherit', env: { ...process.env, API_PORT } }),
];
const stop = () => { procs.forEach(p => p.kill('SIGTERM')); process.exit(); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
procs.forEach(p => p.on('exit', code => { if (code) stop(); }));
