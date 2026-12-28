"""Check version ordering with the same apk executable that produces the feed."""
import os
from pathlib import Path
import runpy
import subprocess

build = runpy.run_path(str(Path(__file__).with_name("build-michongs.py")))
version = build["apk_version"]
apk = os.environ["APK_TOOL"]
versions = [
    version("v1.15.0-alpha.18-xiaobaf14g.1"),
    "1.15.0_beta1-r0",
    "1.15.0_beta4-r0",
    version("v1.15.0-beta.4-xiaobaf14g.1"),
    version("v1.15.0-beta.4-xiaobaf14g.2"),
    version("v1.15.0-beta.4-xiaobaf14g.3"),
    version("v1.15.0-beta.4-xiaobaf14g.10"),
    version("v1.15.0-beta.5-xiaobaf14g.1"),
    version("v1.15.0-beta.10-xiaobaf14g.1"),
    version("v1.15.0-rc.1-xiaobaf14g.1"),
    "1.15.0-r0",
    version("v1.15.0-xiaobaf14g.1"),
    version("v1.15.1-xiaobaf14g.1"),
]
for older, newer in zip(versions, versions[1:]):
    result = subprocess.check_output([apk, "version", "-t", older, newer], text=True).strip()
    print(older, result, newer)
    if result != "<":
        raise SystemExit("Invalid APK upgrade order")
