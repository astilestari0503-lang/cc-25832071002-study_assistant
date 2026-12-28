# ADR-0002: Penyimpanan SQLite Lokal, Keamanan systemd, dan Backup Online M05

- Status: Accepted
- Tanggal: 2026-12-28
- Endpoint: https://25832071002.5opsi.id

## Keputusan
1. Mempertahankan SQLite lokal di `/var/lib/cc-m03/app.sqlite3` (izin `0600`) untuk M05; Laboratorium B (Managed PostgreSQL) tidak dijalankan.
2. Menjalankan layanan Flask/Gunicorn melalui `systemd` (`cc-m03.service`) di balik Caddy reverse proxy.
3. Melakukan backup konsisten via SQLite Backup API ke `/var/backups/cc-m03/m05-20261228T082445Z.sqlite3` (`0600`), memverifikasi `PRAGMA integrity_check` dan SHA-256, menguji *restore drill* di direktori sementara, serta menyalin artefak ke Windows.

## Konsekuensi
- Jejak memori tetap ringan (`cc-m03` ~47.1M, `caddy` ~57.1M) tanpa dependensi database eksternal.
- Integritas dan pemulihan data terverifikasi secara lokal maupun off-server.
