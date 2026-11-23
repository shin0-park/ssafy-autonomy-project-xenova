#!/usr/bin/env python3
"""Restore the original R45 input snapshot and build the Zephyr 1.0.52 bundle."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tarfile


HERE = Path(__file__).resolve().parent
PACKAGER = "platform/scripts/package-xenova-drive-template.py"
BUILDER = "platform/scripts/build-xenova-drive-app.py"
PROFILES = Path("platform/apps/drive/profiles")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_binary(release, original):
    expected = original["files"]["zephyr.bin"]["sha256"]
    binary = (release / "zephyr.bin").read_bytes()
    actual = hashlib.sha256(binary).hexdigest()
    print(f"Original zephyr.bin SHA-256: {expected}")
    print(f"Rebuilt zephyr.bin SHA-256:  {actual}")
    if actual == expected:
        return

    # The embedded ID includes the original .config's absolute-path comments.
    # Compare with that one marker normalized in memory. Keep the new bundle and its identity intact.
    rebuilt = json.loads((release / "firmware.json").read_text(encoding="utf-8"))
    marker = f"xenova-build:{rebuilt['source']['build_id']}".encode()
    original_marker = f"xenova-build:{original['source']['build_id']}".encode()
    if len(marker) != len(original_marker) or binary.count(marker) != 1:
        raise ValueError("rebuilt binary has an unexpected build identity")
    if hashlib.sha256(binary.replace(marker, original_marker, 1)).hexdigest() != expected:
        raise ValueError("rebuilt binary differs beyond its embedded build identity")
    print("Rebuilt zephyr.bin matches the original except for its embedded build ID.")


def restore_sources(repo, source, lock):
    # Read Git objects directly so checkout line endings and local edits do not affect the build.
    files = lock["source_files"]
    with subprocess.Popen(
        ["git", "-C", str(repo), "archive", lock["base_commit"], "platform", "docs/contracts/drive-world"],
        stdout=subprocess.PIPE,
    ) as git:
        with tarfile.open(fileobj=git.stdout, mode="r|") as archive:
            for member in archive:
                if member.name in files or member.name == PACKAGER:
                    if not member.isfile():
                        raise ValueError(f"expected a regular Git file: {member.name}")
                    destination = source / member.name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    with archive.extractfile(member) as stream, destination.open("wb") as output:
                        shutil.copyfileobj(stream, output)
        if git.wait() != 0:
            raise ValueError(f"cannot read pinned Git commit {lock['base_commit']}")

    patch = HERE / "sources.patch"
    apply = ["git", "-C", str(source), "apply", "--whitespace=nowarn"]
    subprocess.run([*apply, "--check", str(patch)], check=True)
    subprocess.run([*apply, str(patch)], check=True)
    for name in lock["crlf_files"]:
        path = source / name
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    shutil.copytree(HERE / "profiles", source / PROFILES, dirs_exist_ok=True)

    for name, expected in files.items():
        path = source / name
        if path.stat().st_size != expected["bytes"] or sha256(path) != expected["sha256"]:
            raise ValueError(f"original build input differs: {name}")
    print(f"Verified {len(files)} original build inputs.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=HERE, help="Git checkout containing the pinned commit")
    parser.add_argument("--zephyr-source", type=Path, required=True)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new directory outside the source and tools")
    args = parser.parse_args()

    lock = json.loads((HERE / "source-lock.json").read_text(encoding="utf-8"))
    original = json.loads((HERE / "firmware.json").read_text(encoding="utf-8"))
    repo = args.repository.resolve(strict=True)
    zephyr = args.zephyr_source.resolve(strict=True)
    tools = args.tools.resolve(strict=True)
    output = args.output.resolve()
    git_root = Path(subprocess.check_output(["git", "-C", str(repo), "rev-parse", "--show-toplevel"], text=True).strip())
    if any(output.is_relative_to(path) for path in (git_root, zephyr, tools)):
        parser.error("--output must be outside the repository, Zephyr source and tools")
    compiler = tools / "aarch64-zephyr-elf/bin/aarch64-zephyr-elf-gcc"
    if sha256(compiler) != lock["compiler_sha256"]:
        parser.error(f"expected Zephyr SDK {lock['sdk_version']} and {lock['compiler_version']}")
    if subprocess.check_output(["git", "-C", str(zephyr), "rev-parse", "HEAD"], text=True).strip() != lock["zephyr_commit"]:
        parser.error(f"expected Zephyr source at {lock['zephyr_commit']}")

    output.mkdir()
    source = output / "source"
    restore_sources(repo, source, lock)
    arm = output / "arm"
    # The diagnostics module embeds __FILE__ in zephyr.bin.
    original_root = lock["original_build_root"]
    env = dict(os.environ, CFLAGS=shlex.quote(f"-fmacro-prefix-map={arm}={original_root}"))
    subprocess.run(
        [sys.executable, str(source / BUILDER), "--app", lock["app"], "--profile", lock["profile"],
         "--vehicle-profile", lock["vehicle_profile"], "--zephyr-source", str(zephyr),
         "--tools", str(tools), "--output", str(arm), "--execute"],
        check=True, env=env,
    )
    receipt = json.loads((arm / "BUILD_RECEIPT.json").read_text(encoding="utf-8"))
    for field in ("source_sha256", "vehicle_profile"):
        if receipt[field] != lock[field]:
            raise ValueError(f"rebuilt firmware differs in {field}: {receipt[field]}")
    config = (arm / "firmware/zephyr.config").read_text(encoding="utf-8")
    settings = "\n".join(line for line in config.splitlines() if line.startswith(("CONFIG_", "# CONFIG_"))) + "\n"
    if hashlib.sha256(settings.encode()).hexdigest() != lock["kconfig_settings_sha256"]:
        raise ValueError("rebuilt Kconfig settings differ from the original")

    release = output / "release"
    subprocess.run(
        [sys.executable, str(source / PACKAGER), "--build-root", str(arm),
         "--output", str(release), "--version", original["version"]],
        check=True,
    )
    verify_binary(release, original)


if __name__ == "__main__":
    main()
