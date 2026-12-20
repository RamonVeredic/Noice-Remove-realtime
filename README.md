# Noice Remove realtime

Panel GTK untuk mengatur noise suppression RNNoise pada mikrofon PipeWire di Debian atau Ubuntu, termasuk input mikrofon aplikasi Android di Waydroid.

## Instalasi langsung dari GitHub

Untuk Debian atau Ubuntu x86_64, jalankan satu perintah:

```bash
curl -fsSL https://raw.githubusercontent.com/RamonVeredic/Noice-Remove-realtime/master/install.sh | bash
```

Atau clone repository lalu jalankan installer:

```bash
git clone https://github.com/RamonVeredic/Noice-Remove-realtime.git
cd Noice-Remove-realtime
./install.sh
```

Installer memilih paket `.deb` lokal atau mengunduhnya dari GitHub, memeriksa checksum, lalu memanggil APT untuk memasang aplikasi beserta dependensinya.

Jika dependensi PipeWire dan GTK sudah tersedia dan Anda ingin memasang hanya untuk akun pengguna tanpa sudo:

```bash
curl -fsSL https://raw.githubusercontent.com/RamonVeredic/Noice-Remove-realtime/master/install.sh | bash -s -- --user
```

## Instalasi aplikasi (.deb)

Paket aplikasi siap dipasang tersedia di folder `dist/`. Pada Debian atau Ubuntu x86_64, buka paket dengan penginstal aplikasi, atau jalankan:

```bash
sudo apt install ./dist/noice-remove-realtime_1.0.0_amd64.deb
```

Buka **Mic remove noice** dari menu aplikasi. Paket ini sudah membawa plugin RNNoise sehingga tidak perlu mengunduh plugin saat pertama kali dibuka. Pengaturan mikrofon dibuat untuk pengguna saat aplikasi pertama kali dibuka. Filter tetap dalam keadaan berhenti sampai tombol **Mulai** ditekan.

Untuk membuat ulang paket dari source, jalankan `./build-deb.py`.

## Instalasi dari source di Ubuntu baru

Memerlukan Debian 12+ atau Ubuntu 24.04+ x86_64 dengan PipeWire, WirePlumber, Python 3, PyGObject, GTK 4.8 atau lebih baru, serta sesi desktop pengguna. Konfigurasi ini digunakan pada Ubuntu 26.04 dengan Waydroid Android 13.

Jika dependensi belum tersedia, pasang:

```bash
sudo apt install pipewire pipewire-audio wireplumber python3-gi gir1.2-gtk-4.0
```

Clone repository ini lalu jalankan dari direktori repository, sebagai pengguna biasa:

```bash
./install.py
```

Installer memilih mikrofon fisik yang menjadi input default Ubuntu. Jika terdapat beberapa mikrofon dan perlu memilih sendiri, jalankan:

```bash
./install.py --source NAMA_NODE
```

Installer mengambil plugin RNNoise LADSPA v1.22 dari paket yang sudah disertakan, atau mengunduhnya dari rilis resmi jika paket belum tersedia, dan memvalidasi checksum SHA-256. Internet hanya diperlukan untuk pengunduhan awal. Pemrosesan suara berjalan offline.

## Penggunaan

1. Buka **Mic remove noice** dari menu aplikasi Ubuntu.
2. Atur gain mikrofon, kekuatan filter noise, deteksi suara, dan waktu tahan.
3. Klik **Mulai** untuk mulai menggunakan mikrofon RNNoise.
4. Klik **Terapkan** untuk menyimpan perubahan.
5. Klik **Berhenti** setelah selesai. Mikrofon fisik kembali menjadi input default dan filter berhenti.

Kekuatan filter noise 0% meneruskan suara tanpa penyaringan, sedangkan 100% menggunakan hasil RNNoise sepenuhnya.

Filter tidak diaktifkan otomatis saat login. Menyimpan pengaturan saat filter berhenti juga tidak menjalankan prosesnya.

Konfigurasi tersimpan dari Ubuntu lama: VAD 25%, kekuatan filter noise 77%, waktu tahan 200 ms. Gain fisik terakhir 24%; sesuaikan gain dengan perangkat mikrofon di Ubuntu baru untuk menghindari clipping.

## Lokasi instalasi

Paket `.deb` memasang aplikasi di `/usr/bin/noice-remove-realtime`, launcher di `/usr/share/applications/`, plugin di `/usr/lib/noice-remove-realtime/ladspa/`, dan unit pengguna di `/usr/lib/systemd/user/`. Konfigurasi mikrofon dibuat di direktori pengguna saat pertama kali dibuka.

Untuk metode installer source, lokasinya adalah:

| Komponen | Lokasi |
|---|---|
| GUI | `~/.local/bin/noice-remove-realtime` |
| Plugin RNNoise | `~/.local/lib/ladspa/librnnoise_ladspa.so` |
| Konfigurasi | `~/.config/pipewire/noice-remove-realtime.conf` |
| Unit layanan | `~/.config/systemd/user/noice-remove-realtime.service` |
| Menu aplikasi | `~/.local/share/applications/local.noiceremove.MicRemoveNoice.desktop` |

Menjalankan installer kembali mempertahankan konfigurasi filter yang sudah tersimpan dan menonaktifkan autostart filter.

## Dependensi upstream

- [noise-suppression-for-voice v1.22](https://github.com/werman/noise-suppression-for-voice/releases/tag/v1.22) menyediakan plugin RNNoise LADSPA.
- [PipeWire](https://pipewire.org/) menyediakan pemrosesan dan routing audio lokal.

## Lisensi plugin RNNoise

Paket menyertakan plugin LADSPA dari [noise-suppression-for-voice v1.22](https://github.com/werman/noise-suppression-for-voice/tree/v1.22), berlisensi GPL-3.0. Salinan lisensi tersedia di [LICENSE.RNNoise](LICENSE.RNNoise). Source plugin yang sesuai tersedia pada tag v1.22, termasuk submodulnya:

```bash
git clone --branch v1.22 --recurse-submodules https://github.com/werman/noise-suppression-for-voice.git
```
