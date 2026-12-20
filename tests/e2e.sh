#!/bin/sh
# End to end: generate an application, build it against the public registry, run it, make real HTTP requests.
# Needs Docker, git, python3, network access, and rattle-package on PATH (or RATTLE_PACKAGE).
set -eu
here=$(cd "$(dirname "$0")/.." && pwd)
rp=${RATTLE_PACKAGE:-$(command -v rattle-package || true)}
[ -x "$rp" ] || { echo "rattle-package not found (set RATTLE_PACKAGE)" >&2; exit 2; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
"$here/bin/rattle-boot" new e2e-app --dir "$tmp/e2e-app" >/dev/null
cd "$tmp/e2e-app"
"$rp" build --unproved -o target/app.bin
port=${E2E_PORT:-18452}
APP_SERVER_PORT=$port APP_SERVER_MAX_REQUESTS=3 ./target/app.bin >run.log 2>&1 &
pid=$!
sleep 2
python3 - "$port" <<'PY'
import sys, urllib.request, urllib.error
base = f"http://127.0.0.1:{sys.argv[1]}"
def get(p):
    try:
        r = urllib.request.urlopen(base + p, timeout=5)
        return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
assert get("/health") == (200, "ok\n"), get("/health")
assert get("/hello/Ada") == (200, "Hello, Ada!\n"), get("/hello/Ada")
assert get("/nope")[0] == 404
print("e2e: requests ok")
PY
wait "$pid"
grep -q "msg=listening" run.log && echo "e2e: passed"
