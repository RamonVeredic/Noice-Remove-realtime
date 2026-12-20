# Noice Remove realtime

Panel GTK untuk mengatur noise suppression RNNoise pada mikrofon PipeWire di Ubuntu, termasuk input mikrofon aplikasi Android di Waydroid.

## Instalasi di Ubuntu baru

Memerlukan Ubuntu x86_64 dengan PipeWire, WirePlumber, Python 3, PyGObject, GTK 4.8 atau lebih baru, serta sesi desktop pengguna. Konfigurasi ini digunakan pada Ubuntu 26.04 dengan Waydroid Android 13.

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

Installer mengunduh RNNoise LADSPA v1.22 dari rilis resmi dan memvalidasi checksum SHA-256. Internet hanya diperlukan untuk pengunduhan awal. Pemrosesan suara berjalan offline.

## Penggunaan

1. Buka **Mic remove noice** dari menu aplikasi Ubuntu.
2. Atur gain mikrofon, kekuatan filter noise, deteksi suara, dan waktu tahan.
3. Klik **Mulai** untuk mulai menggunakan mikrofon RNNoise.
4. Klik **Terapkan** untuk menyimpan perubahan.
5. Klik **Berhenti** setelah selesai. Mikrofon fisik kembali menjadi input default dan filter berhenti.

Kekuatan filter noise 0% meneruskan suara tanpa penyaringan, sedangkan 100% menggunakan hasil RNNoise sepenuhnya.

Filter tidak diaktifkan otomatis saat login. Menyimpan pengaturan saat filter berhenti juga tidak menjalankan prosesnya.

Konfigurasi tersimpan dari Ubuntu lama: VAD 25%, kekuatan filter noise 72%, waktu tahan 200 ms. Gain fisik terakhir 28%; sesuaikan gain dengan perangkat mikrofon di Ubuntu baru untuk menghindari clipping.

## Lokasi instalasi

| Komponen | Lokasi |
|---|---|
| GUI | `~/.local/bin/noice-remove-realtime` |
| Plugin RNNoise | `~/.local/lib/ladspa/librnnoise_ladspa.so` |
| Konfigurasi | `~/.config/pipewire/filter-chain.conf.d/90-noice-remove-realtime.conf` |
| Unit layanan | `~/.config/systemd/user/noice-remove-realtime.service` |
| Menu aplikasi | `~/.local/share/applications/local.noiceremove.MicRemoveNoice.desktop` |

Menjalankan installer kembali mempertahankan konfigurasi filter yang sudah tersimpan dan menonaktifkan autostart filter.

## Dependensi upstream

- [noise-suppression-for-voice v1.22](https://github.com/werman/noise-suppression-for-voice/releases/tag/v1.22) menyediakan plugin RNNoise LADSPA.
- [PipeWire](https://pipewire.org/) menyediakan pemrosesan dan routing audio lokal.
