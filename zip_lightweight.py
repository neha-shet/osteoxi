import os
import zipfile
from pathlib import Path

base_dir = Path(r"c:\Users\motilal\.gemini\antigravity-ide\scratch\osteo_xai_system").resolve()
zip_path = base_dir.parent / "osteo_xai_system_lightweight.zip"

exclude_dirs = {"venv", ".venv", "__pycache__", ".git", ".pytest_cache", ".idea", ".vscode", "node_modules", "dataset"}
exclude_exts = {".pyc", ".pyo", ".pyd", ".log"}
exclude_files = {"osteo_xai_system.zip", "osteo_xai_system_lightweight.zip"}

with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
        for file in files:
            if file in exclude_files:
                continue
            file_path = Path(root) / file
            if file_path.suffix in exclude_exts:
                continue
            rel_path = file_path.relative_to(base_dir)
            zipf.write(file_path, arcname=str(Path("osteo_xai_system") / rel_path))

print(f"Created lightweight package: {zip_path} ({zip_path.stat().st_size / (1024*1024):.2f} MB)")
