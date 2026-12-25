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
    "production applicationId remains stable": re.search(r'applicationId\s*=\s*"com\.trotabares\.argentascomandas"', gradle) is not None,
    "local database key remains stable": re.search(r"(?:const|var)\\s+KEY\\s*=\\s*[\'\\\"]argentas_comandas_v2[\'\\\"]", html) is not None,
    "app does not clear all local storage": "localStorage.clear(" not in html,
    "app does not remove its operational database key": not re.search(r'localStorage\.removeItem\(\s*KEY', html),
    "Android backup remains enabled": 'android:allowBackup="true"' in manifest,
    "malformed local data is not silently overwritten during startup": all(x in html for x in ("Base local ilegible: se bloqueó el inicio para evitar sobrescribir datos", "Esquema local inesperado: inicio bloqueado")) and "if(raw===null)return{products:defaults" in html and "catch(e){}return{products:defaults" not in html,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + " " + name)
if failed:
    print("\nUpdate-safety guard failed. Do not publish an update APK.", file=sys.stderr)
    sys.exit(1)
