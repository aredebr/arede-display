#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 build_m.py
python3 space.py build/AredeDisplay-SemiBold.ufo
python3 kern2.py build/AredeDisplay-SemiBold.ufo
python3 build_lb.py
python3 extrap.py
python3 kern2.py build/AredeDisplay-Light.ufo
python3 kern2.py build/AredeDisplay-Bold.ufo
