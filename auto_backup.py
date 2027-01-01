import subprocess
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LOG_FILE = ROOT / "auto_backup.log"
POLL_SECONDS = 60


@dataclass(frozen=True)
class RepoConfig:
    path: Path
    branch: str
    remote: str
    push_refspec: str
    label: str
    clean_snapshot: bool = False


REPOS = (
    RepoConfig(ROOT, "main", "origin", "main", "root"),
    RepoConfig(
        ROOT / "jarvis",
        "master",
        "origin",
        "jarvis-clean:jarvis",
        "jarvis",
        clean_snapshot=True,
    ),
)


def log(message: str) -> None:
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}"
    print(line, flush=True)
    with LOG_FILE.open("a", encoding="utf-8") as log_file:
        log_file.write(line + "\n")


def git(repo: RepoConfig, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["git", "-C", str(repo.path), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "unknown Git error"
        raise RuntimeError(f"{repo.label}: git {' '.join(args)} failed: {detail}")
    return result


def backup(repo: RepoConfig) -> bool:
    status = git(repo, "status", "--porcelain").stdout
    if not status.strip():
        return False

    git(repo, "add", "-A")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    commit = git(repo, "commit", "-m", f"Auto backup {timestamp}", check=False)
    if commit.returncode != 0:
        detail = commit.stderr.strip() or commit.stdout.strip()
        if "nothing to commit" not in detail.lower():
            raise RuntimeError(f"{repo.label}: commit failed: {detail}")
        return False

    if repo.clean_snapshot:
        push_clean_snapshot(repo)
    else:
        git(repo, "push", repo.remote, repo.push_refspec)
    log(f"{repo.label}: committed and pushed {repo.push_refspec}")
    return True


def push_clean_snapshot(repo: RepoConfig) -> None:
    git(repo, "switch", repo.branch)
    git(repo, "branch", "-D", "jarvis-clean", check=False)
    git(repo, "switch", "--orphan", "jarvis-clean")
    git(repo, "read-tree", "--reset", "-u", repo.branch)
    git(repo, "rm", "-r", "--cached", ".env", ".venv", check=False)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    git(repo, "commit", "-m", f"Clean backup {timestamp}")
    try:
        git(repo, "push", "--force", repo.remote, repo.push_refspec)
    finally:
        git(repo, "switch", repo.branch)


def main() -> None:
    log("Auto backup watcher started")
    for repo in REPOS:
        try:
            changed = backup(repo)
            if repo.clean_snapshot and not changed:
                push_clean_snapshot(repo)
                log(f"{repo.label}: pushed current clean snapshot")
        except Exception as error:
            log(f"ERROR {error}")
    while True:
        for repo in REPOS:
            try:
                backup(repo)
            except Exception as error:
                log(f"ERROR {error}")
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        log("Auto backup watcher stopped")
