# Evaluasi Lawan — Bittensor Global Hackathon Track 2 vs Track 3

Tanggal riset: 25 Desember 2026 (WIB). Sumber: halaman publik HackQuest, GitHub, PyPI, dan pengumuman publik. Tidak ada login/submit. Klaim fitur di bawah adalah klaim publik proyek, bukan hasil verifikasi menjalankan kode mereka.

## Vonis singkat

**Pilih Track 2, jangan Track 3 — tetapi hari ini belum ada dasar jujur untuk bilang Ka akan “unggul total”.**

- Track 3 sudah dikuasai proyek multi-subnet maksimalis: 5–10 subnet, router biaya, MCP, receipt, demo live, video, GTM. Masuk sebagai router/cost-tool lain = perang klon. Peluang top-2 realistis hanya sekitar **3–8%** untuk klon router, **8–15%** bahkan untuk aplikasi berbeda yang dieksekusi sangat baik.
- Track 2 juga ramai, terutama klon simulator insentif/Yuma. Namun ada celah nyata yang belum ditempati persis oleh nama-nama yang dievaluasi: **migration/preflight v11** — memindai repo subnet lama, menemukan API v10 yang sudah dihapus, memeriksa kesiapan `btauth/1`, lalu memberi gate CI sebelum deploy.
- Lawan terberat Track 2, **assay**, sangat kuat dan kemungkinan besar favorit juara 1. Jadi target realistis Ka bukan “pasti juara 1”, melainkan merebut **slot ke-2** dari YumaLab/tensortape/subtensor-studio dan proyek lain yang belum terlihat. Dengan eksekusi maksimal dan bukti nyata, peluang top-2 Track 2 diperkirakan **15–25%**; peluang community $100 sekitar **20–35%** bila ada kampanye voting yang sah, lebih rendah tanpa kampanye.
- Syarat Ka “submit hanya kalau unggul total”: **belum terpenuhi hanya dari riset lawan**. Bangun dulu di Track 2, lalu gerbang keputusan sebelum submit: produk Ka harus terbukti lebih berguna/terverifikasi daripada YumaLab dan tensortape pada checklist di akhir dokumen. Jika tidak, jangan submit hanya demi ikut.

## Konteks lomba

- Total hadiah $17.000. Track 2 dan Track 3 masing-masing $3.000: juara 1 $1.500, juara 2 $1.000, dan lima community prize $100.
- Deadline yang diperpanjang: **19 Januari 2027 23:59 UTC+8** (22:59 WIB). Tim 1–5 orang, terbuka worldwide 18+, satu proyek per peserta.
- Pengumuman 22 Desember 2026: hampir **700 builder** terdaftar dan hampir **200 proyek** sedang dikerjakan, naik dari 53 dua minggu sebelumnya.
- Jumlah resmi per track tidak ditemukan di sumber publik yang dicek. Jadi angka per track tidak boleh dikarang. Sebagai asumsi kerja saja, Track 2/3 masing-masing mungkin mempunyai puluhan proyek underway; yang akhirnya submit lengkap biasanya lebih sedikit. Artinya ini bukan lomba sepi: 7 slot berbayar per track diperebutkan dari pool yang sudah besar sebelum deadline.
- Kriteria Track 2 menekankan practical utility 25%, technical execution 25%, developer experience 15%, interoperability 15%, problem relevance 10%, originality 10%. Ini cocok untuk preflight tool yang benar-benar bisa dijalankan juri dalam satu perintah.
- Kriteria Track 3 menekankan product relevance 20%, effective use of subnets 20%, creativity 15%, technical execution 15%, UX 10%, competitive advantage 10%, growth 10%, plus bonus multi-subnet sampai +10. Bonus itu membuat integrasi banyak subnet hampir wajib untuk top-2.
- Mekanisme community prize perlu diverifikasi di halaman resmi saat submit: ringkasan publik menyebut community voting, sedangkan postingan lain menggambarkannya sebagai peringkat 3–7. Jangan mengandalkan salah satu tanpa cek aturan final. Pembayaran USDC on-chain setelah KYC/sanctions check.

