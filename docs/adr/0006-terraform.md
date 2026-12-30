# ADR 0006: Infrastructure as Code dengan Terraform untuk Lab M07

- Status: Diterima
- Tanggal: 2026-12-30
- Konteks: Provisioning VM secara manual di portal sulit diulang dan rawan salah konfigurasi.
- Keputusan: Menggunakan Terraform (`azurerm`) di Azure Cloud Shell untuk membuat dan menghancurkan resource group lab terpisah (`rg-m07-lab`), sementara VM produksi (`cc-m03` / `VPSasti`) tidak disentuh oleh Terraform.
- Konsekuensi: Infrastruktur lab bisa dibuat ulang dan dihapus secara terkendali, tetapi konfigurasi/data aplikasi produksi belum otomatis dan file state Terraform harus dijaga agar tidak masuk ke Git.
