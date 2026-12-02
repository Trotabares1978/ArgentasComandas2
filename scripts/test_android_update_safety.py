#!/usr/bin/env python3
"""Guardrails against accidentally shipping an Argentas APK that wipes local data."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
gradle = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
html = (root / "app/src/main/assets/index.html").read_text(encoding="utf-8")
manifest = (root / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")

checks = {
    "production applicationId remains stable": re.search(r'applicationId\s*=\s*"com\\.trotabares\\.argentascomandas"', gradle) is not None,
    "local database key remains stable": "const KEY='argentas_comandas_v2';" in html,
    "app does not clear all local storage": "localStorage.clear(" not in html,
    "app does not remove its operational database key": not re.search(r'localStorage\\.removeItem\\(\\s*KEY', html),
    "Android backup remains enabled": 'android:allowBackup="true"' in manifest,
    "malformed local data is not silently overwritten during startup": "Base local ilegible: se bloqueó el inicio para evitar sobrescribir datos" in html and "Esquema local inesperado: inicio bloqueado" in html,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " " + name)
if failed:
    print("\nUpdate-safety guard failed. Do not publish an update APK.", file=sys.stderr)
    sys.exit(1)