Sumber konteks: https://www.hackquest.io/hackathons/2026-Bittensor-Global-Hackathon ; https://blofin.com/news/3560452467306547526 ; https://dapp.ing/hackathons/bittensor-global-hackathon-2026

## Track 3 — lawan teratas

Skor kekuatan adalah penilaian relatif dari bukti publik (fitur, demo, tes, kejelasan produk), skala 10.

| Proyek | Kekuatan | Bukti publik | Kelemahan/celah |
|---|---:|---|---|
| CADENCE | 9.0 | Orkestrasi 7 subnet Finney, diklaim 5/7 live out-of-the-box, pipeline SSE, studio 3 tab, MCP server, receipt JSON, `btauth/1` diverifikasi ke golden vector, 8/8 tes, demo live dan video final. Target eksplisit bonus +10. | 2/7 subnet masih BYOK/probe; klaim biaya sangat agresif; produk intelijen pasar/broadcast bisa terasa feature-stuffing. Tetap salah satu yang paling lengkap untuk juri. |
| TensorStack | 8.7 | “Infracost + deployment blueprint” untuk 7 subnet live + Finney RPC di browser, tanpa API key/mock menurut klaimnya; ekspor client TypeScript, docker-compose, `.env.example`, BOM, PNG arsitektur; GTM rinci. | Sangat mirip TaoBench/router biaya lain; nilai akhirnya bergantung akurasi data live dan apakah blueprint benar-benar runnable. |
| TaoBench | 8.6 | Router biaya/TEE SN64, forensik 10 subnet, simulator slippage dTAO AMM, radar GPU, CLI + MCP 5 tool, ekspor PNG/docker-compose, klaim 12/12 unit+MCP dan 4/4 tes mainnet, CI hijau. | Tumpang tindih besar dengan TensorStack/SubnetMesh; banyak permukaan fitur, risiko juri melihatnya sebagai dashboard agregator, bukan produk fokus. |
| SubnetMesh | 8.2 | Router Pareto 5 subnet live (SN1/SN4/SN8/SN19/SN64), telemetri Finney RPC zero-dependency, failover, consensus/hallucination shield, receipt SHA-256, snapshot block nyata. | Klaim SLA/biaya dan “consensus” perlu pembuktian; lebih sempit daripada CADENCE/TensorStack/TaoBench dan konsep router sudah sangat ramai. |

Sumber: https://www.hackquest.io/projects/CADENCE ; https://www.hackquest.io/projects/TensorStack ; https://www.hackquest.io/projects/TaoBench ; https://www.hackquest.io/projects/SubnetMesh-AI ; https://github.com/liaojunkainiuboyi/subnetmesh-bittensor

### Penilaian Track 3 untuk Ka

Track 3 buruk untuk solo free karena:

1. **Bonus multi-subnet menciptakan perlombaan jumlah integrasi.** Lawan top sudah 5–10 subnet. Satu-dua subnet yang rapi akan kalah angka sebelum juri menilai kualitas.
2. **Live berarti biaya dan kerapuhan.** API key, kuota, endpoint subnet berubah, demo bisa gagal saat judging. Beberapa lawan mengklaim keyless/BYOK, tetapi Ka tetap harus menjaga demo hidup sampai penilaian.
3. **Niche yang terlihat kosong sebenarnya sudah padat.** Router, cost arbitrage, consensus verifier, MCP, receipt, dan market intelligence muncul berulang. Bahkan di luar empat nama utama ada proyek sejenis seperti TaoShield, SubnetScout, Cubiczan, dan Subnet Auditor.
4. **Community voting lebih menguntungkan demo visual dan jaringan promosi**, bukan keunggulan teknis yang sunyi. Ka solo tanpa basis komunitas Bittensor yang terlihat berada di posisi lemah untuk voting murni.

