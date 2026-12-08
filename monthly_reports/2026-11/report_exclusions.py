"""Load month-specific customer exclusions from a Git-ignored private file."""

from pathlib import Path


def parse_args(args, required):
    if len(args) == required:
        return args, set()
    if len(args) != required + 2 or args[-2] != "--exclude-file":
        raise ValueError("마지막에 --exclude-file private/exclusions.txt를 지정하세요.")
    source = Path(args[-1])
    if source.parent.name != "private":
        raise ValueError("제외 회원 명단은 private/ 폴더에 보관하세요.")
    excluded = {line.strip() for line in source.read_text(encoding="utf-8").splitlines()
                if line.strip() and not line.lstrip().startswith("#")}
    return args[:required], excluded
