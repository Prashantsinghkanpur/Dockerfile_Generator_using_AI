const { spawn } = require('child_process');
const path = require('path');

const pythonCommand = process.platform === 'win32' ? 'python' : 'python3';
const backendDir = __dirname;

console.log('Starting DockerForge backend...');

const child = spawn(pythonCommand, ['app.py'], {
  cwd: backendDir,
  stdio: 'inherit',
  shell: true,
  env: { ...process.env }
});

child.on('error', (err) => {
  console.error('Failed to start backend:', err.message);
  process.exit(1);
});

child.on('exit', (code, signal) => {
  if (signal) {
    console.error(`Backend stopped with signal ${signal}`);
    process.exit(1);
  }
  process.exit(code ?? 1);
});
