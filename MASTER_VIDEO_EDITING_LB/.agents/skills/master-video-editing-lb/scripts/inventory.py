"""Read-only local inventory. Output private JSON with relative paths and duplicate groups."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

from cut import AUDIO, VIDEO, PHOTO


def fingerprint(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
        after = os.fstat(stream.fileno())
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise OSError("changed during scan")
    return after.st_size, h.hexdigest()


def scan(folder):
    folder = folder.resolve(strict=True)
    if not folder.is_dir():
        raise ValueError("Expected a local directory")
    groups, rows, pending = {}, [], [folder]
    while pending:
        here = pending.pop()
        try:
            entries = sorted(here.iterdir(), key=lambda p: p.name)
        except OSError as error:
            rows.append(dict(path=here.relative_to(folder).as_posix(), status="error",
                             reason=error.strerror or type(error).__name__))
            continue
        for file in entries:
            rel = file.relative_to(folder).as_posix()
            info = {"path": rel}
            try:
                s = file.lstat()
                if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & 0x400:
                    info.update(status="skip", reason="link or reparse point")
                elif stat.S_ISDIR(s.st_mode):
                    if file.name != ".git":
                        pending.append(file)
                    else:
                        info.update(status="skip", reason="Git metadata")
                        rows.append(info)
                    continue
                elif not stat.S_ISREG(s.st_mode):
                    info.update(status="skip", reason="special entry")
                else:
                    ext = file.suffix.lower()
                    kind = next((k for k, types in [("photo", PHOTO), ("video", VIDEO),
                                 ("audio", AUDIO)] if ext in types), None)
                    if not kind:
                        info.update(status="unsupported", bytes=s.st_size)
                    else:
                        size, digest = fingerprint(file)
                        info.update(status="indexed" if size else "empty",
                                    kind=kind, bytes=size, sha256=digest)
                        if size:
                            groups.setdefault(digest, []).append(rel)
            except OSError as error:
                info.update(status="error", reason=error.strerror or type(error).__name__)
            rows.append(info)
    counts = {}
    for item in rows:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return dict(counts=counts, unique_media=len(groups),
                duplicate_groups=[sorted(group) for group in groups.values() if len(group) > 1],
                items=sorted(rows, key=lambda x: x["path"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        result = scan(args.directory)
        print(json.dumps(result, indent=2))
        return 1 if any(k in result["counts"] for k in ("error", "empty", "skip", "unsupported")) else 0
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
