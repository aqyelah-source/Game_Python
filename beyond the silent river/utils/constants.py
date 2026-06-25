#Screen 
SCREEN_WIDTH  = 960
SCREEN_HEIGHT = 600
FPS           = 60
TITLE         = "Beyond the Silent River"

#Layout
LAND_WIDTH    = 210
RIVER_X1      = LAND_WIDTH
RIVER_X2      = SCREEN_WIDTH - LAND_WIDTH
RIVER_WIDTH   = RIVER_X2 - RIVER_X1
LAND_Y        = 180
LAND_HEIGHT   = SCREEN_HEIGHT - LAND_Y
BOAT_LEFT_X   = RIVER_X1 + 55
BOAT_RIGHT_X  = RIVER_X2 - 55
BOAT_Y        = SCREEN_HEIGHT // 2 + 20
BOAT_SPEED    = 3

#Colours
C_SKY_TOP       = (5,   5,  15)
C_SKY_BOT       = (20,  10, 40)
C_WATER_TOP     = (5,   15, 35)
C_WATER_BOT     = (2,    8, 20)
C_LAND          = (20,  55, 20)
C_LAND_DARK     = (12,  35, 12)
C_GRASS_EDGE    = (15,  75, 15)
C_WHITE         = (255, 255, 255)
C_BLACK         = (0,     0,  0)
C_RED           = (200,  30, 30)
C_BLOOD_RED     = (160,   0,  0)
C_GOLD          = (255, 200, 50)
C_DARK_PANEL    = (10,   5,  25)
C_PANEL_BORDER  = (80,  40, 120)
C_PARTICLE_WIN  = (120, 255, 120)
C_PARTICLE_LOSE = (255,  50,  50)
C_PARTICLE_FOG  = (180, 180, 220)
C_FLASH_3       = (180,  20, 20)
C_FLASH_2       = (180,  90, 10)
C_FLASH_1       = (160, 160,  0)
C_FLASH_MULA    = (200,   0,  0)

#UI Theme
C_PANEL_BG      = (60,  10, 90)       # dark purple panel background
C_PANEL_BORDER2 = (180,  60, 220)     # bright purple/pink border
C_TITLE_RED     = (220,  30,  30)     # red — level title, game over
C_TITLE_GREEN   = (80,  220,  80)     # green — SAVE! / SELAMAT!
C_SUBTITLE      = (220, 180, 255)     # light purple subtitle
C_BODY_WHITE    = (240, 240, 240)     # body text
C_SCORE_GOLD    = (255, 210,  50)     # score total highlight
C_BTN_BG        = (80,  20, 120)      # button background
C_BTN_HOVER_BG  = (120, 40, 180)     # button hover
C_BTN_BORDER    = (200,  80, 240)     # button border
C_BTN_HOVER_BDR = (240, 140, 255)    # button hover border
C_HUD_BG        = (50,   0,  80)      # HUD top bar purple
C_HINT_BTN      = (30,  140,  60)     # hint button green
C_HINT_BTN_HOV  = (50,  180,  80)     # hint button hover
C_HINT_PANEL_BG = (40,  20,  60)      # hint panel bg
C_HINT_TITLE    = (255, 210,  50)     # hint title yellow
C_WARNING       = (255, 200,  50)     # warning text yellow

#Character Colours
C_USTAZ         = (160, 100, 200)
C_POCONG        = (230, 230, 230)
C_BUDAK         = (210, 170, 110)
C_TOK_BATIN     = (139,  90,  43)
C_BUNIAN        = (100, 200, 180)
C_HARIMAU       = (220, 140,  30)
C_BUDAK_SESAT   = (200, 160, 110)
C_USTAZ3        = (160, 100, 200)
C_PENYEWA       = (180, 140, 100)
C_PENJAGA       = (80,  120,  80)
C_NENEK         = (160, 140, 180)
C_HANTU_RAYA    = (80,   50, 120)

#Boat
BOAT_CAPACITY = {1: 1, 2: 1, 3: 2}

#Countdown
COUNTDOWN_DURATION = 60
COUNTDOWN_STEPS    = [
    ("3", C_FLASH_3),
    ("2", C_FLASH_2),
    ("1", C_FLASH_1),
    ("MULA!", C_FLASH_MULA),
]

