"""Internationalization (i18n) and Localization manager for Paper Warfire.
Supports runtime switching between English ('en') and Bahasa Indonesia ('id').
"""

from typing import Dict

SUPPORTED_LANGUAGES = ("en", "id")

_TRANSLATIONS: Dict[str, Dict[str, str]] = {
    "en": {
        # Main Menu
        "menu_subtitle": "SIMULTANEOUS TURN-BASED GRID STRATEGY",
        "menu_start": "NEW GAME",
        "menu_load": "LOAD GAME",
        "menu_no_save": "No saved game found!",
        "menu_diff_easy": "DIFFICULTY: EASY (90s | 1.5x Coins)",
        "menu_diff_normal": "DIFFICULTY: NORMAL (60s | 1.0x Coins)",
        "menu_diff_hard": "DIFFICULTY: HARD (35s | 0.6x Coins)",
        "menu_how_to_play": "HOW TO PLAY",
        "menu_quit": "QUIT GAME",
        "menu_lang_btn": "LANGUAGE: ENGLISH (EN)",

        # Pause Modal
        "pause_title": "MATCH PAUSED",
        "pause_resume": "RESUME MATCH",
        "pause_save": "SAVE GAME",
        "pause_load": "LOAD GAME",
        "pause_help": "CONTROLS & HOW TO PLAY",
        "pause_restart": "NEW GAME",
        "pause_menu": "RETURN TO MENU",
        "pause_lang_btn": "LANGUAGE: ENGLISH",
        "pause_save_ok": "Game saved to saves/savegame.json!",
        "pause_save_err": "Failed to save game.",
        "pause_load_err": "No valid save file found!",

        # How To Play Modal (4 Tabs)
        "help_title": "CONTROLS & HOW TO PLAY",
        "help_tab_1": "1. Controls",
        "help_tab_2": "2. WEGO Cycle",
        "help_tab_3": "3. FoW & Terrain",
        "help_tab_4": "4. Units & Win",
        "help_hint": "Click a tab or press 1-4 to switch",
        "help_close": "CLOSE",

        "help_t1_heading": "1. CONTROLS & HOW TO PLAY GUIDE",
        "help_t1_lines": (
            "• Left Click Unit: Select friendly unit (blue) or inspect visible enemy (red).\n"
            "• [MOVE] Button: Click [MOVE], then click any blue highlighted destination tile.\n"
            "• [ATTACK] Button: Click [ATTACK], type coord (e.g. H8 / 14,8) or click tile, press [CONFIRM].\n"
            "• Blind Bombardment: Fire into black Fog of War to guess enemy spots & reveal 3x3 area.\n"
            "• Upgrade Shop: Spend coins on Penetration (+DMG), Scope (+Range), Magazine, or Scan Drone.\n"
            "• [CANCEL] Button: Clear the planned command for the currently selected unit.\n"
            "• [READY] Button: Lock all orders and execute War Phase simultaneously (60s timer limit).\n"
            "• [WASD / Arrows]: Pan camera freely across the 24x16 grid battlefield.\n"
            "• [ESC / P]: Open Pause Menu (or press [ESC] to unfocus the coordinate box)."
        ),

        "help_t2_heading": "2. THE WEGO CYCLE (SIMULTANEOUS ORDERS)",
        "help_t2_lines": (
            "• Planning Phase (60s): You and AI secretly plan 1 action (MOVE or ATTACK) per unit.\n"
            "• Commands do not fire immediately; all orders stay hidden until War Phase starts.\n"
            "• War Phase (Move > Attack): Click READY (or let timer hit 0s) to execute simultaneously:\n"
            "   1. Movement: Units advance together. Head-on clashes at the same tile bounce & deal 10 DMG.\n"
            "   2. Recon: Friendly vision updates based on newly occupied positions.\n"
            "   3. Combat: All shots land simultaneously with 3x3 AoE falloff (100% center, 50% edge).\n"
            "• Summary Phase: Actions are locked while you inspect casualties & coin rewards."
        ),

        "help_t3_heading": "3. FOG OF WAR, TERRAIN & TARGETING",
        "help_t3_lines": (
            "• Unexplored Fog (Black): Unknown territory and hidden enemy units.\n"
            "• Explored (Dimmed): Permanently remembered terrain; hidden enemies remain unseen.\n"
            "• Visible (Bright): Actively illuminated by living units or 3x3 explosion impacts.\n"
            "• Battlefield Terrain (Land & Water):\n"
            "   - Land (Plains): Passable battlefield tiles (1.0 movement cost).\n"
            "   - Water (Blue): Impassable obstacle tiles; units cannot enter or cross water.\n"
            "• Coordinate System: Horizontal columns A-X (1-24), vertical rows 1-16 (e.g. N7)."
        ),

        "help_t4_heading": "4. SQUAD ROSTER, COINS & OBJECTIVES",
        "help_t4_lines": (
            "• Pistol (1x1): 70 HP | Move 4 | Range 6 | 25 DMG (Single) — Fast scout.\n"
            "• Machine Gun (1x1): 90 HP | Move 3 | Range 8 | 20 DMG (AoE 3x3) — Area suppression.\n"
            "• Sniper (1x1): 60 HP | Move 2 | Range 12 | 60 DMG (Single) — Long-range precision.\n"
            "• Tank (2x2): 200 HP | Move 3 | Range 15 | 50 DMG (AoE 3x3) | 10% Armor — Vanguard.\n"
            "• Mortar (1x2): 100 HP | Move 2 | Range 18 | 30 DMG (AoE 3x3) — Arced support.\n"
            "• Artillery (2x2): 120 HP | Move 1 | Range 25 | 70 DMG (AoE 3x3) — Siege bombard.\n"
            "• Objective: Destroy all enemy units to win VICTORY (25 turns max)."
        ),

        # HUD Top Header
        "hud_turn": "TURN: {curr:02d} / {max:02d}",
        "hud_timer": "TIMER: {sec:02d}s",
        "hud_phase_planning": "[ PLANNING ]",
        "hud_phase_war": "[ WAR PHASE ]",
        "hud_phase_summary": "[ SUMMARY ]",
        "hud_coins": "COINS: {coins}",
        "hud_squad": "UNITS: {p} | HOSTILES: {e}",
        "hud_lang_short": "EN/ID",
        "hud_help_short": "?",
        "btn_fullscreen_enter": "FULLSCREEN [F11]",
        "btn_fullscreen_exit": "EXIT FULLSCREEN [ESC]",
        "hud_fs_enter": "FULL",
        "hud_fs_exit": "EXIT FS",

        # HUD Buttons
        "btn_move": "MOVE",
        "btn_attack": "ATTACK",
        "btn_cancel": "CANCEL",
        "btn_confirm": "CONFIRM",
        "btn_ready_plan": "READY / EXECUTE WAR PHASE",
        "btn_ready_sum": "ADVANCE TO NEXT TURN",
        "btn_ready_war": "SKIP EXECUTION [SPACE]",
        "btn_pen": "Penetration 120c",
        "btn_scope": "Scope 100c",
        "btn_mag": "Magazine 90c",
        "btn_drone": "Scan Drone 80c",

        # HUD Inspector & Panels
        "hud_inspector": "UNIT INSPECTOR",
        "hud_inspector_hostile": "UNIT INSPECTOR (HOSTILE)",
        "hud_hp": "HP: {curr} / {max}",
        "hud_stats": "Move: {move} | Range: {rng}",
        "hud_dmg": "Base DMG: {dmg} | AoE: {aoe}",
        "hud_aoe_3x3": "3x3",
        "hud_aoe_single": "Single",
        "hud_order": "Order: {cmd}",
        "hud_order_none": "Order: None",
        "hud_hostile_locked": "[HOSTILE TARGET - NO ORDERS]",
        "hud_no_unit": "No friendly unit selected.",
        "hud_click_hint": "Click any unit on grid to inspect.",
        "hud_manual_target": "MANUAL TARGET (H8 / X,Y 1-24,1-16):",
        "hud_summary_title": "SUMMARY & CASUALTIES:",
        "hud_no_casualties": "No casualties recorded.",
        "hud_queue_title": "PLANNED ORDERS QUEUE:",
        "hud_no_orders": "No orders planned yet.",
        "hud_shop_title": "UPGRADE SHOP (USE COINS):",
        "hud_bottom_bar": "[L-Click] Select Unit | [WASD/Arrows] Pan Map | [ENTER] Confirm | [ESC/P] Pause | [?] Guide",

        # Coordinate Input & Range Tag
        "coord_placeholder": "H8 / X,Y...",
        "coord_invalid": "Use H8 or X,Y (1-24, 1-16)",
        "coord_target": "Target: {coord}",
        "tag_in_range": "[IN RANGE]",
        "tag_out_range": "[OUT OF RANGE]",

        # Feedback / Status Messages
        "fb_select_move": "Click a blue highlighted tile to move.",
        "fb_select_attack": "Click target tile or type coord (H8) & Confirm.",
        "fb_order_cleared": "Unit command cleared.",
        "fb_select_unit_first": "Select a friendly unit first!",
        "fb_invalid_coord": "Please input a valid coordinate (e.g. H8).",
        "fb_executing": "Executing simultaneous orders...",
        "fb_turn_start": "Turn {turn} planning initiated.",
        "fb_need_unit_upgrade": "Select a friendly unit first to upgrade!",
        "fb_need_coord_drone": "Input target coord (e.g. H8) for Scan Drone!",
        "fb_selected_unit": "Selected {utype} [{uid}].",
        "fb_inspect_enemy": "Inspecting [Enemy] {utype}.",
        "fb_target_set": "Target set to {coord}. Click CONFIRM to attack.",

        # Controller & Match Logs
        "ctrl_no_unit": "No unit selected.",
        "ctrl_unreachable": "Coordinate {coord} is unreachable.",
        "ctrl_move_ok": "Move order assigned to {coord}.",
        "ctrl_out_bounds": "Coordinate {coord} is out of bounds.",
        "ctrl_out_range": "Target out of range! Dist {dist} > Max {max_rng}.",
        "ctrl_attack_ok": "Attack order assigned to {coord}.",
        "ctrl_upg_unknown": "Unknown upgrade.",
        "ctrl_upg_coins": "Not enough coins. Need {cost}, have {coins}.",
        "ctrl_upg_owned": "Unit already has {name}.",
        "ctrl_upg_ok": "Purchased {name} for {utype}.",
        "ctrl_drone_coins": "Not enough coins for Scan Drone ({cost} required).",
        "ctrl_drone_invalid": "Invalid coordinate.",
        "ctrl_drone_ok": "Scan Drone deployed at {coord}! Area revealed.",
        "team_player": "Player",
        "team_enemy": "Enemy",
        "log_clash": "Clash! [{team}] {utype} (-10 HP)",
        "log_hit": "[{atk_team}] {atk} hit [{vic_team}] {vic} (-{dmg} HP) @ {coord}",
        "log_destroyed": "Destroyed: [{team}] {utype}",
        "float_dmg": "-{dmg} DMG",
        "float_miss": "MISS",
        "float_clash": "CLASH!",

        # Game Over Screen
        "go_rematch": "PLAY AGAIN (REMATCH)",
        "go_retry": "TRY AGAIN (RETRY)",
        "go_menu": "RETURN TO MENU",
        "go_victory_title": "* TOTAL VICTORY! *",
        "go_victory_sub": "All Hostile Forces Have Been Eliminated",
        "go_defeat_title": "X MISSION DEFEAT X",
        "go_defeat_sub": "Your Squad Was Destroyed or Turn Limit Reached",
        "go_report": "BATTLE SUMMARY REPORT",
        "go_stat_turns": "• Total Turns Fought       : {turns} Turns",
        "go_stat_survivors": "• Surviving Friendly Units : {survivors} Units",
        "go_stat_fow": "• Battlefield Explored     : {fow}%",
        "go_stat_coins": "• Remaining Coin Balance   : {coins} Coins",
        "go_no_data": "Match session data unavailable.",
        "go_tip": "Tip: Advance Tanks to absorb damage and scout artillery with infantry!",
    },
    "id": {
        # Menu Utama
        "menu_subtitle": "STRATEGI GRID GILIRAN SIMULTAN (WEGO)",
        "menu_start": "GAME BARU (NEW GAME)",
        "menu_load": "MUAT GAME (LOAD)",
        "menu_no_save": "Belum ada file simpanan!",
        "menu_diff_easy": "KESULITAN: MUDAH (90d | Koin 1.5x)",
        "menu_diff_normal": "KESULITAN: SEDANG (60d | Koin 1.0x)",
        "menu_diff_hard": "KESULITAN: SUSAH (35d | Koin 0.6x)",
        "menu_how_to_play": "PANDUAN & CARA BERMAIN",
        "menu_quit": "KELUAR GAME",
        "menu_lang_btn": "BAHASA: INDONESIA (ID)",

        # Modal Pause
        "pause_title": "PERMAINAN DIJEDA",
        "pause_resume": "LANJUTKAN",
        "pause_save": "SIMPAN GAME (SAVE)",
        "pause_load": "MUAT GAME (LOAD)",
        "pause_help": "PANDUAN KONTROL & BERMAIN",
        "pause_restart": "GAME BARU (NEW GAME)",
        "pause_menu": "KEMBALI KE MENU",
        "pause_lang_btn": "BAHASA: INDONESIA",
        "pause_save_ok": "Game disimpan ke saves/savegame.json!",
        "pause_save_err": "Gagal menyimpan game.",
        "pause_load_err": "File simpanan tidak ditemukan!",

        # Modal Panduan Kontrol & Cara Bermain (4 Tab)
        "help_title": "PANDUAN KONTROL & CARA BERMAIN",
        "help_tab_1": "1. Kontrol",
        "help_tab_2": "2. Siklus WEGO",
        "help_tab_3": "3. Kabut & Medan",
        "help_tab_4": "4. Unit & Menang",
        "help_hint": "Klik tab atau tekan tombol 1-4 untuk berpindah",
        "help_close": "TUTUP",

        "help_t1_heading": "1. PANDUAN KONTROL & CARA BERMAIN",
        "help_t1_lines": (
            "• Klik Kiri Unit: Pilih unit kawan (biru) atau intip status musuh terlihat (merah).\n"
            "• Tombol [GERAK]: Klik [GERAK], lalu klik salah satu petak sorotan biru muda tujuan.\n"
            "• Tombol [SERANG]: Klik [SERANG], ketik koordinat (misal H8 / 14,8) atau klik peta, klik [KONFIRMASI].\n"
            "• Blind Bombardment: Tembak ke kabut hitam untuk menebak posisi lawan & membuka area 3x3.\n"
            "• Toko Upgrade: Gunakan koin untuk Penetration (+DMG), Scope (+Jarak), Magazine, atau Scan Drone.\n"
            "• Tombol [BATAL]: Menghapus perintah yang direncanakan pada unit yang sedang dipilih.\n"
            "• Tombol [SIAP]: Mengunci semua perintah untuk eksekusi serentak War Phase (batas 60 detik).\n"
            "• [WASD / Panah]: Menggeser kamera peta medan perang 24x16 petak.\n"
            "• [ESC / P]: Membuka menu Pause (atau [ESC] untuk keluar dari kotak ketik koordinat)."
        ),

        "help_t2_heading": "2. SIKLUS WEGO (EKSEKUSI GILIRAN SIMULTAN)",
        "help_t2_lines": (
            "• Fase Perencanaan (60 detik): Anda & AI menyusun 1 aksi (GERAK / SERANG) secara rahasia.\n"
            "• Perintah tidak langsung dijalankan; semua rencana tetap rahasia hingga War Phase.\n"
            "• Fase Perang (Gerak > Serang): Tekan SIAP (atau waktu habis) untuk eksekusi serentak:\n"
            "   1. Pergerakan: Unit maju bersamaan. Tabrakan di petak sama memantul & kena 10 DMG.\n"
            "   2. Pengintaian: Radius pandang unit kawan diperbarui dari posisi baru.\n"
            "   3. Pertempuran: Tembakan mendarat serentak dengan AoE 3x3 (100% pusat, 50% tepi).\n"
            "• Fase Ringkasan: Aksi dikunci agar Anda bisa memantau korban dan perolehan koin."
        ),

        "help_t3_heading": "3. KABUT PERANG (FOG OF WAR) & MEDAN",
        "help_t3_lines": (
            "• Kabut Hitam (Unexplored): Area yang belum pernah dijelajahi atau diintai.\n"
            "• Area Redup (Explored): Kontur medan diingat permanen, tetapi musuh di dalamnya tersembunyi.\n"
            "• Area Terang (Visible): Terlihat jelas oleh unit yang masih hidup atau ledakan 3x3.\n"
            "• Jenis Medan Pertempuran (Daratan & Air):\n"
            "   - Daratan (Hijau): Petak aman yang dapat ditempati dan dilalui pasukan.\n"
            "   - Air (Biru): Rintangan mutlak; tidak dapat ditempati ataupun diseberangi.\n"
            "• Sistem Koordinat: Kolom mendatar A-X (1-24), baris vertikal 1-16 (contoh: N7)."
        ),

        "help_t4_heading": "4. ROSTER UNIT, KOIN & SYARAT MENANG",
        "help_t4_lines": (
            "• Pistol (1x1): 70 HP | Gerak 4 | Jarak 6 | 25 DMG (Tunggal) — Pengintai cepat.\n"
            "• Machine Gun (1x1): 90 HP | Gerak 3 | Jarak 8 | 20 DMG (AoE 3x3) — Supresi area.\n"
            "• Sniper (1x1): 60 HP | Gerak 2 | Jarak 12 | 60 DMG (Tunggal) — Tembakan presisi jauh.\n"
            "• Tank (2x2): 200 HP | Gerak 3 | Jarak 15 | 50 DMG (AoE 3x3) | Armor 10% — Garis depan.\n"
            "• Mortar (1x2): 100 HP | Gerak 2 | Jarak 18 | 30 DMG (AoE 3x3) — Tembakan lengkung.\n"
            "• Artillery (2x2): 120 HP | Gerak 1 | Jarak 25 | 70 DMG (AoE 3x3) — Pengepungan jauh.\n"
            "• Tujuan Menang: Hancurkan seluruh unit musuh sebelum batas 25 giliran berakhir."
        ),

        # HUD Header Atas
        "hud_turn": "GILIRAN: {curr:02d} / {max:02d}",
        "hud_timer": "WAKTU: {sec:02d}d",
        "hud_phase_planning": "[ PERENCANAAN ]",
        "hud_phase_war": "[ FASE PERANG ]",
        "hud_phase_summary": "[ RINGKASAN ]",
        "hud_coins": "KOIN: {coins}",
        "hud_squad": "KAWAN: {p} | MUSUH: {e}",
        "hud_lang_short": "ID/EN",
        "hud_help_short": "?",
        "btn_fullscreen_enter": "LAYAR PENUH [F11]",
        "btn_fullscreen_exit": "KELUAR FULL [ESC]",
        "hud_fs_enter": "FULL",
        "hud_fs_exit": "KELUAR",

        # Tombol HUD
        "btn_move": "GERAK",
        "btn_attack": "SERANG",
        "btn_cancel": "BATAL",
        "btn_confirm": "KONFIRM",
        "btn_ready_plan": "SIAP / EKSEKUSI FASE PERANG",
        "btn_ready_sum": "LANJUT GILIRAN BERIKUTNYA",
        "btn_ready_war": "LEWATI EKSEKUSI [SPASI]",
        "btn_pen": "Penetration 120k",
        "btn_scope": "Scope 100k",
        "btn_mag": "Magazine 90k",
        "btn_drone": "Scan Drone 80k",

        # Panel & Inspektor HUD
        "hud_inspector": "INSPEKTOR UNIT",
        "hud_inspector_hostile": "INSPEKTOR UNIT (MUSUH)",
        "hud_hp": "HP: {curr} / {max}",
        "hud_stats": "Gerak: {move} | Jarak: {rng}",
        "hud_dmg": "DMG Dasar: {dmg} | AoE: {aoe}",
        "hud_aoe_3x3": "3x3",
        "hud_aoe_single": "Tunggal",
        "hud_order": "Perintah: {cmd}",
        "hud_order_none": "Perintah: Kosong",
        "hud_hostile_locked": "[UNIT MUSUH - TIDAK BISA DIPERINTAH]",
        "hud_no_unit": "Belum ada unit kawan dipilih.",
        "hud_click_hint": "Klik unit di peta untuk melihat info.",
        "hud_manual_target": "TARGET MANUAL (H8 / X,Y 1-24,1-16):",
        "hud_summary_title": "RINGKASAN & KORBAN:",
        "hud_no_casualties": "Belum ada korban tercatat.",
        "hud_queue_title": "ANTREAN PERINTAH:",
        "hud_no_orders": "Belum ada perintah disusun.",
        "hud_shop_title": "TOKO UPGRADE (GUNAKAN KOIN):",
        "hud_bottom_bar": "[Klik Kiri] Pilih Unit | [WASD/Panah] Geser Peta | [ENTER] Konfirm | [ESC/P] Pause | [?] Panduan",

        # Input Koordinat & Label Jangkauan
        "coord_placeholder": "H8 / X,Y...",
        "coord_invalid": "Format salah! Gunakan H8 atau X,Y",
        "coord_target": "Target: {coord}",
        "tag_in_range": "[DALAM JANGKAUAN]",
        "tag_out_range": "[DI LUAR JANGKAUAN]",

        # Pesan Feedback
        "fb_select_move": "Klik petak biru muda untuk tujuan gerak.",
        "fb_select_attack": "Klik petak/ketik koordinat (H8) lalu Konfirm.",
        "fb_order_cleared": "Perintah unit dibatalkan.",
        "fb_select_unit_first": "Pilih unit kawan terlebih dahulu!",
        "fb_invalid_coord": "Masukkan koordinat valid (misal: H8).",
        "fb_executing": "Mengeksekusi perintah secara serentak...",
        "fb_turn_start": "Perencanaan giliran {turn} dimulai.",
        "fb_need_unit_upgrade": "Pilih unit kawan dulu untuk upgrade!",
        "fb_need_coord_drone": "Masukkan koordinat target untuk Scan Drone!",
        "fb_selected_unit": "Memilih {utype} [{uid}].",
        "fb_inspect_enemy": "Memeriksa [Musuh] {utype}.",
        "fb_target_set": "Target diatur ke {coord}. Klik KONFIRM.",

        # Controller & Log Pertempuran
        "ctrl_no_unit": "Belum ada unit dipilih.",
        "ctrl_unreachable": "Koordinat {coord} tidak terjangkau.",
        "ctrl_move_ok": "Perintah gerak diatur ke {coord}.",
        "ctrl_out_bounds": "Koordinat {coord} di luar batas peta.",
        "ctrl_out_range": "Target kejauhan! Jarak {dist} > Maks {max_rng}.",
        "ctrl_attack_ok": "Perintah serang diatur ke {coord}.",
        "ctrl_upg_unknown": "Upgrade tidak dikenal.",
        "ctrl_upg_coins": "Koin kurang. Butuh {cost}, punya {coins}.",
        "ctrl_upg_owned": "Unit sudah memiliki {name}.",
        "ctrl_upg_ok": "Membeli {name} untuk {utype}.",
        "ctrl_drone_coins": "Koin kurang untuk Scan Drone (butuh {cost}).",
        "ctrl_drone_invalid": "Koordinat tidak valid.",
        "ctrl_drone_ok": "Scan Drone dikirim ke {coord}! Area terbuka.",
        "team_player": "Pemain",
        "team_enemy": "Musuh",
        "log_clash": "Bentrok! [{team}] {utype} (-10 HP)",
        "log_hit": "[{atk_team}] {atk} serang [{vic_team}] {vic} (-{dmg} HP) @ {coord}",
        "log_destroyed": "Hancur: [{team}] {utype}",
        "float_dmg": "-{dmg} DMG",
        "float_miss": "MELESET",
        "float_clash": "BENTROK!",

        # Layar Game Over
        "go_rematch": "MAIN LAGI (REMATCH)",
        "go_retry": "COBA LAGI (RETRY)",
        "go_menu": "KEMBALI KE MENU",
        "go_victory_title": "* KEMENANGAN TELAK! *",
        "go_victory_sub": "Seluruh Kekuatan Lawan Telah Dieliminasi",
        "go_defeat_title": "X PASUKAN ANDA KALAH X",
        "go_defeat_sub": "Pasukan Telah Gugur atau Batas Giliran Tercapai",
        "go_report": "LAPORAN PERTEMPURAN",
        "go_stat_turns": "• Jumlah Giliran Bertempur : {turns} Giliran",
        "go_stat_survivors": "• Pasukan Kawan Bertahan   : {survivors} Unit",
        "go_stat_fow": "• Area Medan Terungkap (FoW): {fow}%",
        "go_stat_coins": "• Total Saldo Koin Sisa    : {coins} Koin",
        "go_no_data": "Data sesi pertempuran tidak tersedia.",
        "go_tip": "Tips: Majukan Tank untuk menahan serangan dan intai artileri dengan infanteri!",
    },
}


class Localization:
    """Singleton state holding current UI/log language."""
    _lang: str = "en"

    @classmethod
    def get_lang(cls) -> str:
        return cls._lang

    @classmethod
    def set_lang(cls, lang: str) -> None:
        if lang in SUPPORTED_LANGUAGES:
            cls._lang = lang

    @classmethod
    def toggle_lang(cls) -> str:
        cls._lang = "id" if cls._lang == "en" else "en"
        return cls._lang

    @classmethod
    def tr(cls, key: str, **kwargs) -> str:
        table = _TRANSLATIONS.get(cls._lang, _TRANSLATIONS["en"])
        template = table.get(key, _TRANSLATIONS["en"].get(key, key))
        if kwargs:
            try:
                return template.format(**kwargs)
            except Exception:
                return template
        return template


def t(key: str, **kwargs) -> str:
    """Shortcut helper to fetch translated text for the active language."""
    return Localization.tr(key, **kwargs)
