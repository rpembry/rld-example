"""Pass a count to a container, then save a local card on a rising edge."""
from pathlib import Path
import json
import subprocess
import sys


def main(argv):
    if len(argv) != 1 or not argv[0].isascii() or not argv[0].isdecimal():
        raise SystemExit("Usage: python3 inbox.py COUNT")
    folder = Path(__file__).resolve().parent
    run = subprocess.run([
        "rld-script", "run", str(folder / "review.py"), "--name", "sample-review",
        "--config", str(folder / "review.json"), "--", argv[0],
    ], text=True, stdout=subprocess.PIPE, check=True)
    result = json.loads(run.stdout)["result"]
    if not result["new_batch"]:
        print("No new batch.")
        return
    message = f"{result['count']} items are ready for review."
    print(message, flush=True)
    subprocess.run([
        "rld-notices", "add", "--source", "Sample job", "--title", "Review queue",
    ], input=message, text=True, check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