Kesimpulan Track 3: hanya masuk akal bila Ka punya ide aplikasi konsumen yang benar-benar berbeda, bisa live gratis, dan demo-nya langsung memukau dalam 30 detik. Router/preflight tidak cocok dipaksakan ke Track 3.

## Track 2 — lawan teratas

| Proyek | Kekuatan | Bukti publik | Kelemahan/celah |
|---|---:|---|---|
| assay | 9.5 | Penguji mekanisme insentif dengan tujuh adversary; diklaim 897 tes Python 3.10–3.13, terbit di PyPI, model reward mereproduksi insentif on-chain 17 subnet mainnet (median TVD 0,001), conformance `btauth/1` byte-for-byte, dan empat temuan pada kode subnet nyata yang bisa direproduksi. Dokumentasi sangat jujur soal batasnya. | Belum ada pengguna nyata dan belum terbukti membuat subnet lebih aman. Tetapi kejujuran itu justru menaikkan kredibilitas. Ini favorit juara 1 yang jelas. |
| YumaLab | 8.8 | Simulator Yuma2/Yuma3 Liquid Alpha deterministik, 5 skenario adversarial multi-epoch, safety frontier 48 sel κ×lag, snapshot metagraph Finney 256 UID, CLI/CI gate, klaim 110 tes Vitest + 15 Playwright, demo dan video 90 detik. | Nama/konsep Yuma simulator sangat ramai; ada proyek lain juga bernama yumalab/YumaLab. Harus membuktikan fidelitas model, bukan hanya UI bagus. |
| tensortape | 8.6 | Konsep berbeda dan tajam: record/replay/audit/rescore trafik validator→miner era v11/`btauth/1`, redaksi signature sebelum disk, pytest fixture, fake miner fleet, audit copycat/schema drift, CI gate. Klaim 41 tes, atau 240 kasus dengan SDK termasuk 200 parity test. | Demo memakai toy subnet; belum membuktikan adopsi/traffic mainnet nyata. Tetapi originalitas dan utility-nya tinggi. |
| subtensor-studio | 8.1 | Workbench Localnet/Testnet visual, TypeScript SDK typed, CLI audit CI, readiness score, weight matrix/diff, error decoder, comparator subnet, demo Vercel. | Repo publik baru 3 commit dan roadmap-nya sendiri menyebut fase Januari untuk deployment/polish/video; klaim fitur luas perlu verifikasi. Lebih mirip explorer/workbench yang juga ramai. |
| SubnetLab / TauSim | 6.5–7.5 | Simulator insentif/Yuma lokal: sybil, collusion, weight-copying, lazy miner, metrik honest share/Gini, CLI/dashboard, sebagian deterministik dan zero-dependency. | Ini klaster paling jenuh. Ada beberapa proyek bernama SubnetLab dan simulator sejenis (TensorSim, SubnetScope, TauSim). Tanpa fidelitas mainnet atau pengguna nyata, sulit menembus top-2. |

Sumber: https://assay-bittensor.vercel.app/docs ; https://pypi.org/project/assay-bittensor/ ; https://www.hackquest.io/projects/YumaLab ; https://github.com/liub1989/yumalab ; https://github.com/OTCMGrove/tensortape ; https://github.com/jotel-dev/subtensor-studio ; https://github.com/MasIndra1986/tausim-bittensor ; https://www.hackquest.io/projects/SubnetLab-LlhJAg ; https://github.com/gepewe1/subnetlab ; https://github.com/sarjitos/subnetlab

### Penilaian Track 2 untuk Ka

Track 2 lebih cocok karena produk bisa **offline, gratis, tanpa TAO, tanpa API key, dan diverifikasi juri dari repo**. Itu menghilangkan kelemahan terbesar Ka sebagai solo Indonesia tanpa modal: tidak perlu membeli inference, menjaga server mahal, atau mempunyai jaringan subnet.

