"""One-file launcher for ShadowcraftAI Discord bot (Pydroid 3 / desktop)."""
import importlib.util
import os
import runpy
import subprocess
import sys

PACKAGES = {
    "discord": "discord.py",
    "httpx": "httpx",
}

missing = [
    package for module, package in PACKAGES.items()
    if importlib.util.find_spec(module) is None
]

if missing:
    print("Instaluje potrzebne biblioteki...")
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", *missing]
    )

print("\n=== SHADOWCRAFTAI DISCORD STARTER ===")
print("Wklej dane. Nie zapisujemy ich w pliku.\n")

token = input("Nowy token Discord bota: ").strip()
api_key = input("Klucz ShadowcraftAI API: ").strip()

if not token or not api_key:
    raise SystemExit("Brakuje tokenu Discord lub klucza API.")

os.environ["DISCORD_TOKEN"] = token
os.environ["SHADOWCRAFTAI_API_KEY"] = api_key
os.environ["SHADOWCRAFTAI_URL"] = "https://shadowcraftai-api.onrender.com"

print("\nUruchamiam ShadowcraftAI...\n")
runpy.run_path("integrations/discord_bot.py", run_name="__main__")
