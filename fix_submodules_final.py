import os
import subprocess
import shutil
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
correct_github_base = "https://github.com/Benaah/"

def on_rm_error(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)

print("Starting submodule correction...")

# Initialize main repo if needed
if not os.path.exists(os.path.join(base_dir, '.git')):
    subprocess.run(['git', 'init'], cwd=base_dir, check=True)

# 1. Clean up potential mess from previous runs
# Only delete _backup folders
for item in os.listdir(base_dir):
    if item.endswith('_backup') and os.path.isdir(item):
        print(f"Cleaning up old backup: {item}")
        try: shutil.rmtree(item, onerror=on_rm_error)
        except: pass

# 2. Add/Fix submodules
for folder, repo_name in projects.items():
    repo_url = f"{correct_github_base}{repo_name}"
    folder_path = os.path.join(base_dir, folder)
    backup_path = os.path.join(base_dir, f"{folder}_backup")
    
    print(f"\nProcessing {folder} -> {repo_url}")
    
    # Check if it is already a valid submodule
    is_valid_submodule = False
    if os.path.exists(folder_path):
        # A submodule is typically a file pointing to the git dir, or a folder with .git file
        git_entry = os.path.join(folder_path, '.git')
        if os.path.exists(git_entry) and os.path.isfile(git_entry):
            # Check if the URL is correct
            try:
                # We need to check the config in the main repo context
                result = subprocess.run(['git', 'config', '--get', f'submodule.{folder}.url'], cwd=base_dir, capture_output=True, text=True)
                current_url = result.stdout.strip()
                if "Benaah" in current_url:
                    is_valid_submodule = True
                    print("  Already a correct submodule.")
                else:
                    print(f"  Submodule exists but URL incorrect: {current_url}")
            except:
                pass
    
    if is_valid_submodule:
        continue

    # If it exists but is not a submodule (e.g. a standard git repo I initialized earlier), backup and remove
    if os.path.exists(folder_path):
        print(f"  Backing up local folder to {backup_path}...")
        try:
            shutil.copytree(folder_path, backup_path)
            shutil.rmtree(folder_path, onerror=on_rm_error)
        except Exception as e:
            print(f"  Failed to move folder: {e}")
            continue
            
    # Add submodule
    print(f"  Adding submodule...")
    try:
        # --force is helpful if git thinks the submodule path already exists in index
        subprocess.run(['git', 'submodule', 'add', '--force', repo_url, folder], cwd=base_dir, check=True)
        print("  Success.")
        
        # Cleanup backup
        if os.path.exists(backup_path):
             try: shutil.rmtree(backup_path, onerror=on_rm_error)
             except: pass
             
    except subprocess.CalledProcessError as e:
        print(f"  Failed to add submodule: {e}")
        # Try to restore backup if folder empty/missing
        if os.path.exists(backup_path) and (not os.path.exists(folder_path) or not os.listdir(folder_path)):
             print("  Restoring backup...")
             if os.path.exists(folder_path):
                 os.rmdir(folder_path)
             os.rename(backup_path, folder_path)

print("\nFinalizing...")
try:
    subprocess.run(['git', 'add', '.'], cwd=base_dir, check=True)
    subprocess.run(['git', 'commit', '-m', "Setup submodules for Benaah"], cwd=base_dir, check=False)
    print("Done.")
except Exception as e:
    print(f"Commit error (might be nothing to commit): {e}")
