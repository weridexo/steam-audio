"""Stages Intel IPP's static libraries where Steam Audio's FindIPP.cmake looks for them: <deps>/include/ipp.h and
<deps>/lib/<bin subdir>/ (ippcore, ippvm, ipps). The packages are Intel's own on PyPI (ipp-static, ipp-include), for the
platform this runs on; their versions are printed so a build says which IPP it carries.

    python stage_ipp.py core/deps/ipp windows-x64
"""
import os
import shutil
import subprocess
import sys
import tempfile

deps, subdir = sys.argv[1], sys.argv[2]
work = tempfile.mkdtemp()
subprocess.check_call([sys.executable, "-m", "pip", "install", "--no-deps", "--target", work, "ipp-static", "ipp-include"])
for line in subprocess.check_output([sys.executable, "-m", "pip", "list", "--path", work], text=True).splitlines():
    if line.lower().startswith("ipp"):
        print("installed:", line)

wanted = {
    "windows-x64": ["ippcoremt.lib", "ippvmmt.lib", "ippsmt.lib"],
    "linux-x64": ["libippcore.a", "libippvm.a", "libipps.a"],
    "osx": ["libippcore.a", "libippvm.a", "libipps.a"],
}[subdir]

found = {}
include = None
for root, _, files in os.walk(work):
    for name in files:
        if name in wanted and name not in found:
            found[name] = os.path.join(root, name)
        if name == "ipp.h" and os.path.exists(os.path.join(root, "ippversion.h")):
            include = root

missing = [name for name in wanted if name not in found]
if include is None or missing:
    sys.exit(f"IPP not complete in the packages: include {include}, missing {missing}")

shutil.copytree(include, os.path.join(deps, "include"), dirs_exist_ok=True)
os.makedirs(os.path.join(deps, "lib", subdir), exist_ok=True)
for name, path in found.items():
    shutil.copy(path, os.path.join(deps, "lib", subdir, name))
    print("staged", name, "from", path)
print("headers from", include)
