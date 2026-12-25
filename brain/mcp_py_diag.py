import os, sys, json, time, subprocess, threading, queue

mode = sys.argv[1] if len(sys.argv) > 1 else 'noproxy'
env = dict(os.environ)
if mode == 'noproxy':
    for k in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'all_proxy'):
        env.pop(k, None)
    env['NO_PROXY'] = '*'
    env['no_proxy'] = '*'
elif mode == 'emptydirect':
    for k in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'all_proxy'):
        env[k] = ''
    env['NO_PROXY'] = '*'
    env['no_proxy'] = '*'
print('MODE', mode, 'proxyenv', {k: env.get(k) for k in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'NO_PROXY')}, flush=True)
t0 = time.time()
p = subprocess.Popen(['uvx', 'mcp-run-python', 'stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, encoding='utf-8', errors='replace', bufsize=1, env=env)
q = queue.Queue()

def read_stream(stream, tag):
    try:
        for line in stream:
            q.put((tag, time.time() - t0, line.rstrip()[:300]))
    except Exception as e:
        q.put((tag, time.time() - t0, 'ERR ' + repr(e)))

threading.Thread(target=read_stream, args=(p.stdout, 'OUT'), daemon=True).start()
threading.Thread(target=read_stream, args=(p.stderr, 'ERR'), daemon=True).start()
for r in [
    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}},
    {"jsonrpc": "2.0", "method": "notifications/initialized"},
    {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
]:
    p.stdin.write(json.dumps(r) + '\n')
    p.stdin.flush()
deadline = time.time() + 40
seen = 0
while time.time() < deadline:
    try:
        tag, dt, line = q.get(timeout=0.5)
        print(f'{tag} {dt:5.2f}s {line}', flush=True)
        seen += 1
        if tag == 'OUT' and 'tools/list' not in line and seen > 5:
            pass
    except queue.Empty:
        if p.poll() is not None:
            break
print('END elapsed', round(time.time() - t0, 2), 'poll', p.poll(), flush=True)
if p.poll() is None:
    subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)
