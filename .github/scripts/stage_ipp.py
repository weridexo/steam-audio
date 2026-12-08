"""Stages Intel IPP's static libraries where Steam Audio's FindIPP.cmake looks for them: <deps>/include/ipp.h and
<deps>/lib/<bin subdir>/ (ippcore, ippvm, ipps).

The files come from Intel's own wheels on PyPI (ipp-static, ipp-include), one pinned version for every platform. Each
wheel is downloaded, checked against the SHA-256 PyPI publishes for it, and unpacked here — a wheel is a zip, and pip's
--target places a wheel's data files differently per platform (Windows found them, Linux did not).

    python stage_ipp.py core/deps/ipp windows-x64
"""
import hashlib
import io
import json
import os
import shutil
import sys
import urllib.request
import zipfile

VERSION = "2026.1.1"

deps, subdir = sys.argv[1], sys.argv[2]
platform_tag = {"windows-x64": "win_amd64", "linux-x64": "manylinux", "osx": "macosx"}[subdir]
wanted = {
    "windows-x64": ["ippcoremt.lib", "ippvmmt.lib", "ippsmt.lib"],
    "linux-x64": ["libippcore.a", "libippvm.a", "libipps.a"],
    "osx": ["libippcore.a", "libippvm.a", "libipps.a"],
}[subdir]


def wheel(package):
    """The package's wheel for this platform (or its one platform-independent wheel), verified."""
    with urllib.request.urlopen(f"https://pypi.org/pypi/{package}/{VERSION}/json") as response:
        files = json.load(response)["urls"]
    matches = [f for f in files if f["filename"].endswith(".whl") and platform_tag in f["filename"]] \
        or [f for f in files if f["filename"].endswith("-none-any.whl")]
    if not matches:
        sys.exit(f"{package} {VERSION} has no wheel for {platform_tag}: {[f['filename'] for f in files]}")
    chosen = matches[0]
    data = urllib.request.urlopen(chosen["url"]).read()
    if hashlib.sha256(data).hexdigest() != chosen["digests"]["sha256"]:
        sys.exit(f"{chosen['filename']}: SHA-256 does not match PyPI's")
    print("wheel", chosen["filename"], "sha256", chosen["digests"]["sha256"])
    return zipfile.ZipFile(io.BytesIO(data))


libraries = os.path.join(deps, "lib", subdir)
include = os.path.join(deps, "include")
os.makedirs(libraries, exist_ok=True)
os.makedirs(include, exist_ok=True)

static = wheel("ipp-static")
for name in static.namelist():
    if os.path.basename(name) in wanted:
        with static.open(name) as source, open(os.path.join(libraries, os.path.basename(name)), "wb") as target:
            shutil.copyfileobj(source, target)
        print("staged", os.path.basename(name), "from", name)

headers = wheel("ipp-include")
for name in headers.namelist():
    # The headers sit under .../include/ipp/ (ipp.h, ippversion.h and the rest); flattened into <deps>/include.
    marker = "/include/ipp/"
    if marker in name and not name.endswith("/"):
        relative = name.split(marker, 1)[1]
        os.makedirs(os.path.dirname(os.path.join(include, relative)), exist_ok=True)
        with headers.open(name) as source, open(os.path.join(include, relative), "wb") as target:
            shutil.copyfileobj(source, target)

missing = [name for name in wanted if not os.path.exists(os.path.join(libraries, name))]
if missing or not os.path.exists(os.path.join(include, "ipp.h")):
    sys.exit(f"IPP not complete: missing {missing}, ipp.h {'present' if os.path.exists(os.path.join(include, 'ipp.h')) else 'absent'}")
print("IPP", VERSION, "staged for", subdir)
