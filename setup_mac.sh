#!/usr/bin/env bash
# AI-BEGIN A-013
# One-time setup on a MacBook (Apple Silicon). Run from the project folder:  ./setup_mac.sh
set -euo pipefail
cd "$(dirname "$0")"

[[ "$(uname -s)" == "Darwin" ]] || { echo "This script is for macOS."; exit 1; }
[[ "$(uname -m)" == "arm64" ]] || echo "Warning: this terminal is not native arm64 (Rosetta?)."
xcode-select -p >/dev/null 2>&1 || { echo "Run 'xcode-select --install', wait for it to finish, then rerun."; exit 1; }
command -v brew >/dev/null || { echo "Install Homebrew from https://brew.sh, run the PATH commands it prints, then rerun."; exit 1; }

echo "== Homebrew packages (cmake, openssl@3, python@3.12)"
brew install cmake openssl@3 python@3.12

PY="$(brew --prefix python@3.12)/bin/python3.12"
echo "== Python virtual environment"
"$PY" -m venv .venv
source .venv/bin/activate
python -c 'import platform, sys; m = platform.machine(); print("Python", sys.version.split()[0], m); sys.exit(0 if m == "arm64" else 1)' \
  || { echo "Python is not running as arm64; timings would not be native."; exit 1; }
pip install --upgrade pip
pip install -r requirements.txt

echo "== Building liboqs (first import, 2-5 minutes)"
export OPENSSL_ROOT_DIR="$(brew --prefix openssl@3)"
python -c "import oqs; print('liboqs', oqs.oqs_version(), '| ML-KEM-768 enabled:', 'ML-KEM-768' in oqs.get_enabled_kem_mechanisms())"

echo
echo "Setup done. Next: ./run_all.sh"
echo "Optional, for the Tamarin model: brew install tamarin-prover/tap/tamarin-prover"
# AI-END A-013
