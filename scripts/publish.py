"""Prepare/publish versioned Docker images. Dry run unless --execute is given."""
import argparse
import re
import shlex
import subprocess
from pathlib import Path

def reference(registry, owner, version):
    if not re.fullmatch(r"[a-z0-9]+(?:[-_.][a-z0-9]+)*", owner):
        raise ValueError("Owner must be lowercase letters, numbers, or separators")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,2}", version):
        raise ValueError("Use a numeric version such as 1.0 or 1.1")
    prefix = "docker.io" if registry == "hub" else "ghcr.io"
    return f"{prefix}/{owner}/mon-app-devops:{version}"

def plan(registry, owner, version, latest=False):
    ref = reference(registry, owner, version)
    local = f"mon-app:{version}"
    commands = [
        ["docker", "build", "--build-arg", f"APP_VERSION={version}", "-t", local, "."],
        ["docker", "tag", local, ref],
        ["docker", "push", ref],
        ["docker", "pull", ref],
    ]
    if latest:
        stable = ref.rsplit(":", 1)[0] + ":latest"
        commands.extend([["docker", "tag", local, stable], ["docker", "push", stable]])
    return commands

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registry", choices=["hub", "ghcr"], required=True)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--version", required=True)
    ap.add_argument("--latest", action="store_true", help="Also publish latest after testing")
    ap.add_argument("--execute", action="store_true", help="Run commands including push")
    args = ap.parse_args()
    try:
        commands = plan(args.registry, args.owner, args.version, args.latest)
    except ValueError as exc:
        ap.error(str(exc))
    print("EXECUTION" if args.execute else "DRY RUN - NO DOCKER COMMAND EXECUTED", flush=True)
    if args.execute:
        print("Authentication must already be configured; no token is read by this script.", flush=True)
    for command in commands:
        print("$ " + shlex.join(command), flush=True)
        if args.execute:
            subprocess.run(command, cwd=Path(__file__).resolve().parents[1], check=True)

if __name__ == "__main__":
    main()
