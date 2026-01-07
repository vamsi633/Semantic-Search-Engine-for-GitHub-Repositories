import os
import shutil
import git
from chunking import chunk_file
# 1. Define where we clone repos
CLONE_DIR = "./temp_repos"

def clone_repo(repo_url):
    """
    Clones a GitHub repo to a local directory.
    Returns the path to the cloned repo.
    """
    repo_name = repo_url.split("/")[-1].replace(".git", "")
    repo_path = os.path.join(CLONE_DIR, repo_name)

    # Clean up previous runs (Idempotency - vital for good systems)
    if os.path.exists(repo_path):
        shutil.rmtree(repo_path)
    
    os.makedirs(repo_path)

    print(f"📥 Cloning {repo_name}...")
    git.Repo.clone_from(repo_url, repo_path)
    print(f"✅ Cloned to {repo_path}")
    
    return repo_path

def get_files(repo_path):
    """
    Walks through the repo and returns a list of file paths.
    Filters out non-code files.
    """
    allowed_extensions = {'.js', '.ts', '.py', '.tsx', '.jsx'}
    file_paths = []

    for root, _, files in os.walk(repo_path):
        # Skip hidden folders like .git
        if '.git' in root:
            continue
            
        for file in files:
            _, ext = os.path.splitext(file)
            if ext in allowed_extensions:
                file_paths.append(os.path.join(root, file))
                
    return file_paths

if __name__ == "__main__":
    repo_path = clone_repo("https://github.com/trekhleb/javascript-algorithms")
    files = get_files(repo_path)
    
    print(f"🔍 Found {len(files)} code files.")
    
    # --- NEW LOGIC BELOW ---
    total_chunks = 0
    
    # Let's just process the first 10 files to test, so we don't spam the console
    for file_path in files[:10]:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            chunks = chunk_file(file_path, content)
            total_chunks += len(chunks)
            
            print(f"📄 {os.path.basename(file_path)} -> {len(chunks)} chunks")
            
            # Print the first chunk of each file just to see if it worked
            if chunks:
                print(f"   Sample chunk: {chunks[0]['code'][:50]}...")
                
        except Exception as e:
            print(f"Error processing {file_path}: {e}")

    print(f"✅ Integration Test Complete. Total chunks found in sample: {total_chunks}")
