#!/usr/bin/env python3
"""Blog Planner Server — static files + API to run scripts."""

import http.server
import json
import os
import signal
import subprocess
import threading
import time
import urllib.parse

PORT = 3000
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(PROJECT_DIR, "scripts")

# Track running jobs
jobs = {}
job_counter = 0
jobs_lock = threading.Lock()


def run_script(job_id, cmd, cwd):
    """Run a script in background, streaming output line by line."""
    try:
        proc = subprocess.Popen(
            cmd, cwd=cwd,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
            preexec_fn=os.setsid  # Create process group so we can kill all children
        )

        with jobs_lock:
            jobs[job_id]["pid"] = proc.pid

        def read_stream(stream, key):
            for line in iter(stream.readline, ''):
                with jobs_lock:
                    if jobs[job_id]["status"] == "stopped":
                        break
                    jobs[job_id][key] += line
            stream.close()

        t_out = threading.Thread(target=read_stream, args=(proc.stdout, "stdout"))
        t_err = threading.Thread(target=read_stream, args=(proc.stderr, "stderr"))
        t_out.daemon = True
        t_err.daemon = True
        t_out.start()
        t_err.start()

        proc.wait(timeout=1800)
        t_out.join(timeout=5)
        t_err.join(timeout=5)

        with jobs_lock:
            # Don't overwrite "stopped" status
            if jobs[job_id]["status"] == "running":
                jobs[job_id]["status"] = "completed" if proc.returncode == 0 else "failed"
            jobs[job_id]["returncode"] = proc.returncode
            jobs[job_id]["endedAt"] = time.time()
    except subprocess.TimeoutExpired:
        os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        with jobs_lock:
            jobs[job_id]["status"] = "timeout"
            jobs[job_id]["stderr"] += "\nScript timed out after 1800 seconds"
            jobs[job_id]["endedAt"] = time.time()
    except Exception as e:
        with jobs_lock:
            if jobs[job_id]["status"] == "running":
                jobs[job_id]["status"] = "error"
                jobs[job_id]["stderr"] += f"\n{str(e)}"
            jobs[job_id]["endedAt"] = time.time()


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PROJECT_DIR, **kwargs)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # Read body
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length)) if length > 0 else {}

        if path == "/api/plan":
            self._run_job("plan", body)
        elif path == "/api/generate":
            self._run_job("generate", body)
        elif path == "/api/batch":
            self._run_job("batch", body)
        elif path == "/api/publish":
            self._run_job("publish", body)
        elif path == "/api/stop":
            self._stop_job(body)
        else:
            self._json_response(404, {"error": "Not found"})

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/jobs":
            qs = urllib.parse.parse_qs(parsed.query)
            job_id = qs.get("id", [None])[0]
            if job_id and job_id in jobs:
                with jobs_lock:
                    self._json_response(200, jobs[job_id])
            else:
                self._json_response(404, {"error": "Job not found"})
        else:
            super().do_GET()

    def _run_job(self, action, body):
        global job_counter
        client = body.get("client", "")
        if not client:
            self._json_response(400, {"error": "client is required"})
            return

        # Validate client exists
        client_dir = os.path.join(PROJECT_DIR, "clients", client)
        if not os.path.isdir(client_dir):
            self._json_response(400, {"error": f"Client '{client}' not found"})
            return

        if action == "plan":
            posts_per_day = str(body.get("postsPerDay", 3))
            cmd = ["bash", os.path.join(SCRIPTS_DIR, "plan.sh"), client, posts_per_day]
        elif action == "generate":
            slug = body.get("slug", "")
            if not slug:
                self._json_response(400, {"error": "slug is required"})
                return
            cmd = ["bash", os.path.join(SCRIPTS_DIR, "generate.sh"), client, slug]
        elif action == "batch":
            cmd = ["bash", os.path.join(SCRIPTS_DIR, "batch.sh"), client]
        elif action == "publish":
            slug = body.get("slug", "")
            if slug:
                cmd = ["bash", os.path.join(SCRIPTS_DIR, "publish.sh"), client, slug]
            else:
                cmd = ["bash", os.path.join(SCRIPTS_DIR, "publish.sh"), client]
        else:
            self._json_response(400, {"error": "Unknown action"})
            return

        with jobs_lock:
            job_counter += 1
            job_id = f"job-{job_counter}"
            jobs[job_id] = {
                "id": job_id,
                "action": action,
                "client": client,
                "status": "running",
                "cmd": " ".join(cmd),
                "pid": None,
                "startedAt": time.time(),
                "endedAt": None,
                "stdout": "",
                "stderr": "",
            }

        thread = threading.Thread(target=run_script, args=(job_id, cmd, PROJECT_DIR))
        thread.daemon = True
        thread.start()

        self._json_response(200, {"id": job_id, "status": "running"})

    def _stop_job(self, body):
        job_id = body.get("id", "")
        if not job_id or job_id not in jobs:
            self._json_response(404, {"error": "Job not found"})
            return

        with jobs_lock:
            job = jobs[job_id]
            if job["status"] != "running":
                self._json_response(400, {"error": f"Job is not running (status: {job['status']})"})
                return

            pid = job.get("pid")
            if pid:
                try:
                    # Kill entire process group (bash + claude + children)
                    os.killpg(os.getpgid(pid), signal.SIGTERM)
                except ProcessLookupError:
                    pass

            job["status"] = "stopped"
            job["endedAt"] = time.time()
            job["stderr"] += "\n[Stopped by user]"

        self._json_response(200, {"id": job_id, "status": "stopped"})

    def _json_response(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def log_message(self, fmt, *args):
        try:
            msg = fmt % args
        except Exception:
            msg = str(args)
        if "/api/" in msg or "favicon" not in msg:
            print(f"{self.client_address[0]} - {msg}")


if __name__ == "__main__":
    print(f"Blog Planner Server running at http://localhost:{PORT}")
    print(f"Viewer: http://localhost:{PORT}/templates/planner-viewer.html")
    print(f"Project: {PROJECT_DIR}")
    server = http.server.HTTPServer(("", PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.")
        server.shutdown()
