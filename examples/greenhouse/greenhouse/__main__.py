"""python3 -m greenhouse [run | spec | simulate [--cycles N] [--http]]"""

import argparse
import json
import logging
import sys

from . import settings, simulate, spec
from .service import Service


def main(argv=None):
    parser = argparse.ArgumentParser(prog="greenhouse", description="Greenhouse climate service")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("run", help="run the service (the default)")
    commands.add_parser("spec", help="print the interface description as JSON")
    sim = commands.add_parser("simulate", help="run against an in-process plant model")
    sim.add_argument("--cycles", type=int, default=60)
    sim.add_argument("--http", action="store_true", help="also serve the HTTP API, on a free port")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    if args.command == "spec":
        print(json.dumps(spec.describe(), indent=2))
    elif args.command == "simulate":
        print(json.dumps(simulate.run(settings.from_env(), cycles=args.cycles, serve_http=args.http), indent=2))
    else:
        service = Service(settings.from_env())
        service.start()
        try:
            service.run_forever()
        except KeyboardInterrupt:
            service.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
