"""Export or verify the versioned API contract without a database."""

import argparse
import json
from pathlib import Path

from rps_arena.main import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path, default=Path("docs/openapi.json"))
    args = parser.parse_args()
    content = (
        json.dumps(
            create_app(check_database=lambda: True).openapi(),
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    if args.check:
        if json.loads(args.output.read_text(encoding="utf-8")) != json.loads(content):
            raise SystemExit("OpenAPI contract differs; regenerate it")
    else:
        args.output.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
