# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import sys

from frontend.api_client import ApiClient
from frontend.version_info import validate_frontend_version, current_branch


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="ETL Frontend CLI")
    parser.add_argument("--api", default="http://127.0.0.1:8765")
    parser.add_argument("command", nargs="?", default="health", choices=["health", "root", "pipelines", "run"])
    parser.add_argument("--pipeline", default="customer")
    args = parser.parse_args(argv)

    expected, actual, ok = validate_frontend_version()
    if not ok:
        print("FAIL FAST: frontend Python mismatch expected", expected, "actual", actual)
        return 2

    client = ApiClient(args.api)
    if args.command == "health":
        print(json.dumps(client.health(), indent=2))
    elif args.command == "root":
        print(json.dumps(client.root(), indent=2))
    elif args.command == "pipelines":
        print(json.dumps(client.pipelines(), indent=2))
    elif args.command == "run":
        print(json.dumps(client.run_pipeline(args.pipeline), indent=2))
    print("Branch:", current_branch())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
