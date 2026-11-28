import os
import zipfile
from pathlib import Path

def create_project_zip():
    base_dir = Path(r"c:\Users\motilal\.gemini\antigravity-ide\scratch\osteo_xai_system").resolve()
    zip_path = base_dir.parent / "osteo_xai_system.zip"
    
    # Also save a copy directly in the project directory for convenience
    project_zip_path = base_dir / "osteo_xai_system.zip"

    exclude_dirs = {
        "venv", ".venv", "__pycache__", ".git", ".pytest_cache", 
        ".idea", ".vscode", "node_modules"
    }
    exclude_exts = {".pyc", ".pyo", ".pyd", ".log"}
    exclude_files = {"osteo_xai_system.zip"}

    print(f"Creating zip file from {base_dir}...")
    
    file_count = 0
    total_bytes = 0

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
        for root, dirs, files in os.walk(base_dir):
            # Prune excluded directories in-place
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
            
            for file in files:
                if file in exclude_files:
                    continue
                file_path = Path(root) / file
                if file_path.suffix in exclude_exts:
                    continue
                
                rel_path = file_path.relative_to(base_dir)
                zipf.write(file_path, arcname=str(Path("osteo_xai_system") / rel_path))
                file_count += 1
                total_bytes += file_path.stat().st_size

    # Also copy to inside project directory
    import shutil
    shutil.copy2(zip_path, project_zip_path)

    zip_size_mb = zip_path.stat().st_size / (1024 * 1024)
    print(f"SUCCESS: Zipped {file_count} files ({total_bytes / (1024*1024):.2f} MB uncompressed).")
    print(f"Archive Size: {zip_size_mb:.2f} MB")
    print(f"Saved to:")
    print(f"1. {zip_path}")
    print(f"2. {project_zip_path}")

if __name__ == "__main__":
    create_project_zip()
