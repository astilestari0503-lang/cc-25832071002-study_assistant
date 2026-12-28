# Evidence M05 (PTI 2802)

- Endpoint: `https://25832071002.5opsi.id` (`/health` 200, `/ready` 200, `/api/tasks` 200, `count=1`)
- Database aktif: `/var/lib/cc-m03/app.sqlite3` (`0600`)
- Artefak backup: `/var/backups/cc-m03/m05-20261228T082445Z.sqlite3` (`8192` bytes, `0600`)
- Integritas: `integrity=ok`, `tasks=1`
- SHA-256: `1423d3a5f39fb2d9d646fec453f17ba491f1c724e9199ab6afc75865fb19fd19`
- Restore drill: `data_cli list` pada direktori sementara berhasil dan dibersihkan
- Salinan off-server Windows: `C:\Users\Asti Lestari\Cloud-M05-Backups\m05-20261228T082445Z.sqlite3` (SHA-256 cocok)
- Resource snapshot: RAM available `491Mi/887Mi`, disk `/` `16%`, journal `26.1M`
