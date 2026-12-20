#!/usr/bin/python3
"""Install Mic remove noice for the current Ubuntu user."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile

PROJECT = Path(__file__).resolve().parent
HOME_DIR = Path.home()
RELEASE_URL = "https://github.com/werman/noise-suppression-for-voice/releases/download/v1.22/linux-rnnoise.zip"
ARCHIVE_SHA256 = "df97df45a4ce81709ec20db75d3f771e4fcad33c5b863d1c29a87e9a49f186aa"
PLUGIN_SHA256 = "240234d4f3e0a3a5b34be93cac1215248e9446c3b799e6bfa29f9328fd5a90e4"
PLUGIN_MEMBER = "linux-rnnoise/ladspa/librnnoise_ladspa.so"
SERVICE = "noice-remove-realtime.service"


def run(*args, **kwargs):
    return subprocess.run(args, text=True, check=True, timeout=15, **kwargs)


def check_dependencies():
    if platform.machine() != "x86_64":
        raise RuntimeError("Installer ini menggunakan plugin RNNoise Linux x86_64.")
    if os.getuid() == 0:
        raise RuntimeError("Jalankan sebagai pengguna biasa, tanpa sudo.")
    for command in ("pipewire", "pw-dump", "wpctl", "systemctl"):
        if shutil.which(command) is None:
            raise RuntimeError(f"Perintah {command} tidak ditemukan.")
    run(
        "/usr/bin/python3", "-c",
        "import gi; gi.require_version('Gtk', '4.0'); "
        "from gi.repository import Gtk; assert Gtk.get_minor_version() >= 8",
        capture_output=True,
    )
    run("systemctl", "--user", "is-active", "pipewire.service", capture_output=True)


def microphone_sources():
    nodes = json.loads(run("pw-dump", capture_output=True).stdout)
    sources = {}
    for node in nodes:
        if node.get("type") != "PipeWire:Interface:Node":
            continue
        props = node.get("info", {}).get("props", {})
        if props.get("media.class") != "Audio/Source":
            continue
        if props.get("node.virtual") in (True, "true"):
            continue
        name = props.get("node.name", "")
        if name and (props.get("device.api") in ("alsa", "bluez5") or name.startswith(("alsa_input.", "bluez_input."))):
            sources[name] = props.get("node.description", name)
    return sources


def choose_microphone(requested):
    sources = microphone_sources()
    if requested:
        if requested not in sources:
            raise RuntimeError(f"Mikrofon tidak ditemukan: {requested}")
        return requested
    try:
        default = run("wpctl", "inspect", "@DEFAULT_AUDIO_SOURCE@", capture_output=True).stdout
        match = re.search(r'node\.name\s*=\s*"([^"]+)"', default)
        if match and match.group(1) in sources:
            return match.group(1)
    except subprocess.CalledProcessError:
        pass
    if len(sources) == 1:
        return next(iter(sources))
    listing = "\n".join(f"  {name} ({label})" for name, label in sources.items())
    raise RuntimeError(
        "Pilih mikrofon menggunakan --source NAMA_NODE. Mikrofon tersedia:\n"
        + (listing or "  Tidak ada mikrofon fisik yang terdeteksi.")
    )


def verified_plugin(destination):
    if destination.is_file():
        existing = destination.read_bytes()
        if hashlib.sha256(existing).hexdigest() == PLUGIN_SHA256:
            return existing
    packages = sorted(PROJECT.glob("dist/noice-remove-realtime_*_amd64.deb"))
    if packages and shutil.which("dpkg-deb"):
        archive = subprocess.check_output(
            ["dpkg-deb", "--fsys-tarfile", str(packages[-1])], timeout=30
        )
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as package:
            member = package.extractfile("./usr/lib/noice-remove-realtime/ladspa/librnnoise_ladspa.so")
            if member is None:
                raise RuntimeError("Plugin RNNoise tidak ditemukan dalam paket.")
            binary = member.read()
        if hashlib.sha256(binary).hexdigest() != PLUGIN_SHA256:
            raise RuntimeError("Checksum plugin RNNoise dalam paket tidak cocok.")
        return binary
    print("Mengunduh RNNoise v1.22 dari GitHub resmi...")
    with urllib.request.urlopen(RELEASE_URL, timeout=60) as response:
        archive = response.read()
    if hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise RuntimeError("Checksum arsip RNNoise tidak cocok.")
    with zipfile.ZipFile(io.BytesIO(archive)) as package:
        binary = package.read(PLUGIN_MEMBER)
    if hashlib.sha256(binary).hexdigest() != PLUGIN_SHA256:
        raise RuntimeError("Checksum plugin RNNoise tidak cocok.")
    return binary


def write_file(destination, content, mode=0o644):
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    destination.chmod(mode)


def desktop_exec_path(path):
    escaped = str(path).replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%")
    return f'"{escaped}"'


def install(source):
    check_dependencies()
    config = HOME_DIR / ".config/pipewire/noice-remove-realtime.conf"
    if config.exists() and source is None:
        current = config.read_text()
        match = re.search(r'target\.object\s*=\s*"([^"]+)"', current)
        if match and match.group(1) in microphone_sources():
            source = match.group(1)
    source = choose_microphone(source)
    plugin = HOME_DIR / ".local/lib/ladspa/librnnoise_ladspa.so"
    executable = HOME_DIR / ".local/bin/noice-remove-realtime"
    service = HOME_DIR / ".config/systemd/user" / SERVICE
    desktop = HOME_DIR / ".local/share/applications/local.noiceremove.MicRemoveNoice.desktop"

    binary = verified_plugin(plugin)
    if config.exists():
        text = config.read_text()
        text, count = re.subn(r'(target\.object\s*=\s*")[^"]+(")', lambda m: m.group(1) + source + m.group(2), text)
        if count != 1:
            raise RuntimeError("Konfigurasi lama tidak memiliki target mikrofon yang valid.")
    else:
        text = (PROJECT / "noice-remove-realtime.conf").read_text().replace("@MIC_SOURCE@", source)

    write_file(plugin, binary)
    write_file(executable, (PROJECT / "noice-remove-realtime").read_bytes(), 0o755)
    write_file(config, text.encode())
    write_file(service, (PROJECT / SERVICE).read_bytes())
    launcher = (PROJECT / "local.noiceremove.MicRemoveNoice.desktop").read_text()
    write_file(desktop, launcher.replace("@EXECUTABLE@", desktop_exec_path(executable)).encode())

    run("systemctl", "--user", "daemon-reload")
    run("systemctl", "--user", "disable", "--now", SERVICE)
    print(f"Mikrofon: {source}")
    print("Selesai. Buka Mic remove noice dari menu aplikasi.")
    print("Tekan Mulai saat ingin menggunakan RNNoise. Filter tidak otomatis aktif.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", help="Nama node mikrofon PipeWire, jika ingin memilih manual.")
    args = parser.parse_args()
    try:
        install(args.source)
    except (OSError, RuntimeError, subprocess.SubprocessError, ValueError) as error:
        print(f"Instalasi gagal: {error}", file=sys.stderr)
        sys.exit(1)
