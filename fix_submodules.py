import os
import subprocess
import shutil
import time
import stat

projects = {
    'algorithms': 'quantum-algorithms',
    'cryptography': 'quantum-cryptography',
    'simulation': 'quantum-simulation',
    'hardware': 'quantum-hardware',
    'machine-learning': 'quantum-machine-learning',
    'games-optimization': 'quantum-games-optimization',
    'error-handling': 'quantum-error-handling',
    'demonstrations': 'quantum-demonstrations'
}

base_dir = os.getcwd()
github_base = "https://github.com/Benaah/"

def on_rm_error(func, path, exc_info):
    # Error handler for shutil.rmtree to handle read-only files
    os.chmod(path, stat.S_IWRITE)
    func(path)

print("Starting submodule fix...")

# Ensure git is initialized (it should be from previous step)
if not os.path.exists(os.path.join(base_dir, '.git')):
    subprocess.run(['git', 'init'], cwd=base_dir, check=True)

for folder, repo_name in projects.items():
    repo_url = f"{github_base}{repo_name}"
    folder_path = os.path.join(base_dir, folder)
    backup_path = os.path.join(base_dir, f"{folder}_backup")
    
    print(f"\nProcessing {folder}...")
    
    # 1. Cleanup previous backups if any
    if os.path.exists(backup_path):
        print(f"  Removing old backup {backup_path}...")
        try:
            shutil.rmtree(backup_path, onerror=on_rm_error)
        except Exception as e:
            print(f"  Warning: Could not remove old backup: {e}")

    # 2. Check if folder exists
    if os.path.exists(folder_path):
        # Check if it's already a submodule (has .git file not folder)
        # If it has .git folder, it's a repo, need to replace with submodule
        # If it has .git file, it's already a submodule (or close to it)
        
        is_submodule = False
        git_item = os.path.join(folder_path, '.git')
        if os.path.exists(git_item) and os.path.isfile(git_item):
             is_submodule = True
             print("  Already appears to be a submodule.")
        
        if not is_submodule:
            print(f"  Backing up local folder to {backup_path}...")
            # Copytree is safer than rename for failure/rollback
            try:
                shutil.copytree(folder_path, backup_path)
            except Exception as e:
                print(f"  Failed to backup (copy): {e}")
                # Try rename if copy fails
                try:
                    os.rename(folder_path, backup_path)
                except Exception as e2:
                    print(f"  Failed to backup (rename): {e2}")
                    print("  Skipping this project due to file locks.")
                    continue
            
            # Now delete original
            print("  Removing original folder...")
            try:
                shutil.rmtree(folder_path, onerror=on_rm_error)
            except Exception as e:
                print(f"  Failed to remove folder: {e}")
                print("  Skipping submodule add.")
                continue

    # 3. Add submodule
    if not os.path.exists(folder_path):
        print(f"  Adding submodule from {repo_url}...")
        try:
            subprocess.run(['git', 'submodule', 'add', '--force', repo_url, folder], cwd=base_dir, check=True)
            print("  Success.")
            
            # Remove backup if success
            if os.path.exists(backup_path):
                print("  removing backup...")
                try:
                     shutil.rmtree(backup_path, onerror=on_rm_error)
                except:
                    pass
        except subprocess.CalledProcessError as e:
            print(f"  Failed to add submodule: {e}")
            # Restore backup
            if os.path.exists(backup_path) and not os.path.exists(folder_path):
                print("  Restoring backup...")
                os.rename(backup_path, folder_path)
    else:
        print("  Folder exists (probably already a submodule). Checking status.")

print("\nCommitting changes...")
try:
    subprocess.run(['git', 'add', '.'], cwd=base_dir, check=True)
    subprocess.run(['git', 'commit', '-m', 'Add submodules'], cwd=base_dir, check=True)
    print("Complete.")
except Exception as e:
    print(f"Commit failed (maybe nothing to commit): {e}")
