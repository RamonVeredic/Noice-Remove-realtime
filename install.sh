#!/bin/bash
set -euo pipefail

repository="RamonVeredic/Noice-Remove-realtime"
branch="master"
package="noice-remove-realtime_1.0.0_amd64.deb"
checksum="SHA256SUMS"

if [[ "$(dpkg --print-architecture)" != "amd64" ]]; then
    echo "Paket ini membutuhkan Debian atau Ubuntu x86_64." >&2
    exit 1
fi

script_dir="$(cd -- "$(dirname -- "$0")" && pwd)"
temp_dir="$(mktemp -d)"
cleanup() {
    [[ ! -e "$temp_dir/$package" ]] || rm -- "$temp_dir/$package"
    [[ ! -e "$temp_dir/$checksum" ]] || rm -- "$temp_dir/$checksum"
    rmdir -- "$temp_dir"
}
trap cleanup EXIT
chmod 755 "$temp_dir"

if [[ -f "$script_dir/dist/$package" && -f "$script_dir/dist/$checksum" ]]; then
    cp "$script_dir/dist/$package" "$script_dir/dist/$checksum" "$temp_dir/"
else
    for file in "$package" "$checksum"; do
        if ! curl -fLsS "https://raw.githubusercontent.com/$repository/$branch/dist/$file" -o "$temp_dir/$file"; then
            if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
                gh api -H "Accept: application/vnd.github.raw+json" \
                    "repos/$repository/contents/dist/$file?ref=$branch" > "$temp_dir/$file"
            else
                echo "Unduhan gagal. Periksa koneksi dan akses repository." >&2
                exit 1
            fi
        fi
    done
fi

(
    cd "$temp_dir"
    sha256sum --check --strict "$checksum"
)

if [[ "${1:-}" == "--check" ]]; then
    dpkg-deb --info "$temp_dir/$package"
    exit 0
fi

echo "Memasang Mic remove noice..."
if [[ "$(id -u)" == "0" ]]; then
    apt-get install -y "$temp_dir/$package"
else
    sudo apt-get install -y "$temp_dir/$package"
fi
echo "Selesai. Buka Mic remove noice dari menu aplikasi."