#Scoring 
SCORE_BASE          = 100
SCORE_PER_MOVE      = 5
SCORE_TIME_BONUS_50 = 20
SCORE_TIME_BONUS_25 = 10
HINT_MAX            = 2     # max hint uses per full game

# Level Config
LEVEL_CONFIG = {
    1: {
        "name_en"      : "Level 1: Haunted Village",
        "name_bm"      : "Tahap 1: Kampung Berhantu",
        "subtitle_en"  : "One night, a small village is shaken by the appearance of Pocong...",
        "subtitle_bm"  : "Pada suatu malam, sebuah kampung kecil digemparkan dengan kemunculan Pocong...",
        "story_en"     : (
            "One night, a small village is shaken by the appearance of Pocong who often "
            "disturbs the residents. A village boy is trapped near a haunted area and "
            "dares not go home alone. Ustaz is called to help bring the boy to safety. "
            "However, Pocong cannot be left alone with the village boy without supervision. "
            "Help Ustaz bring all the characters to the other side safely before time runs out!"
        ),
        "story_bm"     : (
            "Pada suatu malam, sebuah kampung kecil digemparkan dengan kemunculan Pocong "
            "yang sering mengganggu penduduk. Seorang budak kampung terperangkap "
            "berhampiran kawasan berhantu dan tidak berani pulang sendirian. Ustaz dipanggil "
            "untuk membantu membawa budak tersebut ke tempat yang selamat. Namun, "
            "Pocong tidak boleh dibiarkan berdua dengan budak kampung tanpa pengawasan. "
            "Bantu Ustaz membawa semua watak ke seberang dengan selamat sebelum masa tamat!"
        ),
        "timer"        : 30,
        "boat_capacity": 1,
        "ferryman"     : "Ustaz",
        "ferryman_label": {"en": "Ustaz", "bm": "Ustaz"},
        "entities"     : ["Ustaz", "Pocong", "BudakKampung"],
        "conflicts"    : [("Pocong", "BudakKampung")],
        "conflict_messages": {
            ("Pocong", "BudakKampung"): {
                "en": "BudakKampung was too frightened when left alone with Pocong without Ustaz's supervision. He failed to save himself from the disturbance.",
                "bm": "Budak Kampung terlalu ketakutan apabila ditinggalkan bersama Pocong tanpa pengawasan Ustaz. Dia gagal menyelamatkan diri daripada gangguan tersebut.",
            },
        },
        "hint_en"      : "Sometimes the people who need protection the most need to be saved first. Think about who shouldn't be left alone with the threats that exist.",
        "hint_bm"      : "Kadangkala orang yang paling memerlukan perlindungan perlu diselamatkan terlebih dahulu. Fikirkan siapa yang tidak boleh ditinggalkan bersendirian dengan ancaman yang ada.",
        "win_en"       : "Congratulations! Ustaz successfully brought all the characters to safety and the Haunted Village returned to peace.",
        "win_bm"       : "Tahniah! Ustaz berjaya membawa semua watak ke tempat yang selamat dan Kampung Berhantu kembali aman.",

    },
    2: {
        "name_en"      : "Level 2: The Forbidden Forest",
        "name_bm"      : "Tahap 2: Hutan Larangan",
        "subtitle_en"  : "A boy gets lost while looking for his way home after entering the Forbidden Forest...",
        "subtitle_bm"  : "Seorang budak sesat ketika mencari jalan pulang selepas memasuki Hutan Larangan...",
        "story_en"     : (
            "A girl gets lost while looking for her way home after entering the Forbidden "
            "Forest. In the forest live Bunian who likes to kidnap people and a Tiger who is "
            "hunting for prey. Tok Batin, an experienced forest guard, must save the girl "
            "and lead everyone out of the dangerous area. Make sure the lost girl is not "
            "left with Bunian or Tiger without Tok Batin's supervision."
        ),
        "story_bm"     : (
            "Seorang budak sesat ketika mencari jalan pulang selepas memasuki Hutan "
            "Larangan. Di dalam hutan itu tinggal Bunian yang suka menculik manusia serta "
            "seekor Harimau yang sedang memburu mangsa. Tok Batin, penjaga hutan yang "
            "berpengalaman, mesti menyelamatkan budak tersebut dan membawa semua pihak "
            "keluar dari kawasan berbahaya. Pastikan budak sesat tidak ditinggalkan bersama "
            "Bunian atau Harimau tanpa pengawasan Tok Batin."
        ),
        "timer"        : 50,
        "boat_capacity": 1,
        "ferryman"     : "TokBatin",
        "ferryman_label": {"en": "Tok Batin", "bm": "Tok Batin"},
        "entities"     : ["TokBatin", "BudakSesat", "Bunian", "Harimau"],
        "conflicts"    : [
            ("Bunian",  "BudakSesat"),
            ("Harimau", "BudakSesat"),
        ],
        "conflict_messages": {
            ("Bunian", "BudakSesat"): {
                "en": "Bunian have taken the Lost Boy to their realm. No one can find him again.",
                "bm": "Bunian telah membawa Budak Sesat ke alam mereka. Tiada siapa yang dapat menemuinya lagi.",
            },
            ("Harimau", "BudakSesat"): {
                "en": "A hungry tiger attacks the Lost Boy. The mission to rescue the victim has failed.",
                "bm": "Harimau yang kelaparan menyerang Budak Sesat. Misi menyelamatkan mangsa telah gagal.",
            },
        },
        "hint_en"      : "Not all forest dwellers are a threat to each other. Pay close attention to who is truly in danger when left unattended.",
        "hint_bm"      : "Tidak semua penghuni hutan saling mengancam antara satu sama lain. Perhatikan dengan teliti siapa yang benar-benar berada dalam bahaya apabila ditinggalkan tanpa pengawasan.",
        "win_en"       : "Congratulations! Tok Batin managed to save all the inhabitants of the Forbidden Forest before danger befalls them.",
        "win_bm"       : "Tahniah! Tok Batin berjaya menyelamatkan semua penghuni Hutan Larangan sebelum bahaya menimpa mereka.",
    },
    3: {
        "name_en"      : "Level 3: Abandoned House",
        "name_bm"      : "Tahap 3: Rumah Pusaka",
        "subtitle_en"  : "A new tenant moves into an old, abandoned house...",
        "subtitle_bm"  : "Seorang penyewa baru berpindah ke sebuah rumah pusaka yang telah lama ditinggalkan...",
        "story_en"     : (
            "A new tenant moves into an old, abandoned house. At first, everything seems "
            "normal, but every night he begins to be disturbed by a mysterious old woman "
            "who often appears around the house. Things get even scarier when the Ghost "
            "that inhabits the house also appears. Unable to deal with the disturbance alone, "
            "the tenant calls the Housekeeper, who then brings in an Ustaz to help control "
            "the situation. Help the Ustaz move all the characters to a safer place before "
            "the disturbance becomes more dangerous!"
        ),
        "story_bm"     : (
            "Seorang penyewa baru berpindah ke sebuah rumah pusaka yang telah lama "
            "ditinggalkan. Pada mulanya semuanya kelihatan normal, namun setiap malam dia mula "
            "diganggu oleh Nenek Tua Misteri yang sering muncul di sekitar rumah. Keadaan "
            "menjadi semakin menakutkan apabila Hantu Raya yang menghuni rumah tersebut turut "
            "menampakkan diri. Tidak mampu menghadapi gangguan tersebut seorang diri, "
            "penyewa itu menghubungi Penjaga Rumah, yang kemudiannya membawa seorang "
            "Ustaz untuk membantu mengawal keadaan. Bantu Ustaz memindahkan semua watak ke "
            "tempat yang lebih selamat sebelum gangguan menjadi semakin berbahaya!"
        ),
        "timer"        : 60,
        "boat_capacity": 2,
        "ferryman"     : "Ustaz",
        "ferryman_label": {"en": "Ustaz", "bm": "Ustaz"},
        "entities"     : ["Ustaz", "Penyewa", "PenjagaRumah", "NenekTua", "HantuRaya"],
        "conflicts"    : [
            ("NenekTua",  "Penyewa"),
            ("HantuRaya", "Penyewa"),
            ("NenekTua",  "PenjagaRumah"),
            ("HantuRaya", "PenjagaRumah"),
        ],
        "conflict_messages": {
            ("NenekTua", "Penyewa"): {
                "en": "The Mysterious Old Woman successfully deceives the New Tenant. He is lost in the mystery of the ancestral home and cannot be saved.",
                "bm": "Nenek Tua Misteri berjaya memperdaya Penyewa Baru. Dia hilang dalam misteri rumah pusaka dan tidak dapat diselamatkan.",
            },
            ("HantuRaya", "Penyewa"): {
                "en": "Hantu Raya is disturbing and taking over the New Tenant. The disturbance becomes too strong to control.",
                "bm": "Hantu Raya mengganggu dan menguasai Penyewa Baru. Gangguan menjadi terlalu kuat untuk dikawal.",
            },
            ("NenekTua", "PenjagaRumah"): {
                "en": "The Housekeeper falls victim to the Mysterious Old Granny's interference and is no longer able to help solve the mystery of the abandoned house.",
                "bm": "Penjaga Rumah menjadi mangsa gangguan Nenek Tua Misteri dan tidak lagi mampu membantu menyelesaikan misteri rumah pusaka.",
            },
            ("HantuRaya", "PenjagaRumah"): {
                "en": "Hantu Raya attacks the Housekeeper and causes the evacuation mission to fail.",
                "bm": "Hantu Raya menyerang Penjaga Rumah dan menyebabkan misi pemindahan gagal.",
            },
        },
        "hint_en"      : "This abandoned house holds more secrets than the previous location. To face the increasingly strong disturbances, Ustaz comes with different preparations than usual. look at bot",
        "hint_bm"      : "Rumah pusaka ini menyimpan lebih banyak rahsia berbanding lokasi sebelumnya. Untuk menghadapi gangguan yang semakin kuat, Ustaz datang dengan persediaan yang berbeza daripada biasa. Tengok bot",
        "win_en"       : "Congratulations! The Mystery of the Abandoned house has been successfully solved. All characters have been safely evacuated and the disturbance has been stopped.",
        "win_bm"       : "Tahniah! Misteri Rumah Pusaka berjaya diselesaikan. Semua watak telah dipindahkan dengan selamat dan gangguan berjaya dihentikan.",
    },
}

