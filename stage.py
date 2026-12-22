"""Stage an example in a fresh RLD checkout. No VM or services are started."""
import argparse
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
FILES = ("review.py", "review.json", "inbox.py")


def stage(base, home, apply):
    selected = (ROOT / "home.folders").read_text()
    if selected != "PublicExample\n":
        raise ValueError("This demonstration stages only PublicExample")
    share = home / selected.strip()
    allow = base / "host/home.folders"
    if (not (base / "create").is_file() or not allow.is_file()
            or allow.resolve() != allow or allow.stat().st_nlink != 1):
        raise ValueError("Use an unmodified foundation checkout")
    if any(s.strip() and not s.startswith("#") for s in allow.read_text().splitlines()):
        raise ValueError("An export list already exists. Review your settings manually.")
    if share.exists() or share.is_symlink():
        raise ValueError("PublicExample already exists. Choose a fresh test environment.")
    print(f"Create {share} with {', '.join(FILES)}")
    print(f"Append {selected.strip()} to {allow}")
    if not apply:
        print("Preview only. Add --apply to stage.")
        return
    share.mkdir(mode=0o700)
    for name in FILES:
        shutil.copyfile(ROOT / "guest" / name, share / name)
    with allow.open("a") as out:
        out.write("\n" + selected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("foundation", type=Path)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        stage(args.foundation.resolve(), Path.home(), args.apply)
    except (ValueError, OSError) as error:
        parser.error(str(error))
