"""Start private inference before the API and its existing demo worker."""
import json
import os
import signal
import subprocess
import sys
import time
from urllib.request import urlopen

children = []
def stop(*_):
    raise SystemExit(0)

signal.signal(signal.SIGTERM, stop)
signal.signal(signal.SIGINT, stop)
try:
    env = {k: os.environ[k] for k in ("PATH", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
           "MKL_NUM_THREADS", "PYTHONDONTWRITEBYTECODE") if k in os.environ}
    ml = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host",
                           "127.0.0.1", "--port", "8000", "--no-access-log"], cwd="ml", env=env)
    children.append(ml)
    for _ in range(120):
        if ml.poll() is not None:
            raise RuntimeError("Inference process exited")
        try:
            with urlopen("http://127.0.0.1:8000/health", timeout=1) as response:
                if json.load(response).get("modelLoaded"):
                    break
        except OSError:
            pass
        time.sleep(0.5)
    else:
        raise RuntimeError("Model startup timed out")
    children.append(subprocess.Popen(["java", "-Xmx384m", "-jar", "api.jar"]))
    while all(p.poll() is None for p in children):
        time.sleep(1)
    raise SystemExit(1)
finally:
    for p in reversed(children):
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=4)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
