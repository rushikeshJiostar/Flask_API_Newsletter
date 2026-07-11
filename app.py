from flask import Flask, jsonify
import subprocess
import threading
import os
import sys
from datetime import datetime

app = Flask(__name__)

BASE_DIR = os.path.dirname(__file__)
SCRIPT1 = os.path.join(BASE_DIR, "script.py")
SCRIPT2 = os.path.join(BASE_DIR, "rss_fetch.py")

process_info = {
    "status": "idle",
    "running": False,
    "current_script": None,
    "pid": None,
    "start_time": None,
    "end_time": None,
    "return_code": None,
    "stdout": "",
    "stderr": "",
}


def _run_subprocess(script_path, script_name, env):
    proc = subprocess.Popen(
        [sys.executable, script_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )

    process_info["pid"] = proc.pid
    process_info["current_script"] = script_name

    stdout_lines = []
    stderr_lines = []

    while True:
        out_line = proc.stdout.readline()
        err_line = proc.stderr.readline()

        if out_line:
            stdout_lines.append(out_line)
            process_info["stdout"] = "".join(stdout_lines)

        if err_line:
            stderr_lines.append(err_line)
            process_info["stderr"] = "".join(stderr_lines)

        if out_line == "" and err_line == "" and proc.poll() is not None:
            break

    return proc.returncode


def execute_scripts():
    process_info.update({
        "status": "running",
        "running": True,
        "current_script": None,
        "pid": None,
        "start_time": datetime.utcnow().isoformat() + "Z",
        "end_time": None,
        "return_code": None,
        "stdout": "",
        "stderr": "",
    })

    env = os.environ.copy()
    env["DISABLE_SSL_VERIFY"] = "1"

    return_code = _run_subprocess(SCRIPT1, "script.py", env)
    if return_code != 0:
        process_info.update({
            "status": "failed",
            "running": False,
            "return_code": return_code,
            "end_time": datetime.utcnow().isoformat() + "Z",
        })
        return

    return_code = _run_subprocess(SCRIPT2, "rss_test.py", env)
    process_info.update({
        "running": False,
        "return_code": return_code,
        "end_time": datetime.utcnow().isoformat() + "Z",
    })

    process_info["status"] = "success" if return_code == 0 else "failed"


@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "message": "API is running.",
        "script_running": process_info["running"],
    })


@app.route("/run", methods=["POST", "GET"])
def run_scripts_endpoint():
    if process_info["running"]:
        return jsonify({
            "status": "running",
            "message": "A script run is already in progress.",
            "current_script": process_info["current_script"],
            "pid": process_info["pid"],
        }), 409

    thread = threading.Thread(target=execute_scripts, daemon=True)
    thread.start()

    return jsonify({
        "status": "started",
        "message": "Scripts have started in the background.",
        "current_script": process_info["current_script"],
        "pid": process_info["pid"],
    })


@app.route("/status", methods=["GET"])
def status():
    return jsonify(process_info)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)