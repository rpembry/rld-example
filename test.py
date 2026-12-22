"""Offline checks against a local foundation. No boot, network or credentials."""
from datetime import datetime
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zoneinfo import ZoneInfo


ROOT = Path(__file__).resolve().parent


def test(base, tmp):
    home = tmp / "home"
    home.mkdir()
    checkout = tmp / "base"
    (checkout / "host").mkdir(parents=True)
    (checkout / "create").touch()
    allow = checkout / "host/home.folders"
    shutil.copyfile(base / "host/home.folders", allow)
    env = dict(HOME=str(home), XDG_STATE_HOME=str(tmp / "state"), PATH=f"{tmp}:/usr/bin")
    staged = home / "PublicExample"

    def run(*args, expected=0):
        result = subprocess.run(args, text=True, capture_output=True, env=env, timeout=20)
        if result.returncode != expected:
            raise RuntimeError(f"Unexpected exit {result.returncode}: {result.stderr}")
        return result.stdout

    stage = [sys.executable, "-IB", ROOT / "stage.py", checkout]
    run(*stage)
    assert not staged.exists()
    run(*stage, "--apply")
    assert allow.read_text().splitlines()[-1] == "PublicExample"
    run(*stage, "--apply", expected=2)
    assert set(p.name for p in staged.iterdir()) == {"inbox.py", "review.py", "review.json"}

    # Use the real runner's local backend and inbox CLI with disposable storage.
    launcher = tmp / "rld-script"
    launcher.write_text('#!/bin/bash\nexec /usr/bin/python3 -IB "$RUNNER" "$1" --local "${@:2}"\n')
    launcher.chmod(0o700)
    env["RUNNER"] = str(base / "lib/runner.py")
    shutil.copyfile(base / "desktop/rld-notices", tmp / "rld-notices")
    (tmp / "rld-notices").chmod(0o700)
    for count, expected in [(4, 0), (5, 1), (8, 1), (0, 1), (6, 2)]:
        run(sys.executable, "-IB", staged / "inbox.py", str(count))
        cards = json.loads(run("rld-notices", "list", "--json"))
        assert len(cards) == expected
    assert [card["body"] for card in cards] == [
        "6 items are ready for review.", "5 items are ready for review."]
    job = [sys.executable, "-IB", env["RUNNER"], "run", staged / "review.py",
           "--local", "--config", staged / "review.json"]
    for _ in range(2):
        preview = json.loads(run(*job, "--dry-run", "--", "5", "--preview-push"))
        assert preview["notices"] == 1 and preview["accepted"] == 0
    run(*job, "--", "-1", expected=1)
    run(*job, "--", "5", "--preview-push", expected=1)

    policy = runpy.run_path(str(base / "notify/notify.py"))["policy"]
    path = tmp / "notifications.json"
    shutil.copyfile(ROOT / "notifications.json", path)
    path.chmod(0o600)
    zone = ZoneInfo("America/New_York")
    for month in (1, 7):
        for hour, minute, quiet in [(21, 59, False), (22, 0, True), (6, 59, True), (7, 0, False)]:
            when = datetime(2026, month, 10, hour, minute, tzinfo=zone)
            interval, blocked = policy(path, when.timestamp())
            assert interval == 300 and bool(blocked) == quiet
    print("Passed staging, local job, inbox, phone preview and quiet-hour boundaries.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Use python3 -B test.py /path/to/foundation")
    with TemporaryDirectory(dir=ROOT) as temp:
        test(Path(sys.argv[1]).resolve(), Path(temp))