Namun jangan membuat simulator insentif lagi. Klaster itu sudah mempunyai assay, dua YumaLab, beberapa SubnetLab, TauSim, TensorSim, SubnetScope, dan sejenisnya. Produk seperti itu akan terlihat sebagai klon walaupun kodenya bagus.

## Celah niche migration/preflight v11

### Mengapa celahnya nyata

SDK v11 menghapus networking stack lama `Axon`/`Dendrite`/`Synapse`, mengganti pola lama dengan signed HTTP `btauth/1`, mengubah client/transaksi menjadi intent `plan`/`execute`, dan menghapus banyak config/env lama. Dokumentasi migrasi resmi memang ada, tetapi dokumentasi bukan alat yang memindai repo pengguna, menunjukkan lokasi masalah, menguji conformance, dan menggagalkan CI sebelum deploy.

Di antara lawan Track 2 yang dievaluasi:

- assay menyentuh `btauth/1` conformance, tetapi fokusnya menguji mekanisme insentif.
- tensortape membantu setelah validator v11 berjalan, dengan record/replay trafik.
- subtensor-studio memeriksa kesehatan/readiness subnet dan metagraph.
- YumaLab/SubnetLab/TauSim mensimulasikan konsensus/insentif.
- Belum terlihat satu produk hackathon yang fokusnya persis **“repo lama saya siap v11 atau belum, di file/baris mana masalahnya, apa perbaikan amannya, dan buktikan dengan gate”**.

### Mengapa celahnya tidak kosong total

Di luar daftar lawan, TaoWire sudah menawarkan kit networking v11 dan perintah `taowire migrate scan`/`apply` untuk memindai serta codemod penggunaan Axon/Dendrite/Synapse. Repo itu dibuat sebelum hackathon dan berstatus alpha, tetapi juri ekosistem bisa mengetahuinya. Jadi klaim “satu-satunya migration tool” akan salah dan berbahaya.

Posisi yang masih bisa menang harus lebih sempit dan lebih terbukti, misalnya:

> **Preflight gate independen untuk migrasi v11: static scan + config/env audit + btauth golden-vector conformance + readiness report yang bisa direproduksi, diuji pada banyak repo subnet publik, dengan false-positive yang diukur.**

Pembeda yang harus dibuktikan, bukan sekadar ditulis:

1. Scan AST, bukan grep naif: import, subclass, pemanggilan API v10, config/env yang dihapus, pola wallet/subtensor lama, dan penggunaan networking lama.
2. Laporan file:baris, tingkat keparahan, penjelasan, dan saran migrasi yang merujuk pola v11 yang benar.
3. Codemod hanya untuk perubahan yang aman dan teruji; sisanya ditandai manual, tidak asal mengubah kode orang.
4. `btauth/1` conformance terhadap golden vector, termasuk tamper/receiver binding, tanpa membutuhkan wallet/TAO.
5. CI gate dengan exit code dan output JSON/Markdown/SARIF atau format yang mudah dipakai GitHub Actions.
6. Benchmark pada repo publik nyata: jumlah repo, temuan per kategori, false positive yang diperiksa manual, dan contoh sebelum/sesudah.
7. Instalasi satu perintah dari PyPI, demo 2 menit, dan contoh repo rusak→lulus preflight.

Sumber migrasi: https://www.bittensor.com/docs/migration ; pembanding eksternal: https://github.com/anindhabiswas25/TaoWire

## Peluang realistis

Angka berikut adalah estimasi judgment, bukan statistik resmi. Asumsinya Ka membangun produk Track 2 sampai standar sangat tinggi sebelum 19 Januari 2027 dan tidak ada lawan baru yang jauh lebih kuat muncul di akhir.

