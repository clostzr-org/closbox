import os
import subprocess
import sys


def get_dir_size(path):
    """Calculate total size of a directory in megabytes (MB)."""
    total_bytes = 0
    for dirpath, _, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if not os.path.islink(fp):
                total_bytes += os.path.getsize(fp)
    return total_bytes / (1024 * 1024)


def run_git_command(args, repo_path):
    """Run a git subprocess command safely."""
    result = subprocess.run(
        ["git"] + args, cwd=repo_path, capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"Error running git {' '.join(args)}:\n{result.stderr}")
        sys.exit(1)
    return result.stdout


def cleanup_git_repo(repo_path="."):
    git_dir = os.path.join(repo_path, ".git")

    if not os.path.isdir(git_dir):
        print(f"Error: No .git directory found at '{repo_path}'.")
        sys.exit(1)

    size_before = get_dir_size(git_dir)
    print(f"Initial .git size: {size_before:.2f} MB")
    print("Running cleanup... (this may take a moment for large repos)\n")

    # 1. Expire old reflog entries immediately
    print("1/3 Expiring unreachable reflog entries...")
    run_git_command(["reflog", "expire", "--expire=now", "--all"], repo_path)

    # 2. Prune loose, unreachable objects
    print("2/3 Pruning unreferenced objects...")
    run_git_command(["prune", "--expire=now"], repo_path)

    # 3. Pack remaining objects and run garbage collection
    print("3/3 Compressing and repacking object database...")
    run_git_command(["gc", "--prune=now", "--aggressive"], repo_path)

    size_after = get_dir_size(git_dir)
    saved = size_before - size_after

    print("\n" + "=" * 40)
    print("Cleanup Complete!")
    print(f"Final .git size: {size_after:.2f} MB")
    print(f"Total space saved: {max(0, saved):.2f} MB")
    print("=" * 40)


if __name__ == "__main__":
    target_repo = sys.argv[1] if len(sys.argv) > 1 else "."
    cleanup_git_repo(target_repo)
