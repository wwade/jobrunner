#!/usr/bin/env python3

import argparse
from dataclasses import dataclass
import os
import os.path
from shlex import quote
import subprocess
import sys
from typing import Iterable, List, Tuple


@dataclass(frozen=True)
class VerInfo:
    version: str


VERSIONS = (
    VerInfo("3.9"),
    VerInfo("3.10"),
    VerInfo("3.11"),
    VerInfo("3.12"),
)


class TestError(RuntimeError):
    pass


def runDocker(version: VerInfo, cmd: List[str]):
    cmdStr = " ".join(map(quote, cmd))
    print("+", cmdStr)
    try:
        subprocess.check_call(cmd)
    except subprocess.CalledProcessError as er:
        raise TestError(
            f"trial failed for version {version.version}; command: \n{cmdStr}"
        ) from er


def mountsForContainer(version: VerInfo) -> List[Tuple[str, str]]:
    baseDir = os.path.join(os.getcwd(), f"docker-{version.version}")
    homeDir = os.path.join(baseDir, "home/me")
    cacheDir = os.path.join(homeDir, ".cache")
    localDir = os.path.join(homeDir, ".local")
    for dirName in (cacheDir, localDir):
        if not os.path.isdir(dirName):
            os.makedirs(dirName)
    mounts = [
        (os.getcwd(), "/src"),
        (homeDir, "/home/me"),
        (cacheDir, "/home/me/.cache"),
    ]
    return mounts


def execVersion(version: VerInfo, cmd: Iterable[str]):
    mounts = mountsForContainer(version)
    envs = [
        ("HOME", "/home/me"),
        ("_NEW_UID", str(os.getuid())),
    ]
    if os.getenv("UV_DEFAULT_INDEX"):
        envs.append(("UV_DEFAULT_INDEX", os.environ["UV_DEFAULT_INDEX"]))

    dockerCmd = ["docker", "run", "--rm"]
    if cmd:
        dockerCmd += ["-i", "-t"]
    for mount in mounts:
        dockerCmd += ["-v", ":".join(mount)]
    for env in envs:
        dockerCmd += ["-e", "{}={}".format(*env)]
    dockerCmd += [f"python:{version.version}"]
    dockerCmd += cmd if cmd else ["/src/test-docker-helper.sh"]
    runDocker(version, dockerCmd)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--versions",
        metavar="VERSION",
        choices=sorted([v.version for v in VERSIONS]),
        nargs="*",
        help="specify version(s) to test, select from %(choices)s. Default is all.",
    )
    ap.add_argument("cmd", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = args.cmd
    if cmd and cmd[0].strip() == "--":
        cmd.pop(0)
    versions: Iterable[VerInfo]

    if args.versions:
        versions = tuple(v for v in VERSIONS if v.version in args.versions)
    else:
        versions = VERSIONS

    print(versions)

    for version in versions:
        execVersion(version, cmd)


if __name__ == "__main__":
    try:
        main()
    except TestError as error:
        print("Error:", error)
        sys.exit(1)
