"""
Cortex launcher.
Kills any stale processes on port 8000, then starts backend + frontend.
"""

import subprocess
import sys
import os
import time
import signal

BASE         = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR  = os.path.join(BASE, "backend")
FRONTEND_DIR = os.path.join(BASE, "frontend")


def kill_port(port: int):
    """Kill whatever is listening on the given port (Windows)."""
    try:
        result = subprocess.run(
            f'for /f "tokens=5" %a in (\'netstat -aon ^| findstr :{port}\') do taskkill /F /PID %a',
            shell=True, capture_output=True
        )
    except Exception:
        pass


def kill_stale_app():
    """Kill any leftover app.py (frontend) processes."""
    try:
        subprocess.run(
            'wmic process where "CommandLine like \'%app.py%\'" call terminate',
            shell=True, capture_output=True
        )
    except Exception:
        pass


def main():
    print("Cleaning up old instances…")
    kill_port(8000)
    kill_stale_app()
    time.sleep(1)

    print("Starting Cortex backend…")
    backend = subprocess.Popen(
        [sys.executable, "agent_server.py"],
        cwd=BACKEND_DIR,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
    )

    # Wait until backend is actually ready
    import urllib.request
    for _ in range(15):
        time.sleep(1)
        try:
            urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=1)
            print("Backend ready.")
            break
        except Exception:
            pass
    else:
        print("Warning: backend may not be ready yet.")

    print("Starting Cortex frontend…")
    frontend = subprocess.Popen(
        [sys.executable, "app.py"],
        cwd=FRONTEND_DIR,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
    )

    print("Cortex is running. Close the window or press Ctrl+C to quit.\n")
    try:
        frontend.wait()
    except KeyboardInterrupt:
        print("\nShutting down…")
    finally:
        backend.terminate()
        frontend.terminate()
        print("Shut down.")


if __name__ == "__main__":
    main()
