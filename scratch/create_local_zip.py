import os
import sys
import time
import zipfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

PROJECT_DIR = Path(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system").resolve()
OUTPUT_ZIP = Path(r"c:\Users\dell\Downloads\Bone_Cancer_Explainable_AI_OsteoXAI_Final\osteo_xai_system.zip").resolve()
DOWNLOADS_ZIP = Path(r"c:\Users\dell\Downloads\osteo_xai_system.zip").resolve()

print("=" * 80)
print(f"PACKAGING OSTEOXAI PROJECT TO LOCAL ZIP ARCHIVE")
print(f"Source: {PROJECT_DIR}")
print(f"Target: {OUTPUT_ZIP}")
print("=" * 80)

exclude_dirs = {
    "venv", ".venv", "__pycache__", ".git", ".pytest_cache", 
    ".idea", ".vscode", "node_modules", "raw_btxrd"
}
exclude_exts = {".pyc", ".pyo", ".pyd", ".log", ".tmp"}
exclude_root_files = {
    "BTXRD.zip", "osteo_xai_system.zip", "osteo_xai_system_lightweight.zip"
}

# Already compressed extensions to store without re-compression for speed
STORED_EXTS = {".png", ".jpg", ".jpeg", ".glb", ".npz", ".pth", ".wasm", ".zip"}

t0 = time.time()
file_count = 0
total_uncompressed_bytes = 0

with zipfile.ZipFile(OUTPUT_ZIP, 'w', allowZip64=True) as zipf:
    for root, dirs, files in os.walk(PROJECT_DIR):
        # Prune excluded directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
        
        for file in files:
            file_lower = file.lower()
            if file in exclude_root_files or file_lower.endswith('.zip'):
                continue
            
            file_path = Path(root) / file
            if file_path.suffix.lower() in exclude_exts:
                continue
            
            try:
                rel_path = file_path.relative_to(PROJECT_DIR)
                arcname = str(Path("osteo_xai_system") / rel_path)
                
                # Use STORED for already-compressed assets, DEFLATED for code/text/json/css/js
                cmpr = zipfile.ZIP_STORED if file_path.suffix.lower() in STORED_EXTS else zipfile.ZIP_DEFLATED
                
                zipf.write(file_path, arcname=arcname, compress_type=cmpr)
                file_count += 1
                total_uncompressed_bytes += file_path.stat().st_size
                
                if file_count % 500 == 0:
                    print(f"  Processed {file_count:5d} files ({total_uncompressed_bytes / (1024*1024):.1f} MB)...", flush=True)
            except Exception as e:
                print(f"  Warning: Skipping {file}: {e}")

elapsed = time.time() - t0
zip_size_mb = OUTPUT_ZIP.stat().st_size / (1024 * 1024)
uncompressed_mb = total_uncompressed_bytes / (1024 * 1024)

print("\n" + "=" * 80)
print("ZIP CREATION SUCCESSFUL!")
print(f"Total Files Archived: {file_count:,}")
print(f"Uncompressed Size:    {uncompressed_mb:.2f} MB ({uncompressed_mb/1024:.2f} GB)")
print(f"Final Archive Size:   {zip_size_mb:.2f} MB ({zip_size_mb/1024:.2f} GB)")
print(f"Elapsed Time:         {elapsed:.1f} seconds")
print(f"Saved locally to:")
print(f"  1. {OUTPUT_ZIP}")

# Also copy to Downloads root
try:
    import shutil
    shutil.copy2(OUTPUT_ZIP, DOWNLOADS_ZIP)
    print(f"  2. {DOWNLOADS_ZIP}")
except Exception as e:
    print(f"  Note on copy to Downloads: {e}")
print("=" * 80)
