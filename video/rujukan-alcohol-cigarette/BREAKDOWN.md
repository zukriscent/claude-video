# Rujukan: "Alcohol Or Cigarette??" (@sniffin_rich)

Fail asal: `VID_20261212_202723_116.mp4` (dari Google Drive, 13 Dis 2026)
Video orang lain (watermark @SNIFFIN_RICH). Ini rujukan gaya sahaja, jangan guna klip dia.

## Spec fail

| Item | Nilai |
|---|---|
| Saiz | 1080 x 1920 (9:16, menegak) |
| Durasi | 17.7 s |
| FPS export | 30 fps |
| Codec | HEVC (H.265), ~4.2 Mbps, warna bt709 |
| Audio | AAC stereo 44.1 kHz, ~128 kbps, peak 0 dB, purata -15.8 dB |

## Timeline shot demi shot

| Masa | Shot | Apa jadi | Kelajuan |
|---|---|---|---|
| 0.00 – 1.50 | **Title card** | Latar hitam penuh. Teks tengah 3 baris: `Alcohol` / `Or` / `Cigarette??`. Font serif condensed, putih. Teks fade out 1.0 → 1.5 s. Ikon IG atas kanan muncul (outline → berwarna) dan handle ditaip masuk. | Statik |
| 1.50 | Cut keras | Terus ke shot 1, tiada transisi. | |
| 1.50 – 2.87 | **1. Rak perfume** | Handheld, POV dari bahu. Tangan (jam emas) capai sebotol dari rak penuh perfume. Rak diterangi lampu LED kuning dalam rak. | **Normal (real-time)** |
| 2.87 – 3.45 | Transisi **wipe** | Garis putih menegak bergerak kiri → kanan. Shot baru masuk dari kiri. Match action: tangan capai botol, terus botol ada dalam tangan. | ~0.55 s |
| 3.45 – 4.90 | **2. Botol + ring light** | Botol amber (Khadlaj) dipegang depan ring light, spray naik ke atas. Kabus spray menyala dalam cahaya ring. | **Slow-mo** |
| 4.90 – 5.30 | Transisi **dissolve** | Crossfade ~0.4 s ke shot lengan. | |
| 5.30 – 8.00 | **3. Spray lengan** | Close-up lengan (tattoo angka Rom, jam emas), tapak tangan ke atas. Tangan kiri spray dari atas, kulit nampak basah berkilat. Baju hitam. | **Slow-mo** |
| 8.00 – 8.50 | Transisi **dissolve** | Crossfade ~0.5 s ke siluet. | |
| 8.50 – 12.80 | **4. Siluet + asap** | Lelaki dari belakang di pintu, satu tangan pegang kusen pintu. Hembus asap (unsur "cigarette"), asap menyala kena backlight. Watermark pindah ke kiri bawah. | **Slow-mo** (asap bergerak perlahan) |
| 12.80 – 13.40 | Transisi **blur out + fade** | Gaussian blur makin kuat sambil gelap ke hitam. | ~0.6 s |
| 13.40 – 17.50 | **End card** | Hitam. Ikon IG tengah skrin, putih → gradient IG → putih semula, handle bawah ikon. | Statik |

### Bukti slow-mo
- Shot 1 (rak): setiap frame berubah, gerakan laju. Ini kelajuan normal.
- Shot 2, 3 dan 4: ada corak **1 frame ulang setiap 5 frame**. Ini tanda klip diedit di timeline 24 fps lepas tu export 30 fps. Ini gaya slow-mo "cinematic" biasa: rakam 60 fps (atau 120 fps), main pada kelajuan 40–50%.
- Shot 4 paling perlahan. Beza antara frame paling kecil (~0.5), asap macam terapung.

**Cara tiru:** rakam shot 2–4 dalam **60 fps** (atau 120 fps kalau cahaya cukup). Dalam CapCut/editor, set kelajuan **0.5x** (atau 0.4x), pilih "smooth slow-mo"/frame blending. Shot rak kekal 1x.

## Lighting setiap shot

Gambar: `frames/lighting-3-shot.jpg`

| Shot | Cahaya utama | Latar | Mood / grade |
|---|---|---|---|
| 1. Rak | Lampu LED kuning/warm dalam rak perfume. Tiada lampu tambahan. | Rak penuh botol | Terang sederhana, warm, saturasi rendah |
| 2. Ring light | **Ring light dalam frame** (nampak dia, setting warm ~3200K). Diletak **di belakang botol**, jadi **backlight**: kabus spray menyala, botol amber jadi bercahaya dari belakang. | Hitam, bilik gelap | Paling terang dalam video. Highlight kuat pada ring, oren/amber |
| 3. Lengan | **Satu lampu warm dari atas-depan** (key light), lembut, jatuh pada lengan. Selebihnya gelap. Low-key. | Baju hitam + latar hitam | Gelap, kontras tinggi, kulit warm, kilat basah pada kulit nampak sebab cahaya dari atas |
| 4. Siluet | **Backlight sahaja**: cahaya dari dalam pintu/bilik belakang subjek, sedikit dari atas. **Tiada cahaya depan**, jadi badan jadi siluet hitam. Rim light nipis pada telinga dan tangan. | Pintu terbuka, bilik belakang lebih cerah | Hampir monokrom (saturasi ~0), gelap paling teruk. Asap jadi kelabu-putih sebab kena backlight |

Ukuran purata (luma 0–255): rak 59, ring light 66, lengan 39, siluet 25. Video makin lama makin gelap: terang → gelap → siluet → hitam.

**Rahsia lighting video ni:** semua shot spray/asap guna **cahaya dari belakang (backlight)**. Kabus perfume dan asap cuma nampak bila cahaya datang dari belakang dan latar gelap.

## Audio

Gambar: `frames/audio-spektrum.png`
- 0 – 13.3 s: satu muzik latar (bass berat + beat). Hentakan kuat lebih kurang setiap 1.18 s (~51/102 BPM). Bunyi dah dimampatkan (potong atas 15.5 kHz, macam audio dari IG/TikTok).
- 0 – 0.3 s: intro bunyi tenggelam (low-pass) sebelum buka penuh.
- 13.3 – 14.1 s: **senyap sepenuhnya** (muzik potong mati serentak dengan blur-out).
- 14.1 – 15.5 s: **satu hentakan "boom"/impact bass** masa end card, lepas tu reverb hilang perlahan.
- 15.5 – 17.7 s: senyap.

## Teks & grafik
- Hook: "Alcohol / Or / Cigarette??". Serif condensed putih, center, 3 baris, atas hitam. Soalan ni rujuk bau perfume (boozy + tobacco).
- Watermark IG (ikon + handle) atas kanan untuk shot 1–3, pindah ke kiri bawah untuk shot 4 supaya tak kacau asap.
- End card logo IG beranimasi dengan handle.

## Senarai shot untuk shoot versi ZZ Scent
1. Rak/koleksi perfume ZZ Scent, tangan capai botol (1x, handheld).
2. Botol depan ring light, ring light **di belakang** botol, bilik gelap, spray ke atas (60 fps → 0.5x).
3. Close-up lengan, baju hitam, satu lampu warm dari atas, spray (60 fps → 0.5x).
4. Siluet dari belakang di pintu, cahaya dari belakang sahaja, hembus asap/vape (60 fps → 0.5x).
5. Edit: title hitam 1.5 s → cut → wipe garis putih → dissolve → dissolve → blur-out → end card dengan "boom".
