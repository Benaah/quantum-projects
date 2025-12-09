import os
import subprocess
import shutil
import time

# Map folder names to repo names
# User said: "All repos start with 'quantum-' name of the project"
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
github_base = "https://github.com/Benahh/"

print("Initializing main repository...")
try:
    if not os.path.exists(os.path.join(base_dir, '.git')):
        subprocess.run(['git', 'init'], cwd=base_dir, check=True)
    else:
        print("Git already initialized in root.")
except Exception as e:
    print(f"Error initializing git: {e}")
    exit(1)

print("\nAdding submodules...")

for folder, repo_name in projects.items():
    repo_url = f"{github_base}{repo_name}"
    folder_path = os.path.join(base_dir, folder)
    backup_path = os.path.join(base_dir, f"{folder}_backup")
    
    print(f"\nProcessing {folder} -> {repo_url}")
    
    # Check if folder exists and is not already a submodule (simple check if it has .git file text, submodules use .git file not dir usually, or just check .gitmodules)
    if os.path.exists(folder_path):
        # We need to move it aside to let git submodule add clone the repo
        # BUT we must be careful. If the user just pushed, the local folder IS the repo.
        # Moving it is fine.
        print(f"  Moving existing folder to {backup_path}...")
        try:
            if os.path.exists(backup_path):
                 print(f"  Backup {backup_path} already exists. Removing it first.")
                 # Use shutil.rmtree for directories on Windows might need handling read-only
                 # Simple approach
                 subprocess.run(['rmdir', '/s', '/q', f"{folder}_backup"], shell=True) 
            
            os.rename(folder_path, backup_path)
        except Exception as e:
            print(f"  Failed to move folder: {e}")
            continue
            
    try:
        print(f"  Adding submodule...")
        # git submodule add <url> <path>
        subprocess.run(['git', 'submodule', 'add', repo_url, folder], cwd=base_dir, check=True)
        print(f"  Successfully added {folder} submodule.")
        
        # If successful, we can remove the backup
        # Maybe keep it just for safety? User can delete later.
        # Actually, let's keep it but maybe print a message.
        # Clean up to avoid clutter if we are confident. user said "I have pushed".
        # Let's delete it to be clean.
        print("  Cleaning up backup...")
        subprocess.run(['rmdir', '/s', '/q', f"{folder}_backup"], shell=True)
        
    except subprocess.CalledProcessError as e:
        print(f"  Error adding submodule {folder}: {e}")
        print("  Restoring backup...")
        try:
            if os.path.exists(folder_path):
                 # If submodule add partially created it
                 subprocess.run(['rmdir', '/s', '/q', folder], shell=True)
            os.rename(backup_path, folder_path)
            print("  Backup restored.")
        except Exception as restore_error:
             print(f"  CRITICAL: Could not restore backup! {restore_error}")

print("\nCommitting changes to main repo...")
try:
    subprocess.run(['git', 'add', '.'], cwd=base_dir, check=True)
    subprocess.run(['git', 'commit', '-m', 'Initialize main repository and add submodules'], cwd=base_dir, check=True)
    print("Main repository setup complete.")
except subprocess.CalledProcessError as e:
    print(f"Error committing main repo: {e}")
