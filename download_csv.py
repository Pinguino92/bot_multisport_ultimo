import gdown
import os
import shutil

FOLDER_URL = "https://drive.google.com/drive/folders/1DJPbAl43NRbEW7edIBrrRFTToCpK_74F?usp=sharing"

BASE_DIR = "data"
DEST_DIRS = {
    "tennis": os.path.join(BASE_DIR, "tennis"),
    "soccer": os.path.join(BASE_DIR, "soccer"),
    "basket": os.path.join(BASE_DIR, "basketball"),
    "other": os.path.join(BASE_DIR, "others"),
}

for path in DEST_DIRS.values():
    os.makedirs(path, exist_ok=True)

print("⬇️ Download CSV da Google Drive...")
gdown.download_folder(FOLDER_URL, output="downloads", quiet=False, use_cookies=False)

print("📂 Smistamento file CSV...")
for root, _, files in os.walk("downloads"):
    for f in files:
        if not f.lower().endswith(".csv"):
            continue
        src = os.path.join(root, f)
        name = f.lower()
        if "tennis" in name:
            dest = DEST_DIRS["tennis"]
        elif "calcio" in name or "soccer" in name:
            dest = DEST_DIRS["soccer"]
        elif "basket" in name or "nba" in name:
            dest = DEST_DIRS["basket"]
        else:
            dest = DEST_DIRS["other"]
        shutil.move(src, os.path.join(dest, f))
        print(f"✅ {f} → {dest}")

print("🎉 Download e smistamento completati!")
