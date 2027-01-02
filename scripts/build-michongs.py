"""Build the two OpenWrt eBPF packages from verified MiChongs release assets."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile

REPO = "MiChongs/sing-box"
TARGETS = {"aarch64_generic": "arm64-musl", "x86_64": "amd64"}
TAG = re.compile(r"v(\d+\.\d+\.\d+)(?:-(alpha|beta|rc)\.(\d+))?-xiaobaf14g\.(\d+)")


def apk_version(tag):
    match = TAG.fullmatch(tag)
    if not match:
        raise ValueError(f"Unsupported MiChongs tag: {tag}")
    base, stage, number, revision = match.groups()
    suffix = f"_{stage}{number}" if stage else ""
    return f"{base}{suffix}_p{revision}-r1"


def release_key(release):
    base, stage, number, revision = TAG.fullmatch(release["tag_name"]).groups()
    return (*map(int, base.split(".")), ("alpha", "beta", "rc", None).index(stage),
            int(number or 0), int(revision))


def binary_name(tag, arch):
    return f"sing-box-{tag[1:]}-linux-{TARGETS[arch]}-ebpf"


def select_release(releases):
    candidates = []
    for release in releases:
        tag = release["tag_name"]
        if release["draft"] or not TAG.fullmatch(tag):
            continue
        names = {item["name"] for item in release["assets"]}
        if "SHA256SUMS" in names and all(
            binary_name(tag, a) + ".tar.gz" in names for a in TARGETS
        ):
            candidates.append(release)
    if not candidates:
        raise ValueError("No complete MiChongs eBPF release found")
    return max(candidates, key=release_key)


def download(url, path, api=False):
    args = ["curl", "-fsSL", "--retry", "4", "--max-time", "300", "--proto", "=https"]
    if api and os.getenv("GH_TOKEN"):
        args += ["-H", "Authorization: Bearer " + os.environ["GH_TOKEN"]]
    subprocess.run([*args, "-o", path, url], check=True)


def fetch(release, name, directory):
    asset = next(a for a in release["assets"] if a["name"] == name)
    url = f"https://github.com/{REPO}/releases/download/{release['tag_name']}/{name}"
    path = directory / name
    try:
        download(url, path)
    except subprocess.CalledProcessError:
        download("https://gh-proxy.org/" + url, path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if "sha256:" + digest != asset["digest"]:
        raise ValueError(f"GitHub digest mismatch: {name}")
    return path


def package(apk, arch, tag, archive, sums, output):
    version = apk_version(tag)
    name = binary_name(tag, arch)
    with archive.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if f"{digest}  {name}.tar.gz" not in sums.read_text().splitlines():
        raise ValueError(f"SHA256SUMS mismatch: {name}")
    root = archive.parent / "root"
    exe = root / "usr/bin/sing-box"
    exe.parent.mkdir(parents=True)
    with tarfile.open(archive, "r:gz") as tar:
        member = tar.getmember(name)
        if not member.isfile():
            raise ValueError("Expected a regular sing-box binary")
        with tar.extractfile(member) as src, exe.open("wb") as dst:
            shutil.copyfileobj(src, dst)
    exe.chmod(0o755)
    # Keep package contents stable across daily rebuilds of the same release.
    for path in (exe, exe.parent, exe.parent.parent, root):
        os.utime(path, (member.mtime, member.mtime))
    output.mkdir(parents=True, exist_ok=True)
    dest = output / f"sing-box_{version}_openwrt_{arch}.apk"
    # Match the dependencies in SagerNet/sing-box's .github/build_openwrt_apk.sh.
    command = [apk, "mkpkg", "--info", "name:sing-box", "--info", f"version:{version}",
                    "--info", f"arch:{arch}", "--info", "license:GPL-3.0-or-later",
                    "--info", f"url:https://github.com/{REPO}",
                    "--info", f"description:MiChongs sing-box {tag} (Smart, eBPF)",
                    "--info", "depends:ca-bundle kmod-inet-diag kmod-tun firewall4 kmod-nft-queue",
                    "--files", root, "--output", dest]
    # The static OpenWrt host tool may bypass fakeroot's LD_PRELOAD hooks.
    # Keep downloads, archive parsing and apk itself unprivileged.
    if os.environ.get("GITHUB_ACTIONS") == "true":
        paths = [root, root / "usr", exe.parent, exe]
        try:
            subprocess.run(["sudo", "-n", "chown", "0:0", *paths], check=True)
            subprocess.run(command, check=True)
        finally:
            owner = f"{os.getuid()}:{os.getgid()}"
            subprocess.run(["sudo", "-n", "chown", owner, *paths], check=True)
        metadata = subprocess.check_output([apk, "adbdump", dest], text=True)
        print(metadata, flush=True)
        for field in ("user", "group"):
            owners = re.findall(rf"^ +{field}: (.+)$", metadata, re.MULTILINE)
            if not owners or any(value != "root" for value in owners):
                raise ValueError(f"Unexpected APK {field}: {owners}")
    else:
        subprocess.run(command, check=True)
    print(f"{tag} -> {dest}", flush=True)


def main():
    arch = os.environ["ARCH"]
    requested = os.getenv("SING_BOX_VERSION", "")
    endpoint = "?per_page=30"
    if requested:
        apk_version("v" + requested)
        endpoint = "/tags/v" + requested
    with tempfile.TemporaryDirectory() as tmp:
        directory = Path(tmp)
        metadata = directory / "release.json"
        download(f"https://api.github.com/repos/{REPO}/releases{endpoint}", metadata, api=True)
        data = json.loads(metadata.read_text())
        release = select_release([data] if requested else data)
        tag = release["tag_name"]
        sums = fetch(release, "SHA256SUMS", directory)
        archive = fetch(release, binary_name(tag, arch) + ".tar.gz", directory)
        package(os.environ["APK_TOOL"], arch, tag, archive, sums, Path(os.environ["OUT_DIR"]))


if __name__ == "__main__":
    main()