#Conflict pair key lookup
CONFLICT_PAIR_KEYS = {
    ("Pocong",       "BudakKampung") : ("Pocong",      "BudakKampung"),
    ("BudakKampung", "Pocong")       : ("Pocong",      "BudakKampung"),
    ("Bunian",       "BudakSesat")   : ("Bunian",      "BudakSesat"),
    ("BudakSesat",   "Bunian")       : ("Bunian",      "BudakSesat"),
    ("Harimau",      "BudakSesat")   : ("Harimau",     "BudakSesat"),
    ("BudakSesat",   "Harimau")      : ("Harimau",     "BudakSesat"),
    ("NenekTua",     "Penyewa")      : ("NenekTua",    "Penyewa"),
    ("Penyewa",      "NenekTua")     : ("NenekTua",    "Penyewa"),
    ("HantuRaya",    "Penyewa")      : ("HantuRaya",   "Penyewa"),
    ("Penyewa",      "HantuRaya")    : ("HantuRaya",   "Penyewa"),
    ("NenekTua",     "PenjagaRumah") : ("NenekTua",    "PenjagaRumah"),
    ("PenjagaRumah", "NenekTua")     : ("NenekTua",    "PenjagaRumah"),
    ("HantuRaya",    "PenjagaRumah") : ("HantuRaya",   "PenjagaRumah"),
    ("PenjagaRumah", "HantuRaya")    : ("HantuRaya",   "PenjagaRumah"),
}

