# Audit Checkpoint UTS (M08) — Study Assistant

- Mahasiswa: Asti Lestari (25832071002)
- Mata Kuliah: Cloud Computing (PTI 2802)
- Stack Aktif Produksi: Python/Flask, Gunicorn, systemd (`cc-m03`), Caddy, SQLite (`https://25832071002.5opsi.id/`)

## 1. Lembar Audit

| Milestone | Yang dibuktikan | Cara cek | Status | Bukti |
|---|---|---|---|---|
| M03 | repo, ADR, deploy pertama | `git log --oneline`, layanan `cc-m03` | SEBAGIAN | Repo & deploy aktif di VM |
| M04 | DNS dan HTTPS | `curl -Is https://25832071002.5opsi.id/health` | LULUS | HTTP/2 200 via Caddy |
| M05 | data persisten, backup, restore | SQLite & alur materi/latihan | SEBAGIAN | Data tersimpan di SQLite; skrip restore terpisah perlu dicek |
| M06 | UI & rilis aplikasi | Tampilan Dashboard, Materials, Practice, Progress | LULUS | UI redesigned & aktif di produksi |
| M07 | provision dan teardown | `plan.txt`, `apply.txt`, `destroy.txt` | LULUS | `rg-m07-lab` dibuat, diuji, lalu dihapus (`false`) |
| Security | port dan password | Uji Incognito & auth | BELUM | Belum ada login/Basic Auth di aplikasi |
| Secret | tidak ada di Git | Cek `.gitignore` & riwayat commit | SEBAGIAN | `.tfstate`/`.tfplan` diabaikan; audit penuh riwayat perlu dijalankan |

## 2. Risiko dan Backlog Perbaikan

| Risiko | Dampak | Tindakan | Target |
|---|---|---|---|
| RAM / resource VM terbatas | Web melambat atau mati | Pantau `free -h`, swap, dan log `cc-m03` | M11 |
| Satu VM saja | Layanan turun jika VM bermasalah | Backup off-server & uji restore berkala | M12 |
| Belum ada login per pengguna | Data bisa diubah siapa saja yang mengakses URL | Tambah Basic Auth / autentikasi | M10 |
| Deploy masih manual | Rawan salah langkah | Otomatisasi CI/CD | M09 |
| Kredit Azure habis | Server berhenti | Pantau Cost Management & hapus lab segera | M13 |

## 3. Ringkasan Demo (sekitar 8 menit)

1. Masalah dan pengguna (1 menit).
2. Arsitektur: browser -> HTTPS/Caddy -> Gunicorn/Flask -> SQLite (1 menit).
3. Demo web: tambah/cari materi, kerjakan latihan, lihat progress (2 menit).
4. Cek `systemctl is-active cc-m03 caddy` dan `/health` (1 menit).
5. Restart layanan & buktikan data SQLite tetap ada (1 menit).
6. Tunjukkan `infra/main.tf`, `plan.txt`, `apply.txt`, dan `destroy.txt` (1 menit).
7. Risiko keamanan/operasional dan rencana perbaikan (1 menit).
