import argparse
import re
import subprocess
from enum import Enum
from pathlib import Path, PurePosixPath


class TriageRole(str, Enum):
    NEEDS_TRIAGE = "needs-triage"
    NEEDS_INFO = "needs-info"
    READY_FOR_AGENT = "ready-for-agent"
    READY_FOR_HUMAN = "ready-for-human"
    WONTFIX = "wontfix"


ROLES = {role.value for role in TriageRole}
WAYFINDER_TYPES = {"research", "prototype", "grilling", "task"}
WAYFINDER_STATUSES = {"open", "claimed", "resolved"}
FIELD = re.compile(r"^(Status|Triage|Type):[ \t]*(.*)$")
NEW_FILENAME = re.compile(r"[0-9]{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.md\Z")


def is_ticket(path):
    parts = PurePosixPath(path).parts
    return (len(parts) == 4 and parts[0] == ".scratch" and parts[2] == "issues"
            and parts[3].endswith(".md") and parts[3] != "README.md")


def metadata(text):
    fields = {}
    duplicates = set()
    in_fence = False
    for line in text.splitlines():
        if line.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.startswith("## "):
            break
        match = FIELD.fullmatch(line)
        if match:
            key, value = match.groups()
            if key in fields:
                duplicates.add(key)
            fields[key] = value.strip()
    return fields, duplicates


def validate(path, text, *, new=False):
    fields, duplicates = metadata(text)
    errors = [f"duplicate {key} field" for key in sorted(duplicates)]
    status = fields.get("Status", "")
    triage = fields.get("Triage")
    wayfinder_type = fields.get("Type")
    if triage is not None and triage not in ROLES:
        errors.append(f"unknown Triage value {triage!r}")
    if wayfinder_type is not None:
        if wayfinder_type not in WAYFINDER_TYPES:
            errors.append(f"unknown Type value {wayfinder_type!r}")
        if status not in WAYFINDER_STATUSES:
            errors.append("wayfinder Status must be open, claimed, or resolved")
    elif new and triage is None and status not in ROLES:
        errors.append("new ticket needs a triage role in Triage or Status")
    if new and (not NEW_FILENAME.fullmatch(path.name) or path.name.startswith("00-")):
        errors.append("new ticket filename must use NN-slug.md with NN from 01 to 99")
    return errors


def git_paths(root, *args):
    output = subprocess.check_output(["git", *args], cwd=root)
    return {Path(path.decode()) for path in output.split(b"\0") if path and is_ticket(path.decode())}


def changes(root, base):
    revision = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", f"{base}^{{commit}}"], cwd=root,
    ).decode().strip()
    args = ("diff", "--name-only", "-z", "--find-renames")
    touched = git_paths(root, *args, "--diff-filter=ACMRT", revision, "--", ".scratch/")
    added = git_paths(root, *args, "--diff-filter=A", revision, "--", ".scratch/")
    return touched, added


def main():
    parser = argparse.ArgumentParser(description="Check local issue metadata and new ticket filenames.")
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--labels", action="store_true", help="list the permitted triage roles")
    options.add_argument("--base", help="check new and changed tickets relative to this commit")
    options.add_argument("--new", metavar="PATH", nargs="+", type=Path,
                         help="check explicit untracked tickets using paths relative to the repository root")
    args = parser.parse_args()
    if args.labels:
        print("\n".join(role.value for role in TriageRole))
        return 0
    root = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
    if args.new:
        for path in args.new:
            if path.is_absolute() or ".." in path.parts or not is_ticket(path):
                parser.error(f"invalid local ticket path: {path}")
        touched = new = set(args.new)
    else:
        touched, new = changes(root, args.base)
    failed = False
    for path in sorted(touched):
        source = root / path
        if source.is_symlink() or not source.is_file():
            print(f"{path}: issue must be a regular Markdown file")
            failed = True
            continue
        for error in validate(path, source.read_text(encoding="utf-8"), new=path in new):
            print(f"{path}: {error}")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
