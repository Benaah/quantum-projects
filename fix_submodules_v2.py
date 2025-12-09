import os
import subprocess
import shutil
import time
import stat
import configparser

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
wrong_github_base = "https://github.com/Benahh/"

def on_rm_error(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)

print("Starting submodule correction/fix...")

if not os.path.exists(os.path.join(base_dir, '.git')):
    subprocess.run(['git', 'init'], cwd=base_dir, check=True)

# 1. Check/Fix existing .gitmodules if it exists
if os.path.exists('.gitmodules'):
    print("Checking .gitmodules for incorrect URLs...")
    # We can use git config to read/write .gitmodules
    for folder, repo_name in projects.items():
        correct_url = f"{correct_github_base}{repo_name}"
        
        # Check current url
        result = subprocess.run(['git', 'config', '-f', '.gitmodules', '--get', f'submodule.{folder}.url'], capture_output=True, text=True)
        current_url = result.stdout.strip()
        
        if current_url and 'Benahh' in current_url:
            print(f"  Fixing URL for {folder}...")
            subprocess.run(['git', 'config', '-f', '.gitmodules', f'submodule.{folder}.url', correct_url], check=True)
            subprocess.run(['git', 'submodule', 'sync', folder], check=True)
            # Also update the submodule's origin remote if initialized
            sub_git_dir = os.path.join(base_dir, '.git', 'modules', folder)
            if os.path.exists(sub_git_dir):
                 subprocess.run(['git', 'remote', 'set-url', 'origin', correct_url], cwd=os.path.join(base_dir, folder), check=False)
            print("  Fixed.")

# 2. Add missing submodules
for folder, repo_name in projects.items():
    repo_url = f"{correct_github_base}{repo_name}"
    folder_path = os.path.join(base_dir, folder)
    backup_path = os.path.join(base_dir, f"{folder}_backup")
    
    print(f"\nProcessing {folder}...")
    
    # Check if it's already a submodule
    is_submodule = False
    if os.path.exists(folder_path):
        git_item = os.path.join(folder_path, '.git')
        if os.path.exists(git_item) and os.path.isfile(git_item):
             is_submodule = True
    
    if is_submodule:
        print("  Already a submodule. (Verified URL in step 1)")
        continue

    # Cleanup backup if exists
    if os.path.exists(backup_path):
        try: shutil.rmtree(backup_path, onerror=on_rm_error)
        except: pass

    # If it's a normal folder, backup and replace
    if os.path.exists(folder_path):
        print(f"  Backing up local folder to {backup_path}...")
        try:
            shutil.copytree(folder_path, backup_path)
            shutil.rmtree(folder_path, onerror=on_rm_error)
        except Exception as e:
            print(f"  Failed to backup/remove folder: {e}")
            continue

    # Add submodule
    print(f"  Adding submodule from {repo_url}...")
    try:
        subprocess.run(['git', 'submodule', 'add', '--force', repo_url, folder], cwd=base_dir, check=True)
        print("  Success.")
        if os.path.exists(backup_path):
            try: shutil.rmtree(backup_path, onerror=on_rm_error)
            except: pass
    except subprocess.CalledProcessError as e:
        print(f"  Failed to add submodule: {e}")
        # Restore backup
        if os.path.exists(backup_path) and not os.path.exists(folder_path):
            os.rename(backup_path, folder_path)

print("\nCommitting changes...")
try:
    subprocess.run(['git', 'add', '.'], cwd=base_dir, check=True)
    subprocess.run(['git', 'commit', '-m', 'Configure submodules with correct Benaah URLs'], cwd=base_dir, check=True)
    print("Complete.")
except Exception as e:
    print(f"Commit failed: {e}")
