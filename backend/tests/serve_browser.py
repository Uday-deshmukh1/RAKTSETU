"""Launch a disposable API database for Playwright, never the developer database."""
from pathlib import Path
import os, subprocess, sys, tempfile
backend = Path(__file__).resolve().parents[1]
local_python = backend / '.venv' / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
with tempfile.TemporaryDirectory(prefix='raktsetu-browser-') as temporary:
    env = dict(os.environ, DATABASE_URL='sqlite:///' + str(Path(temporary)/'test.db'), SECRET_KEY='browser-test-only-secret-at-least-32-characters')
    subprocess.run([str(local_python) if local_python.exists() else sys.executable, '-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000'], cwd=backend, env=env, check=True)
