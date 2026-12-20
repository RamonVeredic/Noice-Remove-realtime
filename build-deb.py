#!/usr/bin/python3
"""Build the installable Mic remove noice Debian package."""

import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile

from install import verified_plugin

PROJECT = Path(__file__).resolve().parent
PACKAGE = "noice-remove-realtime"
VERSION = "1.0.0"
ARCH = "amd64"
OUTPUT = PROJECT / "dist" / f"{PACKAGE}_{VERSION}_{ARCH}.deb"


def add_file(root, target, content, mode=0o644):
    path = root / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    path.chmod(mode)


def build():
    if not shutil.which("dpkg-deb"):
        raise RuntimeError("dpkg-deb harus tersedia untuk membangun paket.")
    plugin = verified_plugin(Path.home() / ".local/lib/ladspa/librnnoise_ladspa.so")
    license_text = (PROJECT / "LICENSE.RNNoise").read_bytes()
    if b"GNU GENERAL PUBLIC LICENSE" not in license_text:
        raise RuntimeError("Lisensi RNNoise tidak valid.")

    with tempfile.TemporaryDirectory(prefix=f"{PACKAGE}-deb-") as temp:
        root = Path(temp)
        control = f"""Package: {PACKAGE}
Version: {VERSION}
Architecture: {ARCH}
Section: sound
Priority: optional
Maintainer: Noice Remove realtime <maintainer@localhost>
Depends: python3, python3-gi, gir1.2-gtk-4.0 (>= 4.8), pipewire (>= 0.3.45), pipewire-bin, pipewire-pulse, wireplumber, systemd, libc6 (>= 2.32), libstdc++6, libatomic1
Description: Mic remove noice - real-time microphone noise reduction
 GTK application for local RNNoise microphone filtering through PipeWire.
 Start and stop filtering manually and adjust noise reduction strength.
"""
        add_file(root, "DEBIAN/control", control.encode())
        add_file(root, f"usr/bin/{PACKAGE}", (PROJECT / PACKAGE).read_bytes(), 0o755)
        add_file(root, f"usr/lib/{PACKAGE}/ladspa/librnnoise_ladspa.so", plugin)

        service = (PROJECT / f"{PACKAGE}.service").read_text().replace(
            "%h/.local/lib/ladspa", f"/usr/lib/{PACKAGE}/ladspa"
        )
        add_file(root, f"usr/lib/systemd/user/{PACKAGE}.service", service.encode())

        config = "noice-remove-realtime.conf"
        add_file(root, f"usr/share/{PACKAGE}/{config}", (PROJECT / config).read_bytes())
        launcher = "local.noiceremove.MicRemoveNoice.desktop"
        desktop = (PROJECT / launcher).read_text().replace("@EXECUTABLE@", f"/usr/bin/{PACKAGE}")
        add_file(root, f"usr/share/applications/{launcher}", desktop.encode())

        docs = f"usr/share/doc/{PACKAGE}"
        add_file(root, f"{docs}/README.md", (PROJECT / "README.md").read_bytes())
        add_file(root, f"{docs}/LICENSE.RNNoise", license_text)
        copyright_text = """Upstream binary: noise-suppression-for-voice v1.22
License: GPL-3.0
License file: LICENSE.RNNoise
Corresponding upstream source:
 https://github.com/werman/noise-suppression-for-voice/tree/v1.22
 https://github.com/werman/noise-suppression-for-voice/releases/tag/v1.22
The bundled LADSPA plugin is copied unmodified from the upstream Linux release.
To obtain the source including submodules:
 git clone --branch v1.22 --recurse-submodules https://github.com/werman/noise-suppression-for-voice.git
"""
        add_file(root, f"{docs}/copyright", copyright_text.encode())

        root.chmod(0o755)
        for directory in root.rglob("*"):
            if directory.is_dir():
                directory.chmod(0o755)
        OUTPUT.parent.mkdir(exist_ok=True)
        subprocess.run(["dpkg-deb", "--root-owner-group", "--build", str(root), str(OUTPUT)], check=True)
        checksum = hashlib.sha256(OUTPUT.read_bytes()).hexdigest()
        (OUTPUT.parent / "SHA256SUMS").write_text(f"{checksum}  {OUTPUT.name}\n")
        print(OUTPUT)


if __name__ == "__main__":
    build()
