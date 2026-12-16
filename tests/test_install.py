import os
import plistlib
import shutil
import subprocess
import sys
from pathlib import Path


def test_login_job_starts_synced_python_directly(tmp_path):
    repo = tmp_path.resolve() / "Tab Triage"
    (repo / "scripts").mkdir(parents=True)
    installer = repo / "scripts/install.sh"
    shutil.copy(Path(__file__).parents[1] / "scripts/install.sh", installer)
    (repo / "pyproject.toml").write_text(
        '[project]\nname = "tab-triage"\nversion = "0.1.0"\nrequires-python = ">=3.12"\n'
    )

    # Use real uv offline. Keep launchd and the live server out of this test.
    home = tmp_path / "home"
    tools = home / ".local/bin"
    tools.mkdir(parents=True)
    for name in ("claude", "launchctl", "curl"):
        (tools / name).symlink_to("/usr/bin/true")
    (home / "Library/Logs").mkdir(parents=True)
    (home / "Library/Logs/tab-triage.log").touch()
    subprocess.run([installer], check=True, env={
        "HOME": str(home), "PATH": f"{tools}:{os.environ['PATH']}",
        "UV_PYTHON": sys.executable, "UV_OFFLINE": "1", "UV_NO_CONFIG": "1",
    })

    job = plistlib.loads((home / "Library/LaunchAgents/local.tab-triage.plist").read_bytes())
    python = repo / ".venv/bin/python"
    assert os.access(python, os.X_OK)
    assert job["WorkingDirectory"] == str(repo)
    assert job["ProgramArguments"] == [str(python), "-m", "server", "--port", "8765"]
