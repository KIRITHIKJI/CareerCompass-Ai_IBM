"""
setup.py – CareerCompass AI
Installs all dependencies required to run the application.
Run: python setup.py
"""

import subprocess
import sys
import os

BANNER = """
  +=======================================================+
  |       CareerCompass AI -- Setup & Installer           |
  |  Powered by IBM Watsonx.ai + meta-llama-3-3-70b       |
  +=======================================================+
"""

def run_install():
    print(BANNER)
    print("[1/3] Upgrading pip ...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])

    print("\n[2/3] Installing dependencies from requirements.txt ...")
    subprocess.check_call([
        sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
    ])

    print("\n[3/3] Verifying .env file ...")
    if os.path.exists(".env"):
        print("  [OK]  .env found - credentials loaded.")
    else:
        print("  [!!]  .env not found! Create it with your IBM Cloud credentials.")

    print("\n" + "-" * 56)
    print("  [DONE]  Setup complete!")
    print("  >>  Start the app:  python app.py")
    print("  >>  Open browser:   http://localhost:5000")
    print("-" * 56 + "\n")

if __name__ == "__main__":
    run_install()
