import os
import shutil
from pathlib import Path

def create_backup():
    base_dir = Path(r"c:\Users\motilal\.gemini\antigravity-ide\scratch\osteo_xai_system").resolve()
    backup_dir = base_dir.parent / "backup_pre_audit_fixes"
    
    if backup_dir.exists():
        shutil.rmtree(backup_dir)
    backup_dir.mkdir(parents=True, exist_ok=True)

    exclude_dirs = {"venv", ".venv", "__pycache__", ".git", ".pytest_cache", "raw_btxrd", "node_modules"}
    exclude_exts = {".pyc", ".pyo", ".log"}
    exclude_files = {"osteo_xai_system.zip", "BTXRD.zip"}

    copied_files = 0
    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
        rel_root = Path(root).relative_to(base_dir)
        target_root = backup_dir / rel_root
        target_root.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            if file in exclude_files:
                continue
            src_file = Path(root) / file
            if src_file.suffix in exclude_exts:
                continue
            dst_file = target_root / file
            shutil.copy2(src_file, dst_file)
            copied_files += 1

    print(f"[OK] Complete backup created successfully: {copied_files} files copied to {backup_dir}")

if __name__ == "__main__":
    create_backup()
