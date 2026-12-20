"""rattle-boot command line: `new` generates an application, `doctor` checks the environment."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from . import __version__, templates

NAME = re.compile(r"^[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*$")


def generate(name: str, dest: Path, registry: str = templates.REGISTRY) -> list[Path]:
    if not NAME.match(name):
        raise ValueError(f"invalid name {name!r}: lowercase letters, digits, '-' or '_', starting with a letter")
    if "\n" in registry or '"' in registry or "\\" in registry:
        raise ValueError("invalid registry value")
    if dest.exists():
        raise FileExistsError(f"{dest} already exists")

    def fill(text: str) -> str:
        return text.replace("@NAME@", name).replace("@CRATE@", name.replace("-", "_")).replace("@REGISTRY@", registry)

    files = {
        "Rattle.toml": templates.MANIFEST,
        "config/application.toml": templates.CONFIG,
        "src/main.rs": templates.MAIN,
        "README.md": templates.README,
        ".gitignore": templates.GITIGNORE,
    }
    written = []
    for rel, text in files.items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(fill(text), encoding="utf-8")
        written.append(p)
    tomllib.loads((dest / "Rattle.toml").read_text(encoding="utf-8"))  # the generated manifest must parse
    tomllib.loads((dest / "config" / "application.toml").read_text(encoding="utf-8"))
    return written


def cmd_new(args) -> int:
    dest = Path(args.dir or args.name)
    try:
        files = generate(args.name, dest, args.registry)
    except (ValueError, FileExistsError) as e:
        print(f"rattle-boot: error: {e}", file=sys.stderr)
        return 2
    print(f"created {dest}/ with {len(files)} files. Next: cd {dest} && rattle-package build --unproved -o target/app.bin")
    return 0


def cmd_doctor(_args) -> int:
    ok = True
    for tool, why in (("docker", "builds run in the toolchain image"), ("git", "git dependencies and the registry"), ("python3", "rattle-package and rattle-boot")):
        found = shutil.which(tool)
        print(f"{'ok     ' if found else 'MISSING'} {tool}: {why}")
        ok = ok and bool(found)
    rp = shutil.which("rattle-package")
    print(f"{'ok     ' if rp else 'MISSING'} rattle-package: {rp or 'clone https://github.com/rattle-tools/rattle-package and put bin/ on PATH'}")
    ok = ok and bool(rp)
    if shutil.which("docker"):
        r = subprocess.run(["docker", "image", "inspect", "ghcr.io/rattle-tools/rattle:0.2.0-full"], capture_output=True)
        print(f"{'ok     ' if r.returncode == 0 else 'note   '} toolchain image 0.2.0-full: " + ("present" if r.returncode == 0 else "not pulled yet (about 2.4 GB compressed); rattle-package pulls it on first use"))
    return 0 if ok else 1


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="rattle-boot", description="Generate Rattle applications (unofficial, experimental).")
    p.add_argument("--version", action="version", version=f"rattle-boot {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("new", help="generate a web application")
    s.add_argument("name")
    s.add_argument("--dir", help="target directory (default: NAME)")
    s.add_argument("--registry", default=templates.REGISTRY, help="registry for the dependencies")
    s.set_defaults(fn=cmd_new)
    s = sub.add_parser("doctor", help="check that the tools needed are installed")
    s.set_defaults(fn=cmd_doctor)
    args = p.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
