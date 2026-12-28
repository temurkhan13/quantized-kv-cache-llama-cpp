"""Runs the two tests of the repaired marking at Modal without a graphics card. modal run testapp.py. Ends by itself after 10 minutes at the latest, nothing kept warm, no web address."""
import os, subprocess, sys, modal
HERE = os.path.dirname(os.path.abspath(__file__))
image = modal.Image.debian_slim(python_version="3.12").add_local_dir(HERE, "/root/kv", ignore=["sources/**", "out/**", "**/__pycache__/**", "__pycache__/**"]); app = modal.App("kv-cache-tests")
@app.function(image=image, cpu=(1, 1), memory=(1024, 2048), timeout=600, startup_timeout=300, min_containers=0, buffer_containers=0, max_containers=1, scaledown_window=2, retries=0, single_use_containers=True)
def test():
    out = []
    for f in ("test_mark2.py", "test_repaired.py"): r = subprocess.run([sys.executable, "-X", "utf8", f], cwd="/root/kv", capture_output=True, text=True, timeout=280); out.append((f, r.returncode, (r.stdout + r.stderr)[-8000:]))
    return out
@app.local_entrypoint()
def main():
    R = test.remote()
    for f, code, out in R: print(f"\n##### {f}, exit code {code}\n{out}")
    print("ALL PASSED" if not any(r[1] for r in R) and "marked wrong in all" in R[0][2] and "test_repaired:" in R[1][2] else "NOT PASSED")          # each test has to reach its last line
