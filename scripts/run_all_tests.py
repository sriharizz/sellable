import os
import sys
import subprocess


def run_all_tests():
    print("[*] Executing full SELLABLE automated test suite...")
    backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend"))
    cmd = [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"]
    result = subprocess.run(cmd, cwd=backend_dir)
    sys.exit(result.returncode)


if __name__ == "__main__":
    run_all_tests()