#Display names
DISPLAY_NAMES = {
    "Ustaz"       : {"en": "Ustaz",        "bm": "Ustaz"},
    "Pocong"      : {"en": "Pocong",       "bm": "Pocong"},
    "BudakKampung": {"en": "Villager",     "bm": "Budak Kampung"},
    "TokBatin"    : {"en": "Tok Batin",    "bm": "Tok Batin"},
    "BudakSesat"  : {"en": "Lost Girl",     "bm": "Budak Sesat"},
    "Bunian"      : {"en": "Bunian",       "bm": "Bunian"},
    "Harimau"     : {"en": "Tiger",        "bm": "Harimau"},
    "Penyewa"     : {"en": "Tenant",       "bm": "Penyewa"},
    "PenjagaRumah": {"en": "Housekeeper",  "bm": "Tuan Rumah"},
    "NenekTua"    : {"en": "Old Woman",    "bm": "Nenek Penunggu"},
    "HantuRaya"   : {"en": "Hantu Raya",   "bm": "Hantu Raya"},
}

#Bilingual UI Strings
TEXT = {
    "menu_title"        : {"en": "BEYOND THE SILENT RIVER",    "bm": "BEYOND THE SILENT RIVER"},
    "menu_subtitle"     : {"en": "Crossing Into the Unknown",  "bm": "Crossing Into the Unknown"},
    "menu_start"        : {"en": "Start Game",                 "bm": "Mulakan Permainan"},
    "menu_instructions" : {"en": "Instructions",               "bm": "Arahan"},
    "menu_language"     : {"en": "Language: EN → BM",          "bm": "Bahasa: BM → EN"},
    "menu_exit"         : {"en": "Exit",                       "bm": "Keluar"},
    "hud_moves"         : {"en": "Move",                       "bm": "Gerakan"},
    "hud_time"          : {"en": "Time",                       "bm": "Masa"},
    "hud_sail"          : {"en": "SAIL",                       "bm": "BELAYAR"},
    "hud_sailing"       : {"en": "Sailing...",                 "bm": "Belayar..."},
    "hud_hint"          : {"en": "Hint",                       "bm": "Petunjuk"},
    "hud_pause"         : {"en": "PAUSED",                     "bm": "DIJEDA"},
    "hud_resume"        : {"en": "Press P to Resume",          "bm": "Tekan P untuk Teruskan"},
    "hud_restart"       : {"en": "Press R to Restart",         "bm": "Tekan R untuk Mula Semula"},
    "hud_menu"          : {"en": "Press M for Menu",           "bm": "Tekan M untuk Menu"},
    "win_title"         : {"en": "SAVE !",                     "bm": "SELAMAT !"},
    "lose_title"        : {"en": "Game Over",                  "bm": "Permainan Tamat"},
    "lose_time"         : {"en": "You ran out of time!",       "bm": "Masa telah tamat!"},
    "next_level"        : {"en": "Next Level",                 "bm": "Tahap Seterusnya"},
    "see_results"       : {"en": "See Results →",              "bm": "Lihat Keputusan →"},
    "retry"             : {"en": "Retry Again",                "bm": "Main Semula"},
    "main_menu"         : {"en": "Main Menu",                  "bm": "Menu Utama"},
    "final_title"       : {"en": "SAVE !",                     "bm": "SELAMAT !"},
    "final_sub"         : {"en": "You crossed Beyond the Silent River!", "bm": "Anda berjaya menyeberangi Sungai Senyap!"},
    "play_again"        : {"en": "Play Again",                 "bm": "Main Semula"},
    "inst_title"        : {"en": "How to play",                "bm": "Cara bermain"},
    "ferryman_label"    : {"en": "Ferryman",                   "bm": "Pendayung bot"},
    "score_base"        : {"en": "Base Score",                 "bm": "Skor Asas"},
    "score_bonus"       : {"en": "Time Bonus",                 "bm": "Bonus Masa"},
    "score_total"       : {"en": "Level Total",                "bm": "Tahap Jumlah"},
    "inst_lines_en": [
        "Help the ferryman bring all characters safely across the river.",
        "Only the ferryman can operate the boat.",
        "",
        "Controls:",
        "  Double click entity  →  Select to board the boat",
        "  SPACE / Click SAIL   →  Cross the river",
        "  Click entity on boat →  Unload back to shore",
        "  H  →  Show / Hide hint",
        "  P  →  Pause / Resume",
        "  R  →  Restart level",
        "  M  →  Return to main menu",
        "  L  →  Toggle language",
        "",
        "WARNING: Never leave dangerous entities alone without the ferryman",
    ],
    "inst_lines_bm": [
        "Bantu ahli feri membawa semua watak dengan selamat menyeberangi sungai.",
        "Hanya feri yang boleh mengendalikan bot.",
        "",
        "Kawalan:",
        "  Klik entiti dua kali  →  Pilih untuk menaiki bot",
        "  RUANG / Klik SAIL     →  Menyeberangi sungai",
        "  Klik entiti di atas bot → Punggah kembali ke pantai",
        "  H  →  Tunjukkan / Sembunyikan petunjuk",
        "  P  →  Jeda / Sambung semula",
        "  R  →  Mulakan semula tahap",
        "  M  →  Kembali ke menu utama",
        "  L  →  Togol bahasa",
        "",
        "AMARAN: Jangan biarkan entiti berbahaya bersendirian tanpa pemandu feri",
    ],
}