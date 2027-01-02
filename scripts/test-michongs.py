"""Check upgrade ordering and dependencies using the feed's apk executable."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import tarfile
import tempfile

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
    "1.15.0_beta7_p4-r0",
    version("v1.15.0-beta.7-xiaobaf14g.4"),
    "1.15.0_beta8-r0",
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

# Exercise mkpkg with a small local payload, without downloading an upstream release.
with tempfile.TemporaryDirectory() as tmp:
    directory = Path(tmp)
    arch = os.environ.get("ARCH", "aarch64_generic")
    tag = "v1.15.0-beta.7-xiaobaf14g.4"
    name = build["binary_name"](tag, arch)
    archive = directory / f"{name}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(__file__, arcname=name)
    sums = directory / "SHA256SUMS"
    sums.write_text(f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n")
    build["package"](apk, arch, tag, archive, sums, directory)
    package = directory / f"sing-box_{version(tag)}_openwrt_{arch}.apk"
    info = json.loads(subprocess.check_output([apk, "adbdump", "--format", "json", package]))["info"]
    expected = ["ca-bundle", "firewall4", "kmod-inet-diag", "kmod-nft-queue", "kmod-tun"]
    if sorted(info.get("depends", [])) != expected:
        raise SystemExit(f"Unexpected APK dependencies: {info.get('depends')}")
