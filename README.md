# Paper Warfire

**Paper Warfire** adalah game strategi taktis berbasis giliran (*2D Grid-Based Turn-Based Strategy*) yang mengusung mekanik perencanaan perintah simultan (**WEGO**), kabut perang dinamis (**Fog of War**), dan penargetan serangan koordinat manual dengan visual *Geometric Minimalist 2D* yang terinspirasi dari permainan perang di atas kertas buku berpetak.

Proyek ini dikembangkan menggunakan pendekatan **Spec-Driven Development (SDD)** untuk penugasan mata kuliah Pengembangan Game:

- **Phase 1 (Selesai):** Perencanaan ide, cetak biru arsitektur (*Software Design Description*), spesifikasi mekanik, dan rubrik evaluasi.
- **Phase 2 (Saat Ini — Aktif):** Pengembangan kode modular, kecerdasan buatan (*Rule-Based AI*), integrasi audio-visual, dan pengujian otomatis (*automated testing*).

---

## 🎖️ Acknowledgements & Credit

Proyek ini merupakan pengembangan awal dan adaptasi dari konsep game **Paper Warfire**, yang didasarkan pada ide orisinal serta skripsi/skrip awal yang dirancang oleh:

- **Ide & Konsep Awal:** [@datureksa0045](https://github.com/datureksa0045)

Apresiasi dan ucapan terima kasih kami sampaikan kepada beliau atas fondasi ide pertempuran berbasis koordinat di atas kertas, sistem eksekusi WEGO, dan mekanik taktis yang menjadi inspirasi utama bagi tim dalam merancang game ini.

---

## 🎮 Fitur & Mekanik Utama

1. **Siklus WEGO (Simultaneous Turn Planning):**
   - Pemain dan lawan (AI) menyusun satu perintah utama (`MOVE` / `GERAK` atau `ATTACK` / `SERANG`) per unit secara rahasia pada *Planning Phase* (dengan batas waktu hitung mundur **60 detik** per giliran).
   - Seluruh perintah dieksekusi secara serentak pada *War Phase* dengan urutan baku: pergerakan (`MOVE`) $\to$ pengintaian (*Fog of War update*) $\to$ pertempuran simultan (`ATTACK`) $\to$ evaluasi korban $\to$ pengungkapan kabut ledakan.
   - Fase *Summary* mengunci input tempur agar pemain dapat meninjau log korban, *floating damage text*, dan saldo koin sebelum melanjutkan giliran.
2. **Kabut Perang Dinamis (Fog of War):**
   - Membatasi visibilitas medan perang $24 \times 16$ menjadi 3 status: *Unexplored* (gelap pekat), *Explored* (redup permanen/terrain tetap terlihat meski unit mati), dan *Visible* (terang penuh dalam jangkauan radar).
   - AI lawan mematuhi batasan kabut perang (*Fog of War compliant AI*) tanpa membaca koordinat tersembunyi pemain.
3. **Terrain Medan Tempur & Penempatan Awal Acak:**
   - Medan tempur menggunakan dua jenis terrain kontras: **Daratan (`Plains`)** yang dapat dilewati dan **Air (`Water`)** yang menjadi rintangan mutlak (tidak dapat ditempati maupun diseberangi).
   - Posisi awal pasukan **Player** (kolom A–D / `0–3`) dan **Enemy** (kolom U–X / `20–23`) diacak setiap memulai pertandingan baru di dekat sisi tepi masing-masing.
4. **Penargetan Koordinat Manual (Blind Firing):**
   - Serangan proyektil dan artileri diarahkan melalui input koordinat manual (alfanumerik `A1`–`X16` seperti `N7`/`H8`, atau angka `X, Y`) maupun dengan mengklik tile target.
   - Senjata berat memiliki area ledakan (*AoE 3x3*) dengan kalkulasi *falloff damage* (100% pusat, 50% tepi) yang sekaligus membuka kabut perang di titik dampak.
5. **Variasi 6 Kelas Unit Tempur:**
   - *Pistol* (infanteri pengintai cepat), *Machine Gun* (supresi area), *Sniper* (penembak runduk burst), *Tank* (benteng garis depan ber-armor), *Mortar* (tembakan parabola lengkung), dan *Artillery* (penghancur jarak jauh).
6. **Ekonomi Koin & Upgrade Toko Interaktif:**
   - Koin diperoleh dari pendapatan giliran (+50), eliminasi musuh (+25 s.d. +75), dan pembukaan tile baru (+1), serta dapat langsung dibelanjakan lewat panel **Upgrade Shop** (*Penetration Shells*, *Extended Scope*, *High-Capacity Magazine*, dan *Scan Drone*).
7. **Dukungan Dwibahasa (English & Bahasa Indonesia) + Panduan In-Game:**
   - Seluruh antarmuka, tombol, log pertempuran, dan menu panduan mendukung pergantian bahasa langsung (**English ↔ Bahasa Indonesia**) baik dari Main Menu, Pause Menu, maupun bar atas permainan (`EN/ID`), dilengkapi modal **Panduan Kontrol & Cara Bermain** (`[?]`).

---

## 🚀 Panduan Menjalankan Game

### 1. Prasyarat Lingkungan Kerja

Pastikan Python 3.12+ telah terpasang di komputer Anda. Virtual environment `proyek-gaming` telah dikonfigurasi dengan pustaka `pygame`, `pyyaml`, dan `pytest`.

Jika baru pertama kali melakukan clone atau environment belum terpasang:

```powershell
python setup_env.py
```

### 2. Menjalankan Permainan (GUI Mode)

Jalankan game menggunakan interpreter Python dari virtual environment `proyek-gaming`:

- **Cara Langsung (Rekomendasi Windows):**

  ```powershell
  .\proyek-gaming\Scripts\python.exe main.py
  ```
- **Atau dengan Mengaktifkan Virtual Environment Terlebih Dahulu:**

  ```powershell
  # Aktifkan virtual environment
  .\proyek-gaming\Scripts\Activate.ps1

  # Jalankan game
  python main.py
  ```

### 3. Menjalankan Uji Cepat Smoke-Test (Headless Mode)

Untuk menguji engine game secara cepat di latar belakang tanpa membuka jendela GUI:

```powershell
.\proyek-gaming\Scripts\python.exe main.py --headless
```

---

## 🕹️ Panduan Kontrol & Cara Bermain

> **Tips:** Panduan lengkap 4 tab ini juga dapat dibuka langsung **di dalam game** melalui tombol **`HOW TO PLAY` / `PANDUAN & CARA BERMAIN`** di Main Menu, menu Pause, atau ikon **`[?]`** di pojok kanan atas saat bermain.

| Input / Tombol                | Aksi Permainan         | Keterangan / Fungsi                                                                                                                                                        |
| :---------------------------- | :--------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Klik Kiri Mouse**     | Seleksi / Inspeksi Unit | Klik unit kawan (biru) untuk memilihnya, atau klik unit musuh yang terlihat (merah) untuk mengintip status HP/jangkauan di Unit Inspector. |
| **Tombol `[MOVE]` / `[GERAK]`** | Perintah Gerak | Klik tombol `[MOVE]`, lalu klik salah satu tile daratan yang di-highlight biru muda pada grid medan perang (tile air biru tidak bisa dilewati). |
| **Tombol `[ATTACK]` / `[SERANG]`** | Perintah Serang | Klik tombol `[ATTACK]`, ketik koordinat sasaran (misal: `H8` atau `14, 8`) atau klik petak target di peta, lalu klik `[CONFIRM]` atau tekan `Enter`. |
| **Blind Bombardment**   | Tembakan Buta          | Anda dapat menembakkan artileri/tank ke dalam area kabut hitam (*Fog of War*) untuk menebak posisi lawan sekaligus membuka kabut di area $3 \times 3$ sekitar ledakan. |
| **Upgrade Shop (Koin)** | Belanja Peningkatan    | Pilih unit kawan lalu klik `Penetration` (120c), `Scope` (100c), atau `Magazine` (90c), atau isi koordinat dan klik `Scan Drone` (80c) untuk membuka kabut $5 \times 5$. |
| **Tombol `[CANCEL]` / `[BATAL]`** | Batal Perintah | Menghapus antrean perintah pada unit yang sedang dipilih. |
| **Tombol `[READY]` / `[SIAP]`** | Eksekusi Fase Perang | Mengunci seluruh perintah yang telah disusun dan memulai **War Phase** serentak bersama musuh (otomatis dieksekusi jika timer 60 detik habis). |
| **WASD / Tombol Panah** | Geser Kamera (*Pan*) | Menggeser tampilan medan perang grid $24 \times 16$ tile secara bebas (otomatis nonaktif saat mengetik di kotak koordinat). |
| **Tombol `[EN/ID]`** | Ubah Bahasa | Mengganti bahasa antarmuka permainan antara **English** dan **Bahasa Indonesia** kapan saja. |
| **Escape / P**          | Menu Jeda (*Pause*)  | Membuka modal jeda (atau menekan `ESC` saat mengetik koordinat untuk keluar dari fokus kotak input). |

---

## 🎨 Aset Visual & Audio

Game ini menggabungkan grafis taktis bergaya *Paper Grid 2D* dengan aset sprite kustom dan sistem audio terpadu:

- **Aset Sprite Unit (`assets/sprites/`):**
  - Terpisah ke dalam dua folder tim: [`assets/sprites/player/`](file:///d:/Documents/Kuliahan/Tugas%20Kuliah/SEDANG%20DIKERJAKAN/GAME/Final%20Project/assets/sprites/player) (menghadap kanan ke area musuh) dan [`assets/sprites/enemy/`](file:///d:/Documents/Kuliahan/Tugas%20Kuliah/SEDANG%20DIKERJAKAN/GAME/Final%20Project/assets/sprites/enemy) (menghadap kiri ke area player).
  - Mendukung format `.png` maupun `.jpeg`/`.jpg` dengan penghapusan otomatis latar belakang putih solid agar menyatu dengan kotak unit dan *health bar* adaptif, serta *fallback* ke ikon vektor geometris jika file sprite tidak ada.
- **Aset Audio (`assets/audio/`):**
  - **BGM:** [`assets/audio/military sound bgm.mp3`](file:///d:/Documents/Kuliahan/Tugas%20Kuliah/SEDANG%20DIKERJAKAN/GAME/Final%20Project/assets/audio/military%20sound%20bgm.mp3) diputar penuh secara *looping* sejak game dijalankan hingga game ditutup.
  - **SFX Serangan Unit:** Efek suara tembakan khusus untuk setiap kelas unit (`pistol shot.mp3`, `mechine gun shot.mp3`, `sniper shot.mp3`, `tank shot.mp3`, `mortir sound.mp3`, dan `altilery shot.mp3`) diputar sekali per unit saat menyerang pada *War Phase*.
- **Tipografi (`assets/fonts/`):** Mendukung penempatan font kustom `.ttf`/`.otf` dengan *fallback* ke font sistem `Consolas`/`monospace`.

---

## 🧪 Eksekusi Pengujian Otomatis (Pytest)

Game ini memiliki 30 pengujian unit otomatis yang mencakup logika grid & terrain air, Fog of War, resolusi benturan & *Move > Attack*, audio BGM/SFX, sprite tim & pembersihan tile unit mati, lokalisasi EN/ID & panduan in-game, kepatuhan AI, dan syarat kemenangan/kekalahan:

```powershell
.\proyek-gaming\Scripts\python.exe -m pytest tests/
```

Contoh output yang diharapkan:

```text
============================= test session starts =============================
collected 30 items

tests\test_audio_manager.py ..                                           [  6%]
tests\test_battle_resolver.py ...                                        [ 16%]
tests\test_battlefield.py ....                                           [ 30%]
tests\test_enemy_ai.py ....                                              [ 43%]
tests\test_fixes_playtest1.py .......                                    [ 66%]
tests\test_fog_of_war.py ..                                              [ 73%]
tests\test_i18n_and_guide.py ..                                          [ 80%]
tests\test_rules_and_win_conditions.py ...                               [ 90%]
tests\test_sprites_and_death_tiles.py ...                                [100%]

============================= 30 passed in 0.37s ==============================
```

---

## 📁 Struktur Proyek

```text
video-game/
├── main.py                     # Entry point eksekusi game (GUI & --headless)
├── assets/                     # Aset multimedia game
│   ├── audio/                  # BGM (military sound bgm.mp3) & SFX serangan per unit
│   ├── fonts/                  # Tipografi TrueType (.ttf)
│   └── sprites/                # Sprite unit terpisah per tim
│       ├── player/             # Sprite unit kawan (.png / .jpeg)
│       └── enemy/              # Sprite unit musuh (.png)
├── docs/                       # Dokumentasi spesifikasi lengkap (SDD & GDD)
│   ├── concept/                # Brainstorming ide, mekanik, & audio-visual
│   ├── uts/                    # Dokumen deliverables UTS (Perencanaan Game.docx)
│   ├── global/                 # Spesifikasi global (PROJECT_SPEC, GAME_DESIGN, TECH_SPEC, CONSTRAINTS)
│   ├── player/                 # Spesifikasi entitas kawan (movement, health, interaction)
│   ├── enemy/                  # Spesifikasi AI & tempur lawan (behavior, combat)
│   └── ui/                     # Spesifikasi antarmuka HUD & Menu
├── src/                        # Kode sumber modular game terorganisir per domain
│   ├── core/                   # Engine 60 FPS, FSM State Manager, Input Handler, Audio Manager, i18n
│   ├── game/                   # Config terpusat, Grid Battlefield, Fog of War, Battle Resolver simultan
│   ├── player/                 # Kontroler skuadron & unit kawan
│   ├── enemy/                  # Rule-Based AI Controller & unit lawan
│   └── ui/                     # Komponen HUD in-game, input koordinat, Menu & Panduan 4 Tab, Modal Pause, Game Over
├── tests/                      # Pengujian unit logic (Pytest) & laporan playtest (.txt / TEST_LOG.md)
├── .gitignore                  # Filter pengecualian Git
├── AGENTS.md                   # Panduan operasional & aturan virtual environment bagi AI Agent
├── requirements.txt            # Daftar dependensi Python (pygame, PyYAML, pytest, python-pptx)
├── setup_env.py                # Script otomatis inisialisasi venv 'proyek-gaming'
└── README.md                   # Dokumentasi utama proyek
```
