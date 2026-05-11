const processes = [
  Bun.spawn(['bun', 'run', 'dev'], {
    cwd: './frontend',
    stdout: 'inherit',
    stderr: 'inherit',
  }),
  Bun.spawn(['uv', 'run', 'main.py'], {
    cwd: './backend',
    stdout: 'inherit',
    stderr: 'inherit',
  }),
]

function shutdown() {
  for (const process of processes) {
    process.kill()
  }
  process.exit(0)
}

process.on('SIGINT', shutdown)
process.on('SIGTERM', shutdown)

await Promise.race(processes.map((process) => process.exited))
shutdown()