| Jalur | Top-2 ($1.500/$1.000) | Community $100 | Komentar |
|---|---:|---:|---|
| Track 2 migration/preflight maksimal | 15–25% | 20–35% dengan kampanye sah; 10–20% tanpa kampanye | assay kemungkinan mengambil satu slot; Ka bertarung untuk slot kedua melawan YumaLab/tensortape/subtensor-studio dan proyek tak terlihat. |
| Track 2 simulator Yuma/insentif baru | 3–7% | 10–20% | Klon di klaster paling ramai. |
| Track 3 router/cost multi-subnet | 3–8% | 10–20% | Kalah jumlah integrasi, demo live, dan kemiripan konsep. |
| Track 3 aplikasi berbeda + demo live kuat | 8–15% | 20–35% | Mungkin untuk community, tetapi biaya/kerapuhan live dan kebutuhan UX tinggi. |

Nilai harapan kasar Track 2 preflight tetap kecil karena hanya dua slot besar. Alasan memilihnya bukan karena peluangnya tinggi secara absolut, melainkan karena ini peluang terbaik yang tersedia untuk profil Ka: gratis, offline, bisa dibuktikan, dan tidak bergantung pada voting semata.

## Gerbang “unggul total” sebelum submit

Submit Track 2 hanya jika semua ini benar dan bisa ditunjukkan ke juri:

- [ ] Satu perintah instalasi dan satu perintah scan bekerja dari clone bersih.
- [ ] Tes otomatis hijau di CI, termasuk fixture repo v10, repo v11 bersih, dan kasus false-positive.
- [x] Conformance `btauth/1` lulus golden vector resmi (ed25519 pinned signature, payload 8 baris, SS58, tamper ditolak; `--btauth-conformance`). Batas jujur: verifikasi signature sr25519 tetap butuh SDK, modul menaikkan `UnsupportedScheme`, tidak pura-pura lulus.
- [x] Benchmark repo publik nyata selesai (10 repo, `BENCHMARK.md`, audit FP manual).
- [x] Demo video menunjukkan repo gagal preflight (33/100) → conformance → lulus (100/100) → CI gate, angka 53 rule/77 tes.
- [ ] README membandingkan diri secara jujur dengan assay, tensortape, subtensor-studio, dan TaoWire tanpa mengklaim “satu-satunya”.
- [x] Tidak ada kebutuhan TAO, API key berbayar, atau server; fixture dilabeli sintetis.
- [ ] Pitch GTM masuk akal: open-source core/CI gate dulu, bukan janji SaaS yang belum ada pengguna.

Jika gerbang itu tidak tercapai, rekomendasi jujurnya adalah **tidak submit Bittensor** dan memakai waktu untuk peluang free lain dengan slot berbayar lebih banyak. Jika tercapai, Track 2 preflight adalah satu-satunya jalur Bittensor yang layak untuk Ka.


## Update maksimalisasi (25 Des 2026, sesi lanjutan)

- **Conformance nyata, bukan klaim**: modul `btauth.py` stdlib-only lulus
  golden vector resmi; fixture hardened yang sebelumnya memakai header
  palsu `X-BT-Auth` sudah dibetulkan ke pola `bt.http_auth.sign/verify`
  asli, dan rule baru MIG011–MIG013 menangkap persis kegagalan itu
  (header palsu, percaya header crypto penyerang, hash JSON re-serialize).
  Ini menutup celah kredibilitas terbesar vs assay/tensortape yang
  menonjolkan conformance btauth/1.
- **Angka final terukur**: 53 rule, 77 tes hijau, fixture 33/100 (F) →
  100/100 (A), conformance 7/7 PASS.
- **Sisa kalah jujur**: assay (897 tes diklaim, PyPI, reproduksi insentif
  17 subnet) tetap favorit juara 1; YumaLab/tensortape unggul demo
  interaktif dan jumlah tes. Kita unggul di niche preflight migrasi +
  conformance + CI gate dalam satu perintah offline. Estimasi tidak
  berubah: top-2 15–25%, community $100 10–35% tergantung kampanye.
  Belum "unggul total" atas assay — target realistis slot ke-2.
