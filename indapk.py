# ============================================
# BOT TELEGRAM
# ============================================
import os
import re
import io
import json
import math
import base64
import asyncio
import logging
import traceback
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Tuple
from html import escape
from telegram.ext import CallbackContext, ContextTypes
import aiohttp
from datetime import datetime, timezone
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CallbackQueryHandler
import math
from urllib.parse import urlparse
import requests
from PIL import Image
from telegram import (
    Update,
    InputMediaPhoto,
    InputMediaDocument,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackContext,
    ContextTypes,
    filters,
)
from typing import Any

# ============================================
# BOT CONFIGURATION (copied from your partial file) ASD
# ============================================
TOKEN = "7956365874:AAGNijZ_7NOJOAaQk2n0xuu-HaNH1rtQVGs"
# Map WA admin numbers to Telegram user IDs or keep numeric entries; we treat them as numeric IDs in TG
ADMIN_IDS = {628984457646: "Alfina", 6282286344446: "AnggaPutraJN", 1172835542: "AdminX"}
BOT_NAME = "INDapkBot"
OWNER_NAME = "AnggaPutraJN"
VERSION = "1.0.0"

# API URLs (same format as your WhatsApp bot). If these are obfuscated, replace with real URLs.
USER_API_URL = "https://script.google.com/macros/s/AKfycbweRCcVmuWrz2gpvIanBqeIsyubAUgOjSssHhnXBW3WUiOu9QbNeUq-y4-9Ps6BuQ8L/exec";
GAME_API_URL = "https://script.google.com/macros/s/AKfycbx_kPMeDtkBw0CjNh9jfoTcH5Nr0mSnTi1R42WVK0KvPWzHI3jvVp8PFRaTBas9nLnZ6w/exec";
APKSGI_API_URL = "https://script.google.com/macros/s/AKfycbyEs1aAA04pv7teozEtBc8cafX_wghPenjpBT_V9LQRl6f9Mk34n4mcDYUW9iWYLd-p/exec";
REQUEST_GAME_API_URL = "https://script.google.com/macros/s/AKfycbzc1WBpa0gaNx2o9kZQxVZ-FvBpEBl68fduUZyB0Nwmn3M24MstLDwAkHPBXXupvpMi/exec";
# Pricing (parity with index.js)
PRICING = {
    "KEY": 1000,
    "DIRECT_LINK": 3000,
    "APKSGI_DIRECT": 2000,
    "PREMIUM_STATUS": "Premium",
}

PREMIUM_PRICING = {
    "ONE_MONTH": 50000,
    "TWO_MONTHS": 90000,
    "DURATION_1": 1,  # months
    "DURATION_2": 2,  # months
}

EMULATOR_PLATFORMS = {
    "1": "Switch",
    "2": "PS2",
    "3": "PS Vita",
    "4": "PSP",
    "5": "Wii",
    "6": "PC",
}

# Group/auto-share settings
TARGET_GROUP_ID = -1001853944390   # INDapk (Group) - untuk auto message
AUTO_MESSAGE_INTERVAL = 30 * 60  # seconds

TARGET_CHANNEL_ID = [
    -1001412305625,  # Forum Game Android Offline( FGAO ) (Group)
    -1001510274175,  # INDapk (Channel)
]



TARGET_APKSGI_GROUPID = [
    -1001899475363,  # APKsgi
    -1001853944390,  # INDapk
]

last_auto_message_id = None

# Auto share configuration
AUTO_SHARE_ENABLED = True  # Set False untuk disable auto share
AUTO_SHARE_CHECK_INTERVAL = 300  # 5 menit dalam detik
AUTO_SHARE_BATCH_SIZE = 3  # Maksimal 3 game per batch untuk menghindari spam
AUTO_SHARE_DELAY_BETWEEN_GAMES = 2  # Delay 2 detik antar game dalam batch


# Files
SHARED_GAMES_FILE = "shared_games.json"
LAST_CHECKED_GAMES_FILE = "last_checked_games.json"
GAME_SOON_FILE = "Game_Soon.json"
# Load last checked games state
try:
    with open(LAST_CHECKED_GAMES_FILE, "r", encoding="utf-8") as f:
        last_checked_games: Set[str] = set(json.load(f))
except Exception:
    last_checked_games = set()

QRIS_IMAGE_PATH = "qris.jpg"


# ===== APKSGI autoshares (files) =====
APKSGI_LAST_CHECKED_FILE = "apksgi_last_checked.json"
SHARED_APKSGI_FILE = "shared_apksgi.json"
APKSGI_IMG_STATE_FILE = "apksgi_img_state.json"
apksgi_img_enabled: bool = True  # default ON



def load_apksgi_img_state():
    global apksgi_img_enabled
    try:
        with open(APKSGI_IMG_STATE_FILE, "r", encoding="utf-8") as f:
            j = json.load(f)
            apksgi_img_enabled = bool(j.get("enabled", True))
    except Exception:
        apksgi_img_enabled = True  # fallback ON

def save_apksgi_img_state():
    try:
        with open(APKSGI_IMG_STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"enabled": bool(apksgi_img_enabled)}, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save IMG state: {e}")

# panggil saat boot
load_apksgi_img_state()

try:
    with open(SHARED_APKSGI_FILE, "r", encoding="utf-8") as f:
        apksgi_shared_ids: Set[str] = set(json.load(f))
except Exception:
    apksgi_shared_ids: Set[str] = set()

def save_apksgi_shared():
    try:
        with open(SHARED_APKSGI_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(list(apksgi_shared_ids)), f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save shared APKSGI games: {e}")

# ============================================
# LOGGING CONFIGURATION 
# ============================================
logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.WARNING,  # Ubah dari INFO ke WARNING untuk mengurangi log
    handlers=[
        logging.StreamHandler(),  # Console output
    ]
)
logger = logging.getLogger("telegram-bot")
logger.setLevel(logging.INFO)  # Bot logger tetap INFO

# Tambahkan logger khusus untuk user activity
user_logger = logging.getLogger("user-activity")
user_logger.setLevel(logging.INFO)

# Handler khusus untuk user activity dengan format sederhana
user_handler = logging.StreamHandler()
user_handler.setFormatter(logging.Formatter("%(asctime)s - USER: %(message)s", "%H:%M:%S"))
user_logger.addHandler(user_handler)
user_logger.propagate = False  # Jangan forward ke parent logger

# ============================================
# STATE
# ============================================
# User/session states
registration_states: Dict[int, Dict] = {}
topup_states: Dict[int, Dict] = {}
admin_approval_states: Dict[int, Dict] = {}
get_key_states: Dict[int, Dict] = {}
get_link_states: Dict[int, Dict] = {}
download_choices: Dict[int, Dict] = {}
premium_choices: Dict[int, Dict] = {}
premium_confirm_states: Dict[int, Dict] = {}
request_game_states: Dict[int, Dict] = {}
reqdone_details_states: Dict[int, Dict] = {}
reqdone_states: Dict[int, Dict] = {}
broadcast_states: Dict[int, Dict] = {}
game_pagination_state: Dict[int, Dict] = {}
addsoon_states: Dict[int, Dict] = {}
donesoon_states: Dict[int, Dict] = {}
deletesoon_states: Dict[int, Dict] = {}
apksgi_pages_state: Dict[int, Dict] = {}
apksgi_download_states: Dict[int, Dict] = {}
apksgi_link_confirm_states: Dict[int, Dict] = {}
request_pagination_state: Dict[int, Dict] = {}

TELEGRAM_CAPTION_LIMIT = 1024


# Schedules & group tracking
group_settings: Dict[int, Dict] = {}  # {group_id: {"enabled": bool, "welcome": str}}
seen_groups: Set[int] = set()

# History of shared games (IDs)
try:
    with open(SHARED_GAMES_FILE, "r", encoding="utf-8") as f:
        shared_game_history: Set[str] = set(json.load(f))
except Exception:
    shared_game_history = set()
try:
    with open(GAME_SOON_FILE, "r", encoding="utf-8") as f:
        game_soon_data: List[Dict] = json.load(f)
except Exception:
    game_soon_data = []

# ============================================
# HELPERS
# ============================================
def now_utc() -> datetime:
    return datetime.utcnow()

def get_current_time() -> str:
    return now_utc().strftime("%Y-%m-%d %H:%M:%S UTC")

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

def format_price(value: int) -> str:
    return f"Rp {value:,}".replace(",", ".")

def normalize_wa_number(s: str) -> str:
    return "".join(filter(str.isdigit, s or ""))

def extract_base_game_name(name: str) -> str:
    """
    Ambil 'nama dasar' game tanpa platform (APK/PC/...), tanpa token format,
    dan TANPA tag versi di ujung nama seperti [v0.8], (v1.0), [042.0], [Final], [Beta], dll.
    """
    if not name:
        return ""
    base = name

    # buang token format/platform yang kadang nempel
    patterns = [
        r"\b(APK|NoNpdrm|CHD|ISO|CSO|CISO|RVZ|WBFS|TEXTURE|BIN|RAR|NSP(?:\s*Part)?|XCI(?:\s*Part)?)\b",
        r"\b(Android|Vita3k|PSP|PS2|Switch|Wii|Nintendo\s*Switch|PlayStation\s*Portable|PlayStation\s*2|PC)\b",
    ]
    for p in patterns:
        base = re.sub(p, "", base, flags=re.IGNORECASE).strip()

    # buang tag versi yang berada DI UJUNG (dalam [] atau ())
    version_tail = r"""
        \s*
        [\(\[]\s*
        (?:
            v?\d[\w\.\-]*   # v0.7 / 1.2.3 / 042.0 / v1.0-final
            | final | beta | alpha
        )
        \s*[\)\]]
        \s*$               # hanya di ekor
    """
    base = re.sub(version_tail, "", base, flags=re.IGNORECASE | re.VERBOSE)

    # rapikan spasi ganda
    base = re.sub(r"\s{2,}", " ", base).strip()
    return base

def detect_file_format(name: str) -> str:
    if not name:
        return "Unknown"
    if re.search(r"\bXCI\s+Part\b", name, re.I):
        return "XCI Part"
    if re.search(r"\bNSP\s+Part\b", name, re.I):
        return "NSP Part"
    if re.search(r"\bXCI\b", name, re.I):
        return "XCI"
    if re.search(r"\bNSP\b", name, re.I):
        return "NSP"
    if re.search(r"\bCHD\b", name, re.I):
        return "CHD"
    if re.search(r"\bISO\b", name, re.I):
        return "ISO"
    if re.search(r"\bCSO\b", name, re.I):
        return "CSO"
    if re.search(r"\bCISO\b", name, re.I):
        return "CISO"
    if re.search(r"\bRVZ\b", name, re.I):
        return "RVZ"
    if re.search(r"\bWBFS\b", name, re.I):
        return "WBFS"
    if re.search(r"\bTEXTURE\b", name, re.I):
        return "TEXTURE"
    if re.search(r"\bBIN\b", name, re.I):
        return "BIN"
    if re.search(r"\bRAR\b", name, re.I):
        return "RAR"
    if re.search(r"\bNoNpdrm\b", name, re.I):
        return "NoNpdrm"
    if re.search(r"\bAPK\b", name, re.I):
        return "APK"
    return "Unknown"

def detect_game_platform(name: str) -> str:
    n = (name or "").lower()
    if re.search(r"ps\s*vita|vita3k|playstation\s*vita|\bvita\b", n):
        return "PS Vita"
    if re.search(r"android|apk|mobile", n):
        return "Android"
    if re.search(r"\bpsp\b|playstation\s*portable", n):
        return "PSP"
    if re.search(r"\bwii\b", n):
        return "Wii"
    if re.search(r"\bps2\b|playstation\s*2|playstation\s*ii", n):
        return "PS2"
    if re.search(r"switch|nsw|nintendo", n):
        return "Switch"
    return "Other"

def create_game_web_link(game_name: str) -> str:
    safe = (game_name or "").lower()
    for ch in [' ', '/', '\\', ':', '*', '?', '"', '<', '>', '|']:
        safe = safe.replace(ch, '+' if ch == ' ' else '')
    return f"https://www.indapk.com/?s={safe}"

def save_game_soon_data():
    """Simpan data game soon ke file JSON"""
    try:
        with open(GAME_SOON_FILE, "w", encoding="utf-8") as f:
            json.dump(game_soon_data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        logger.error(f"Error saving game soon data: {e}")


async def send_selection_with_image(update: Update, context: ContextTypes.DEFAULT_TYPE, caption: str, game_id: str, j: Dict):
    """
    Kirim foto+caption (satu pesan) bila memungkinkan; jika tidak, kirim teks saja.
    Return: List[telegram.Message] dari pesan yang terkirim (dipakai untuk auto-delete saat user memilih).
    """
    sent = []
    try:
        # pakai helper yang sudah ada sebelumnya
        screenshot_url = await find_screenshot_for_game(game_id, j)
        if screenshot_url and caption and len(caption) <= TELEGRAM_CAPTION_LIMIT:
            m = await context.bot.send_photo(
                chat_id=update.effective_chat.id,
                photo=screenshot_url,
                caption=caption,
                parse_mode="Markdown"
            )
            sent.append(m)
            return sent
    except Exception as e:
        logger.warning(f"send_selection_with_image: gagal kirim foto, fallback teks. Err={e}")

    # fallback: kirim teks biasa
    m = await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=caption,
        parse_mode="Markdown",
        disable_web_page_preview=True
    )
    sent.append(m)
    return sent

def extract_screenshot_from_game_response(j: Dict) -> Optional[str]:
    """
    Ambil URL screenshot dari response get_game_data():
    - Prioritas: j['data']['screenshot_url'] atau 'screenshot'
    - Cadangan: salah satu dari j['data']['links'][i]['screenshot_url'] / 'screenshot'
    Return None jika tidak ada / bukan http(s).
    """
    try:
        data = j.get("data", {}) if isinstance(j, dict) else {}
        url = (data.get("screenshot_url") or data.get("screenshot") or "").strip()
        if url and url.lower().startswith("http"):
            return url
        for ln in data.get("links", []) or []:
            u = (ln.get("screenshot_url") or ln.get("screenshot") or "").strip()
            if u and u.lower().startswith("http"):
                return u
    except Exception:
        pass
    return None

async def find_screenshot_for_game(game_id: str, j: Dict) -> Optional[str]:
    """
    Cari screenshot untuk satu game:
    1) dari response get_game_data()
    2) fallback: cari di listAll (get_all_games) by game_id
    3) fallback: cocokkan nama dasar (base name)
    """
    # 1) langsung dari response detail
    direct = extract_screenshot_from_game_response(j)
    if direct:
        return direct

    try:
        all_games = await get_all_games()
        # 2) match by game_id
        for g in all_games:
            if str(g.get("game_id")) == game_id:
                u = (g.get("screenshot_url") or g.get("screenshot") or "").strip()
                if u and u.lower().startswith("http"):
                    return u
        # 3) match by base name
        data = j.get("data", {})
        name = ""
        if data.get("links"):
            name = data["links"][0].get("nama_game", "")
        base = extract_base_game_name(name)
        if base:
            b = base.lower()
            for g in all_games:
                nm = (g.get("nama_game") or "").lower()
                if b in nm:
                    u = (g.get("screenshot_url") or g.get("screenshot") or "").strip()
                    if u and u.lower().startswith("http"):
                        return u
    except Exception:
        pass
    return None

def pick_group_screenshot(games_group: List[Dict]) -> Optional[str]:
    """Pilih satu screenshot dari kumpulan varian game (jika ada)."""
    for g in games_group:
        u = (g.get("screenshot_url") or g.get("screenshot") or "").strip()
        if u and u.lower().startswith("http"):
            return u
    return None

def shrink_caption_to_fit(text: str, limit: int = 1024) -> str:
    """
    Paksa caption agar <= limit:
    1) Hapus blok '🤖 Bot Commands: ...'
    2) Hapus blok '🎮 Cara Akses Game ...'
    3) Hapus blok '📌 Catatan Penting ...'
    4) Rapatkan newline, lalu hard-trim jika masih > limit
    """
    import re
    if len(text) <= limit:
        return text

    # 1) Buang Bot Commands
    text = re.sub(r"\n?🤖 Bot Commands:.*", "", text, flags=re.S)
    if len(text) <= limit:
        return text

    # 2) Buang Cara Akses
    text = re.sub(r"\n?🎮 Cara Akses.*?(?=\Z|\n🤖|\n$)", "", text, flags=re.S)
    if len(text) <= limit:
        return text

    # 3) Buang Catatan Penting
    text = re.sub(r"\n?📌 Catatan Penting .*?(?=\n🎮|\Z)", "", text, flags=re.S)
    if len(text) <= limit:
        return text

    # 4) Rapatkan newline
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) <= limit:
        return text

    # Hard-trim terakhir
    return (text[: limit - 3] + "...")


def generate_auto_message_with_soon(soon_games=None, bot_username="@INDapkBot"):
    """
    Menghasilkan pesan auto-broadcast dengan bagian 'SOON' opsional.
    - soon_games: list[str] berisi judul game yang akan rilis/ditambahkan.
    - bot_username: username bot Telegram (mis. "@INDapkBot").
    Return: str
    """
    soon_games = soon_games or []

    lines = [
        "⚡️ DOWNLOAD & REQUEST TANPA IKLAN — GUNAKAN BOT (CHAT PRIBADI) ⚡️",
        "",
        "📢 FITUR BARU:",
        "   • /apksgi — List Game 18+",
        "   • /downloadapksgi 1234  (ID bisa dilihat di list game apksgi) — Download game dan cek detail game",
        "",
        "",
        "🤖 Cara Penggunaan:",
        f"1) Chat bot di privat: {bot_username}",
        "2) Daftar lebih dulu: /daftar  atau  /register",
        "3) Cek list game (tersedia beberapa kategori):",
        "   • /switch  — List Game Switch",
        "   • /psp     — List Game PSP",
        "   • /ps2     — List Game PS2",
        "   • /psvita  — List Game PSVita",
        "   • /android — List Game Android",
        "   • /wii     — List Game Wii",
        "4) Download game: /download ID_GAME",
        "   Contoh: /download 1234  (ID bisa dilihat di list game)",
        "5) Lihat update terbaru (lebih cepat dari web): /terbaru",
        "6) Request game: /requestgame  (ikuti instruksi bot)",
        "",
        "📌 Catatan Penting:",
        "• Jika game belum muncul di web, coba lewat bot — biasanya update lebih cepat.",
        "• Gunakan perintah /getkey ID_GAME untuk mengambil key bila dibutuhkan.\n",
        "• BERLANGGANAN DI BOT UNTUK AKSES SEMUA FITUR GRATIS DAN TANPA IKLAN",
    ]

    # Bagian SOON (opsional)
    lines.append("")
    lines.append("🚀 SOON (Segera Hadir):")
    if soon_games:
        for i, g in enumerate(soon_games, 1):
            lines.append(f"• {i}. {g}")
    else:
        lines.append("• (akan muncul otomatis di sini bila ada daftar “soon”)")

    lines.extend([
        "",
        "❓ Butuh bantuan? Hubungi admin: @indapkweb",
        "Selamat bermain! 🎮✨",
    ])

    return "\n".join(lines)


async def job_cleanup_expired_states(context: CallbackContext):
    try:
        cleanup_expired_states()  # fungsi ini tetap sinkron, tidak masalah
    except Exception as e:
        logger.exception(f"Error in job_cleanup_expired_states: {e}")

def cleanup_expired_states():
    """Cleanup expired states to prevent memory leaks"""
    current_time = datetime.utcnow().timestamp()
    
    # Cleanup request game states (2 minutes timeout)
    expired_request_states = [
        user_id for user_id, state in request_game_states.items()
        if current_time - state.get("timer", 0) > 120
    ]
    for user_id in expired_request_states:
        request_game_states.pop(user_id, None)
    
    # Cleanup reqdone detail states (5 minutes timeout)
    expired_reqdone_states = [
        user_id for user_id, state in reqdone_details_states.items()
        if current_time - state.get("start", 0) > 300
    ]
    for user_id in expired_reqdone_states:
        reqdone_details_states.pop(user_id, None)
    
    # Cleanup admin approval states (15 minutes timeout)
    expired_admin_states = [
        user_id for user_id, state in admin_approval_states.items()
        if current_time - state.get("timestamp", 0) > 900
    ]
    for user_id in expired_admin_states:
        admin_approval_states.pop(user_id, None)


def log_user_activity(user_id: int, username: str, action: str, details: str = ""):
    """Log user activity dengan format sederhana"""
    user_info = f"ID:{user_id}"
    if username:
        user_info += f" (@{username})"
    
    message = f"{action} - {user_info}"
    if details:
        message += f" - {details}"
    
    user_logger.info(message)

# ============================================
# HTTP HELPERS (async wrappers over requests)
# ============================================
async def http_post(url: str, data: Dict, timeout: int = 15):
    def _post():
        return requests.post(url, data=data, timeout=timeout)
    result = await asyncio.to_thread(_post)
    return result  # Return hasil requests langsung, bukan async object

async def http_get(url: str, params: Optional[Dict] = None, timeout: int = 15):
    def _get():
        return requests.get(url, params=params, timeout=timeout)
    result = await asyncio.to_thread(_get)
    return result

async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        err = getattr(context, "error", None)
        if err:
            logger.exception("Unhandled exception", exc_info=err)
        else:
            logger.exception("Unhandled exception (no context.error)")
    except Exception:
        logger.exception("Error inside on_error handler")
# ============================================
# DISABLE HTTP LOGGING - TAMBAH INI
# ============================================
# Disable logging untuk library external yang berisik
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.WARNING)
logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("requests").setLevel(logging.WARNING)
logging.getLogger("aiohttp").setLevel(logging.WARNING)
# ============================================
# API WRAPPERS
# ============================================
async def check_user_registered(wa_number: str) -> bool:
    try:
        r = await http_post(USER_API_URL, {"action": "checkUser", "wa_number": normalize_wa_number(wa_number)}, 10)
        j = r.json()
        return bool(j.get("exists"))
    except Exception as e:
        logger.error(f"check_user_registered error: {e}")
        return False

async def register_user(wa_number: str, nama_user: str) -> Dict:
    try:
        r = await http_post(USER_API_URL, {"action": "registerUser", "wa_number": normalize_wa_number(wa_number), "nama_user": nama_user}, 12)
        return r.json()
    except Exception as e:
        logger.error(f"register_user error: {e}")
        return {"status": "error", "message": "Gagal registrasi"}

async def get_user_data(wa_number: str) -> Dict:
    try:
        r = await http_post(USER_API_URL, {
            "action": "getUser", 
            "wa_number": normalize_wa_number(wa_number), 
            "request_time": datetime.utcnow().isoformat()
        }, 12)
        
        j = r.json()  # ← Hapus await di sini juga
        
        if j.get("status") == "success":
            d = j.get("data", {})
            d.setdefault("saldo", "0")
            d.setdefault("status", "basic")
        return j
    except Exception as e:
        logger.error(f"get_user_data error: {e}")
        return {"status": "error", "message": "Gagal mengambil data user"}


async def update_user_saldo_set(wa_number: str, new_saldo: int) -> Dict:
    """Set user's saldo to new_saldo (mirror of updateSaldo in index.js)."""
    try:
        r = await http_post(USER_API_URL, {"action": "updateSaldo", "wa_number": normalize_wa_number(wa_number), "saldo": int(new_saldo)}, 12)
        return r.json()
    except Exception as e:
        logger.error(f"update_user_saldo_set error: {e}")
        return {"status": "error", "message": "Gagal mengupdate saldo"}

async def update_user_status(wa_number: str, new_status: str, premium_expiry: Optional[str] = None) -> Dict:
    try:
        payload = {"action": "updateStatus", "wa_number": normalize_wa_number(wa_number), "status": new_status}
        if premium_expiry:
            payload["premium_expiry"] = premium_expiry
        r = await http_post(USER_API_URL, payload, 12)
        return r.json()
    except Exception as e:
        logger.error(f"update_user_status error: {e}")
        return {"status": "error", "message": "Gagal mengupdate status"}

async def create_topup_request_api(wa_number: str, nama_user: str, jumlah: int, bukti_payment: Optional[Dict]) -> Dict:
    """bukti_payment sekarang adalah Dict dengan struktur lengkap dari file upload"""
    try:
        payload = {
            "action": "createTopup", 
            "wa_number": normalize_wa_number(wa_number), 
            "nama_user": nama_user, 
            "jumlah": int(jumlah)
        }
        
        # Kirim bukti_payment sebagai JSON string jika ada
        if bukti_payment:
            import json
            payload["bukti_payment"] = json.dumps(bukti_payment)
        
        r = await http_post(USER_API_URL, payload, 20)
        
        # FIX: Jangan gunakan await pada .json() karena r sudah hasil dari requests.post
        response_data = r.json()  # Hapus await di sini
        
        logger.info(f"Topup API response: {response_data}")
        return response_data
    except Exception as e:
        logger.error(f"create_topup_request_api error: {e}")
        return {"status": "error", "message": f"Gagal membuat request topup: {str(e)}"}

async def get_user_topup_history(wa_number: str) -> Dict:
    try:
        r = await http_post(USER_API_URL, {"action": "getUserTopupHistory", "wa_number": normalize_wa_number(wa_number)}, 12)
        return r.json()
    except Exception as e:
        logger.error(f"get_user_topup_history error: {e}")
        return {"status": "error", "message": "Gagal mengambil riwayat topup"}

async def get_all_topups() -> Dict:
    try:
        r = await http_post(USER_API_URL, {"action": "getAllTopups", "status": "pending"}, 12)
        return r.json()
    except Exception as e:
        logger.error(f"get_all_topups error: {e}")
        return {"status": "error", "message": "Gagal mengambil data topup"}

async def approve_topup_request_api(topup_id: str, admin_id: int, admin_name: str) -> Dict:
    try:
        r = await http_post(USER_API_URL, {"action": "approveTopup", "topup_id": topup_id, "admin": str(admin_id), "admin_name": admin_name}, 15)
        return r.json()
    except Exception as e:
        logger.error(f"approve_topup_request_api error: {e}")
        return {"status": "error", "message": "Gagal approve topup"}

async def reject_topup_request_api(topup_id: str, admin_id: int, admin_name: str, reason: str) -> Dict:
    try:
        r = await http_post(USER_API_URL, {"action": "rejectTopup", "topup_id": topup_id, "admin": str(admin_id), "admin_name": admin_name, "reason": reason}, 15)
        return r.json()
    except Exception as e:
        logger.error(f"reject_topup_request_api error: {e}")
        return {"status": "error", "message": "Gagal reject topup"}

# Game APIs
async def get_game_data(game_id: str) -> Dict:
    try:
        r = await http_post(GAME_API_URL, {"action": "getByGameId", "game_id": game_id}, 15)
        return r.json()
    except Exception as e:
        logger.error(f"get_game_data error: {e}")
        return {"status": "error", "message": "Gagal mengambil data game"}


async def get_all_games() -> List[Dict]:
    try:
        r = await http_post(GAME_API_URL, {"action": "listAll"}, 25)
        j = r.json()
        if j.get("status") == "success":
            return j.get("data", [])
        return []
    except Exception as e:
        logger.error(f"get_all_games error: {e}")
        return []

# Request Game APIs
async def submit_request_game(payload: Dict) -> Dict:
    """payload includes: nomor_whatsapp, telegram_id, nama_user, nama_game, jenis_emulator, versi_game, link_bahan"""
    try:
        p = {"action": "create", **payload}
        r = await http_post(REQUEST_GAME_API_URL, p, 20)
        return r.json()
    except Exception as e:
        logger.error(f"submit_request_game error: {e}")
        return {"status": "error", "message": "Gagal membuat request"}

async def read_all_requests() -> Dict:
    try:
        r = await http_get(REQUEST_GAME_API_URL, {"action": "read"}, 20)
        return r.json()
    except Exception as e:
        logger.error(f"read_all_requests error: {e}")
        return {"status": "error", "message": "Gagal mengambil data request"}


async def update_request_status_api(data: Dict) -> Dict:
    """Fungsi yang lebih robust untuk update status request"""
    try:
        payload = {
            "action": "markDone",
            "request_id": data["request_id"],
            "link_game": data.get("link_game", ""),
            "message": data.get("message", "")
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(
                REQUEST_GAME_API_URL,
                data=payload,
                timeout=15
            ) as response:
                # Handle JSON response properly
                if response.content_type == 'application/json':
                    return await response.json()
                else:
                    text = await response.text()
                    logger.error(f"Unexpected response: {text}")
                    return {
                        "status": "error",
                        "message": "Invalid response format from server"
                    }
                
    except aiohttp.ClientError as e:
        logger.error(f"HTTP error: {str(e)}")
        return {
            "status": "error",
            "message": f"Gagal terhubung ke server: {str(e)}"
        }
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return {
            "status": "error",
            "message": f"Terjadi kesalahan sistem: {str(e)}"
        }

async def schedule_message_delete(context: ContextTypes.DEFAULT_TYPE, chat_id: int, message_id: int, delay_seconds: int):
    async def _delete_message_job(ctx: CallbackContext):
        try:
            await ctx.bot.delete_message(chat_id=ctx.job.chat_id, message_id=ctx.job.data["message_id"])
        except Exception as e:
            logger.debug(f"Failed to delete message {ctx.job.data['message_id']}: {e}")

    context.job_queue.run_once(
        _delete_message_job,
        when=delay_seconds,
        chat_id=chat_id,
        data={"message_id": message_id},
    )

# ============================================
# BASIC COMMANDS
# ============================================
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    start_msg = await update.message.reply_text(
        f"👋 Halo {user.first_name}!\n\n"
        f"Selamat datang di {BOT_NAME} — bot download game tanpa iklan.\n\n"
        "📋 *Fitur Utama:*\n"
        "• Download game tanpa iklan (key/link)\n"
        "• Request game yang belum tersedia\n"
        "• Saldo, Topup, dan Berlangganan (Premium)\n"
        "• Update game terbaru otomatis ke grup\n\n"
        "Ketik /help untuk semua perintah.",
        parse_mode="Markdown",
    )
    # Auto-delete after 1 minute
    await schedule_message_delete(context, update.effective_chat.id, start_msg.message_id, 60)

async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    wa = str(user.id)
    data = await get_user_data(wa)
    
    # Initialize default values
    user_name = '-'
    user_status = 'basic'
    
    if data.get("status") == "success":
        d = data.get("data", {})
        user_name = d.get('nama_user', '-')
        user_status = d.get('status', 'basic')
    
    # Log with user info
    log_user_activity(user.id, user.username, "HELP", f"Nama: {user_name} | Status: {user_status}")
    
    help_text = (
        f"🤖 *{BOT_NAME} — Menu Bantuan*\n\n"
        "📋 *Umum:*\n"
        "• /start — Memulai bot\n"
        "• /help — Menu bantuan\n"
        "• /profile — Profil & status\n"
        "• /saldo — Cek saldo\n"
        "• /daftar — Registrasi user\n\n"
        "🎮 *Game:*\n"
        "• /terbaru — Game terbaru\n"
        "• /requestgame — Untuk Request Game\n"
        "• /cari <nama> — Cari game\n"
        "• /switch — Daftar game Nintendo Switch\n"
        "• /psvita — Daftar game PS Vita\n"
        "• /ps2 — Daftar game PS2\n"
        "• /psp — Daftar game PSP\n"
        "• /Wii — Daftar game Wii\n"
        "• /android — Daftar game Android\n"
        "• /download <ID> — Download game\n"
        "• /getkey <ID> — Dapatkan key\n\n"
        "🎮 *APKsgi Game: [NEW FITUR ONLY 18+]*\n"
        "• /apksgi — Cek List Game\n"
        "• /downloadapksgi IDGame — Cek Detail Game dan Download Game\n\n"
        "💳 *Saldo:*\n"
        "• /topup <jumlah> — Topup saldo (kirim bukti)\n"
        "• /cektopup <ID> — Cek status topup\n"
        "• /riwayattopup — Riwayat topup\n"
        "• /belipremium — Beli Berlangganan (1/2 bulan)\n\n"
        "📝 *Request Game:*\n"
        "• /requestgame — Ajukan request game\n"
        "• /cekrequest <ID> — Cek status request\n"
        "• /reqsaya — Riwayat request pribadi\n\n"
        "🛠 *Admin:*\n"
        "• /listtopup — List pending topup\n"
        "• /approve <ID> — Setujui topup\n"
        "• /reject <ID> <alasan> — Tolak topup\n"
        "• /listreq — List semua request\n"
        "• /reqdone <ID> — Proses request game (multi-step)\n"
        "• /reqreject <ID> <alasan> — Tolak request game\n"
        "• /sharegame <ID> — Share game ke grup target\n"
        "• /bc — Broadcast ke grup (konfirmasi dulu)\n"
        "• /enableschedule | /disableschedule — Atur auto-share\n"
        "• /schedulestatus — Status schedule\n"
        "• /groupinfo — Info grup (gunakan di grup)\n\n"
        f"_Versi {VERSION} — Owner: {OWNER_NAME}_"
    )
    
    help_msg = await update.message.reply_text(help_text, parse_mode="Markdown")
    await schedule_message_delete(context, update.effective_chat.id, help_msg.message_id, 60)

async def cmd_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    wa = str(user.id)
    
    data = await get_user_data(wa)
    if data.get("status") != "success":
        log_user_activity(user.id, user.username, "PROFILE", "Gagal ambil data")
        error_msg = await update.message.reply_text("❌ Gagal mengambil data profil.", parse_mode="Markdown")
        await schedule_message_delete(context, update.effective_chat.id, error_msg.message_id, 60)
        return

    d = data["data"]
    user_name = d.get('nama_user', '-')
    user_status = d.get('status', 'basic')
    
    # MODIFIKASI: Format tanggal premium expiry
    exp = d.get("premium_expiry") or "-"
    if exp != "-":
        try:
            expiry = datetime.fromisoformat(exp)
            month_names = {
                1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                9: "September", 10: "Oktober", 11: "November", 12: "Desember"
            }
            exp = f"{expiry.year}-{month_names[expiry.month]}-{expiry.day}"
        except Exception:
            pass  # Tetap gunakan format asli jika parsing gagal
    
    # Log dengan info user
    log_user_activity(user.id, user.username, "PROFILE", f"Nama: {user_name} | Status: {user_status}")
    
    msg = (
        "👤 *PROFIL USER*\n\n"
        f"🧑 Nama: {user_name}\n"
        f"📱 ID: {d.get('wa_number','-')}\n"
        f"💰 Saldo: {format_price(int(d.get('saldo',0)))}\n"
        f"🌟 Status: {user_status}\n"
        f"📅 Premium sampai: {exp}\n"
    )
    profile_msg = await update.message.reply_text(msg, parse_mode="Markdown")
    await schedule_message_delete(context, update.effective_chat.id, profile_msg.message_id, 60)

async def cmd_saldo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    wa = str(user.id)
    
    data = await get_user_data(wa)
    if data.get("status") != "success":
        log_user_activity(user.id, user.username, "SALDO", "Gagal ambil data")
        error_msg = await update.message.reply_text("❌ Gagal mengambil saldo.", parse_mode="Markdown")
        await schedule_message_delete(context, update.effective_chat.id, error_msg.message_id, 60)
        return

    d = data["data"]
    saldo_amount = int(d.get('saldo', 0))
    
    # MODIFIKASI: Format tanggal premium expiry
    premium_info = ""
    if d.get("status") == PRICING["PREMIUM_STATUS"] and d.get("premium_expiry"):
        try:
            expiry = datetime.fromisoformat(d["premium_expiry"])
            month_names = {
                1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                9: "September", 10: "Oktober", 11: "November", 12: "Desember"
            }
            premium_info = f"✨ Berlangganan aktif sampai: {expiry.year}-{month_names[expiry.month]}-{expiry.day}\n"
        except Exception:
            premium_info = f"✨ Berlangganan aktif sampai: {d['premium_expiry']}\n"
    else:
        premium_info = "💡 Ketik /belipremium untuk upgrade ke Berlangganan\n"
    
    # Log dengan info saldo
    log_user_activity(user.id, user.username, "SALDO", f"Cek saldo: {format_price(saldo_amount)}")
    
    msg = (
        "💳 *SALDO ANDA*\n\n"
        f"💰 Saldo: {format_price(saldo_amount)}\n"
        + premium_info
    )
    
    saldo_msg = await update.message.reply_text(msg, parse_mode="Markdown")
    await schedule_message_delete(context, update.effective_chat.id, saldo_msg.message_id, 60)

# ============================================
# REGISTRATION
# ============================================

async def cmd_register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    telegram_id = str(user.id)
    
    # Log user activity
    log_user_activity(user.id, user.username, "DAFTAR", "Memulai registrasi")
    
    exists = await check_user_registered(telegram_id)
    if exists:
        log_user_activity(user.id, user.username, "DAFTAR", "Sudah terdaftar")
        await update.message.reply_text("✅ Anda sudah terdaftar. Ketik /profile untuk melihat profil.", parse_mode="Markdown")
        return
    
    await update.message.reply_text("📝 *REGISTRASI*\n\nSilakan kirim *nama lengkap* Anda (2–50 karakter).", parse_mode="Markdown")
    registration_states[user.id] = {"step": "waiting_name", "start": datetime.utcnow().timestamp(), "telegram_id": telegram_id}

async def handle_registration_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    state = registration_states.get(user.id, {})
    if state.get("step") != "waiting_name":
        return False
    
    name = (update.message.text or "").strip()
    if not (2 <= len(name) <= 50):
        await update.message.reply_text("❌ Nama harus 2–50 karakter. Coba lagi.", parse_mode="Markdown")
        return True
    
    telegram_id = state.get("telegram_id", str(user.id))
    res = await register_user(telegram_id, name)
    
    if res.get("status") == "success":
        log_user_activity(user.id, user.username, "DAFTAR", f"Berhasil - Nama: {name}")
        await update.message.reply_text("✅ Registrasi berhasil! Ketik /profile untuk melihat profil Anda.", parse_mode="Markdown")
    else:
        log_user_activity(user.id, user.username, "DAFTAR", "Gagal registrasi")
        await update.message.reply_text("❌ Gagal registrasi. Coba lagi nanti.", parse_mode="Markdown")
    
    registration_states.pop(user.id, None)
    return True
# ============================================
# TOPUP
# ============================================
async def cmd_topup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enhanced topup command with better validation"""
    user = update.effective_user
    wa = str(user.id)
    
    # Log user activity
    log_user_activity(user.id, user.username, "TOPUP", "Memulai proses topup")
    
    # Check if user is registered
    if not await check_user_registered(wa):
        log_user_activity(user.id, user.username, "TOPUP", "Belum terdaftar - Akses ditolak")
        await update.message.reply_text(
            "⚠️ *AKSES DITOLAK*\n\n"
            "Anda belum terdaftar dalam sistem.\n"
            "Ketik /daftar untuk registrasi terlebih dahulu.",
            parse_mode="Markdown"
        )
        return

    # Parse amount
    args = context.args or []
    if not args or not args[0].isdigit() or int(args[0]) <= 0:
        log_user_activity(user.id, user.username, "TOPUP", "Format salah - tidak ada jumlah")
        await update.message.reply_text(
            "❌ *Format Salah!*\n\n"
            "*Contoh penggunaan:*\n"
            "• `/topup 10000` - Topup Rp 10.000\n"
            "• `/topup 50000` - Topup Rp 50.000\n\n"
            "*Minimum topup: Rp 5.000*",
            parse_mode="Markdown"
        )
        return

    amount = int(args[0])
    
    # Minimum amount validation
    if amount < 5000:
        log_user_activity(user.id, user.username, "TOPUP", f"Jumlah kurang dari minimum - {format_price(amount)}")
        await update.message.reply_text(
            "❌ *Jumlah Minimum*\n\n"
            "Minimum topup adalah Rp 5.000\n"
            "Silakan masukkan jumlah yang lebih besar.",
            parse_mode="Markdown"
        )
        return

    # Log successful topup initiation
    log_user_activity(user.id, user.username, "TOPUP", f"Meminta topup {format_price(amount)}")

    # Set topup state
    topup_states[user.id] = {
        "amount": amount,
        "start": datetime.now(timezone.utc).timestamp(),
        "user_name": user.full_name or user.first_name or "User",
        "wa_number": wa
    }

    # Create info message
    info_msg = (
        "💳 *TOPUP SALDO OTOMATIS*\n\n"
        f"💰 Jumlah: {format_price(amount)}\n"
        f"👤 User: {user.full_name or user.first_name}\n"
        f"🆔 ID: {user.id}\n\n"
        "📸 *Langkah selanjutnya:*\n"
        "1. Lakukan pembayaran sesuai nominal di atas\n"
        "2. Kirim foto/dokumen bukti pembayaran pada chat ini\n"
        "3. Sistem akan otomatis menyimpan bukti ke folder terorganisir\n"
        "4. Admin akan memverifikasi dalam 1x24 jam\n\n"
        "⏰ Sesi akan kadaluarsa dalam 15 menit\n"
        "💡 Ketik 'cancel' untuk membatalkan\n\n"
        "🏦 *Info Pembayaran:*\n"
        "Silakan lakukan transfer sesuai dengan petunjuk pembayaran yang telah diberikan."
    )
    
    # Try to send QRIS image if available
    try:
        if os.path.exists(QRIS_IMAGE_PATH):
            with open(QRIS_IMAGE_PATH, "rb") as f:
                await update.message.reply_photo(
                    photo=f, 
                    caption=info_msg, 
                    parse_mode="Markdown"
                )
        else:
            await update.message.reply_text(info_msg, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(info_msg, parse_mode="Markdown")

async def handle_topup_proof(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Enhanced topup proof handler with auto folder system"""
    user = update.effective_user
    state = topup_states.get(user.id)
    
    if not state:
        return False

    # Log proof upload attempt
    log_user_activity(user.id, user.username, "TOPUP", f"Upload bukti untuk {format_price(state['amount'])}")

    # Check session expiry (15 minutes)
    if datetime.now(timezone.utc).timestamp() - state["start"] > 900:  # 15 minutes
        topup_states.pop(user.id, None)
        log_user_activity(user.id, user.username, "TOPUP", "Sesi kadaluarsa")
        await update.message.reply_text(
            "⏰ *Sesi Kadaluarsa*\n\n"
            "Sesi topup telah habis (15 menit).\n"
            "Silakan mulai ulang dengan mengetik `/topup <jumlah>`",
            parse_mode="Markdown"
        )
        return True

    # Check for cancellation
    text = (update.message.text or "").strip().lower()
    if text in ["cancel", "batalkan", "batal"]:
        topup_states.pop(user.id, None)
        log_user_activity(user.id, user.username, "TOPUP", "Dibatalkan oleh user")
        await update.message.reply_text(
            "❌ *Proses Dibatalkan*\n\n"
            "Proses topup telah dibatalkan.\n"
            "Anda dapat memulai ulang kapan saja dengan `/topup <jumlah>`",
            parse_mode="Markdown"
        )
        return True

    # Process file upload
    file = None
    file_name = None
    mime_type = None
    file_size = 0
    
    try:
        if update.message.photo:
            # Handle photo
            file = await update.message.photo[-1].get_file()
            file_name = f"bukti_topup_{user.id}_{int(datetime.now(timezone.utc).timestamp())}.jpg"
            mime_type = "image/jpeg"
            file_size = update.message.photo[-1].file_size or 0
            log_user_activity(user.id, user.username, "TOPUP", f"Upload foto - {file_size} bytes")
        elif update.message.document and update.message.document.mime_type and update.message.document.mime_type.startswith("image/"):
            # Handle image document
            doc = update.message.document
            file = await doc.get_file()
            file_name = doc.file_name or f"bukti_topup_{user.id}_{int(datetime.now(timezone.utc).timestamp())}.jpg"
            mime_type = doc.mime_type
            file_size = doc.file_size or 0
            log_user_activity(user.id, user.username, "TOPUP", f"Upload dokumen - {file_size} bytes")
        else:
            log_user_activity(user.id, user.username, "TOPUP", "Format file tidak valid")
            await update.message.reply_text(
                "❌ *Format File Tidak Valid*\n\n"
                "Mohon kirim *foto* atau *dokumen gambar* sebagai bukti pembayaran.\n\n"
                "Format yang diterima:\n"
                "• Foto (JPG/PNG)\n"
                "• Dokumen gambar (JPG/PNG/PDF)\n\n"
                "💡 Atau ketik 'cancel' untuk membatalkan.",
                parse_mode="Markdown"
            )
            return True
            
    except Exception as e:
        log_user_activity(user.id, user.username, "TOPUP", f"Error file - {str(e)}")
        await update.message.reply_text(
            "❌ *Error File*\n\n"
            "Terjadi kesalahan saat memproses file.\n"
            "Silakan coba upload ulang atau gunakan format yang berbeda.",
            parse_mode="Markdown"
        )
        return True

    if not file:
        log_user_activity(user.id, user.username, "TOPUP", "File tidak terdeteksi")
        await update.message.reply_text(
            "❌ *File Tidak Terdeteksi*\n\n"
            "Mohon kirim foto atau dokumen gambar sebagai bukti pembayaran.",
            parse_mode="Markdown"
        )
        return True

    # File size validation (max 10MB)
    if file_size > 10 * 1024 * 1024:  # 10MB
        log_user_activity(user.id, user.username, "TOPUP", f"File terlalu besar - {file_size} bytes")
        await update.message.reply_text(
            "❌ *File Terlalu Besar*\n\n"
            "Ukuran maksimal file adalah 10MB.\n"
            "Silakan kompres gambar atau gunakan file yang lebih kecil.",
            parse_mode="Markdown"
        )
        return True

    # Show processing message
    processing_msg = await update.message.reply_text(
        "⏳ *Memproses Bukti Pembayaran...*\n\n"
        "📤 Mengupload ke sistem folder otomatis\n"
        "🔄 Sedang diproses, mohon tunggu...",
        parse_mode="Markdown"
    )

    try:
        # Download file
        bio = io.BytesIO()
        await file.download_to_memory(out=bio)
        bio.seek(0)
        
        # Optimize image if needed
        if mime_type and mime_type.startswith("image/"):
            try:
                img = Image.open(bio)
                # Convert to RGB if RGBA (for JPEG compatibility)
                if img.mode == 'RGBA':
                    img = img.convert('RGB')
                
                # Resize if too large (max 2000px on either side, maintain aspect ratio)
                if max(img.size) > 2000:
                    img.thumbnail((2000, 2000), Image.Resampling.LANCZOS)
                
                # Optimize file size
                out = io.BytesIO()
                img.save(out, format="JPEG", quality=85, optimize=True)
                bio = out
                bio.seek(0)
                
            except Exception as img_error:
                bio.seek(0)

        # Convert to base64
        file_data = bio.getvalue()
        bukti_b64 = base64.b64encode(file_data).decode("utf-8")
        
        # Prepare enhanced payload for auto folder system
        bukti_payment_data = {
            "file_data": bukti_b64,
            "file_name": file_name,
            "mime_type": mime_type,
            "file_size": len(file_data),
            "original_file_size": file_size,
            "upload_timestamp": datetime.now(timezone.utc).isoformat(),
            "telegram_file_id": file.file_id,
            "user_info": {
                "user_id": user.id,
                "username": user.username,
                "full_name": user.full_name
            }
        }

        # Create topup request with enhanced data
        result = await create_topup_request_api(
            state["wa_number"],
            state["user_name"],
            state["amount"],
            bukti_payment_data  # Kirim sebagai object, bukan string
        )

        if result.get("status") == "success":
            data = result.get("data", {})
            topup_id = data.get("topup_id", "-")
            drive_info = data.get("drive_info", {})
            
            # Log successful topup creation
            log_user_activity(user.id, user.username, "TOPUP", f"Request berhasil - ID: {topup_id}")
            
            # Success message with folder info
            success_msg = (
                "✅ *TOPUP REQUEST BERHASIL DIBUAT*\n\n"
                f"🆔 ID Topup: `{topup_id}`\n"
                f"💰 Jumlah: {format_price(state['amount'])}\n"
                f"👤 User: {state['user_name']}\n"
                f"📅 Tanggal: {get_current_time()}\n"
            )
            
            # Add Drive info if available
            if drive_info.get("fileUrl"):
                success_msg += f"📎 [Bukti Tersimpan]({drive_info['fileUrl']})\n"
            
            success_msg += (
                f"⏱️ Status: *Pending Review*\n\n"
                "📋 *Informasi Penting:*\n"
                "✓ Bukti pembayaran tersimpan dengan aman\n"
                "✓ Admin akan review dalam 1×24 jam\n"
                "✓ Notifikasi otomatis saat disetujui\n\n"
                "🔍 *Cek Status:*\n"
                f"Ketik `/cektopup {topup_id}`\n\n"
                "_Terima kasih telah melakukan topup!_"
            )
            
            await context.bot.edit_message_text(
                chat_id=update.effective_chat.id,
                message_id=processing_msg.message_id,
                text=success_msg,
                parse_mode="Markdown",
                disable_web_page_preview=True
            )
            
            # Notify admins with proper drive info
            await notify_admins_new_topup(context, data)
            
            # Clean up state
            topup_states.pop(user.id, None)
            
        else:
            error_msg = result.get("message", "Gagal membuat request topup")
            log_user_activity(user.id, user.username, "TOPUP", f"Gagal create request - {error_msg}")
            await context.bot.edit_message_text(
                chat_id=update.effective_chat.id,
                message_id=processing_msg.message_id,
                text=f"❌ *Error:* {error_msg}\n\nSilakan coba lagi atau hubungi admin.",
                parse_mode="Markdown"
            )

    except Exception as e:
        log_user_activity(user.id, user.username, "TOPUP", f"Error sistem - {str(e)[:50]}")
        error_msg = (
            "❌ *Terjadi Kesalahan*\n\n"
            f"Error: {str(e)[:100]}...\n\n"
            "Silakan coba lagi atau hubungi admin jika masalah berlanjut."
        )
        
        try:
            await context.bot.edit_message_text(
                chat_id=update.effective_chat.id,
                message_id=processing_msg.message_id,
                text=error_msg,
                parse_mode="Markdown"
            )
        except:
            await update.message.reply_text(error_msg, parse_mode="Markdown")

    return True

async def notify_admins_new_topup(context: ContextTypes.DEFAULT_TYPE, topup_data: Dict):
    """Enhanced admin notification with Drive folder info and direct image link"""
    try:
        drive_info = topup_data.get('drive_info', {})
        
        # MODIFIKASI: Format tanggal
        tanggal_request = topup_data.get('tanggal_request', '-')
        if tanggal_request != '-':
            try:
                dt = datetime.fromisoformat(tanggal_request.replace('Z', '+00:00'))
                month_names = {
                    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                }
                tanggal_request = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
            except Exception:
                pass
        
        msg = (
            "🚨 *TOPUP BARU MASUK* 🚨\n\n"
            f"🆔 ID Topup: `{topup_data.get('topup_id', '-')}`\n"
            f"👤 User: {topup_data.get('nama_user', '-')}\n"
            f"📱 WA: {topup_data.get('wa_number', '-')}\n"
            f"💰 Jumlah: {format_price(int(topup_data.get('jumlah', 0)))}\n"
            f"📅 Waktu: {tanggal_request}\n"
        )
        
        # Add file info if available dengan link yang benar
        bukti_payment_url = topup_data.get('bukti_payment_url', '')
        if bukti_payment_url and 'drive.google.com' in bukti_payment_url:
            msg += f"📎 [Lihat Bukti Pembayaran]({bukti_payment_url})\n"
        elif drive_info.get('fileUrl'):
            msg += f"📎 [Lihat Bukti Pembayaran]({drive_info['fileUrl']})\n"
        
        # Add folder info
        folder_info = drive_info.get('folder', {})
        if folder_info.get('path'):
            msg += f"📁 Folder: `{folder_info['path']}`\n"
        if folder_info.get('url'):
            msg += f"🔗 [Buka Folder]({folder_info['url']})\n"
        
        # File details
        if drive_info.get('fileSize'):
            size_kb = round(drive_info['fileSize'] / 1024, 1)
            msg += f"📏 Ukuran: {size_kb} KB\n"
        
        if drive_info.get('fileId'):
            msg += f"🆔 File ID: `{drive_info['fileId']}`\n"
        
        msg += (
            "\n⚡ *PILIHAN ADMIN:*\n"
            "Balas dengan:\n"
            "✅ `TERIMA` — untuk approve\n"
            "❌ `TOLAK <alasan>` — untuk reject\n\n"
            f"Atau gunakan command:\n"
            f"• `/approve {topup_data.get('topup_id', '-')}`\n"
            f"• `/reject {topup_data.get('topup_id', '-')} <alasan>`"
        )
        
        # Send to all admins
        for admin_id, admin_name in ADMIN_IDS.items():
            try:
                await context.bot.send_message(
                    chat_id=int(admin_id),
                    text=msg,
                    parse_mode="Markdown",
                    disable_web_page_preview=False  # Enable preview untuk image links
                )
                
                # Set approval state for quick reply
                admin_approval_states[int(admin_id)] = {
                    "topup_id": topup_data.get("topup_id"),
                    "topup_data": topup_data,
                    "timestamp": datetime.now(timezone.utc).timestamp(),
                    "admin_name": admin_name,
                }
                
            except Exception as e:
                pass
                
    except Exception as e:
        pass

# Admin quick reply handler for TERIMA / TOLAK <alasan>
async def handle_admin_approval_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    if user.id not in admin_approval_states:
        return False
    text = (update.message.text or "").strip()
    state = admin_approval_states[user.id]

    # Log admin action
    log_user_activity(user.id, user.username, "ADMIN_TOPUP", f"Quick reply: {text[:20]}")

    try:
        if re.fullmatch(r"(?i)(terima|approve|acc|ya)", text):
            res = await approve_topup_request_api(state["topup_id"], user.id, ADMIN_IDS.get(user.id, f"Admin {user.id}"))
            if res.get("status") == "success":
                log_user_activity(user.id, user.username, "ADMIN_TOPUP", f"Approve ID: {state['topup_id']}")
                await update.message.reply_text(f"✅ Topup *{state['topup_id']}* disetujui.", parse_mode="Markdown")
                # Notify user
                wa = state["topup_data"].get("wa_number")
                try:
                    await context.bot.send_message(chat_id=int(wa), text=f"✅ *TOPUP ANDA DISETUJUI*\n\n🆔 ID: {state['topup_id']}\n💰 Jumlah: {format_price(int(state['topup_data'].get('jumlah',0)))}", parse_mode="Markdown")
                except Exception:
                    pass
            else:
                await update.message.reply_text(f"❌ Gagal approve: {res.get('message','unknown')}", parse_mode="Markdown")
            admin_approval_states.pop(user.id, None)
            return True
        m = re.match(r"(?i)(tolak|reject)\s*(.*)", text)
        if m:
            reason = m.group(2).strip() or "Tidak ada alasan spesifik"
            res = await reject_topup_request_api(state["topup_id"], user.id, ADMIN_IDS.get(user.id, f"Admin {user.id}"), reason)
            if res.get("status") == "success":
                log_user_activity(user.id, user.username, "ADMIN_TOPUP", f"Reject ID: {state['topup_id']} - {reason}")
                await update.message.reply_text(f"✅ Topup *{state['topup_id']}* ditolak.\n📝 Alasan: {reason}", parse_mode="Markdown")
                wa = state["topup_data"].get("wa_number")
                try:
                    await context.bot.send_message(chat_id=int(wa), text=f"❌ *TOPUP ANDA DITOLAK*\n\n🆔 ID: {state['topup_id']}\n📝 Alasan: {reason}", parse_mode="Markdown")
                except Exception:
                    pass
            else:
                await update.message.reply_text(f"❌ Gagal reject: {res.get('message','unknown')}", parse_mode="Markdown")
            admin_approval_states.pop(user.id, None)
            return True
    except Exception as e:
        admin_approval_states.pop(user.id, None)
    return False

async def cmd_cektopup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check topup status with enhanced info"""
    user = update.effective_user
    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "CEK_TOPUP", "Format salah - tanpa ID")
        await update.message.reply_text("❌ Format: /cektopup ID", parse_mode="Markdown")
        return
    
    topup_id = args[0]
    log_user_activity(user.id, user.username, "CEK_TOPUP", f"Cek ID: {topup_id}")
    
    try:
        # Get topup data
        res = await get_all_topups()
        if res.get("status") == "success":
            items = res.get("data", [])
            item = next((x for x in items if str(x.get("topup_id")) == str(topup_id)), None)
            if not item:
                log_user_activity(user.id, user.username, "CEK_TOPUP", f"ID tidak ditemukan: {topup_id}")
                await update.message.reply_text("❌ Topup tidak ditemukan.", parse_mode="Markdown")
                return
            
            status = item.get('status','pending').upper()
            log_user_activity(user.id, user.username, "CEK_TOPUP", f"Status: {status}")
            
            # MODIFIKASI: Format tanggal
            tanggal_request = item.get('tanggal_request','-')
            if tanggal_request != '-':
                try:
                    dt = datetime.fromisoformat(tanggal_request.replace('Z', '+00:00'))
                    month_names = {
                        1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                        5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                        9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                    }
                    tanggal_request = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
                except Exception:
                    pass
            
            tanggal_approve = item.get('tanggal_approve','')
            if tanggal_approve:
                try:
                    dt = datetime.fromisoformat(tanggal_approve.replace('Z', '+00:00'))
                    month_names = {
                        1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                        5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                        9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                    }
                    tanggal_approve = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
                except Exception:
                    pass
            
            msg = (
                f"🧾 *STATUS TOPUP {topup_id}*\n\n"
                f"👤 User: {item.get('nama_user','-')}\n"
                f"📱 WA: {item.get('wa_number','-')}\n"
                f"💰 Jumlah: {format_price(int(item.get('jumlah',0)))}\n"
                f"📅 Request: {tanggal_request}\n"
                f"📌 Status: {status}"
            )
            
            # Add bukti payment link if available
            bukti_payment = item.get('bukti_payment', '')
            if bukti_payment and 'http' in bukti_payment:
                msg += f"\n📎 [Lihat Bukti Pembayaran]({bukti_payment})"
            
            # Add approval info if approved/rejected
            if item.get('admin_approve'):
                msg += f"\n👮 Admin: {item.get('admin_approve')}"
            if tanggal_approve:
                msg += f"\n📅 Diproses: {tanggal_approve}"
            
            await update.message.reply_text(msg, parse_mode="Markdown", disable_web_page_preview=True)
        else:
            log_user_activity(user.id, user.username, "CEK_TOPUP", "Gagal ambil data")
            await update.message.reply_text("❌ Gagal mengambil status topup.", parse_mode="Markdown")
    except Exception as e:
        log_user_activity(user.id, user.username, "CEK_TOPUP", f"Error: {str(e)[:30]}")
        await update.message.reply_text("❌ Error memeriksa status topup.", parse_mode="Markdown")

async def cmd_riwayat_topup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    wa = str(user.id)
    
    log_user_activity(user.id, user.username, "RIWAYAT_TOPUP", "Cek riwayat")
    
    res = await get_user_topup_history(wa)
    if res.get("status") == "success":
        items = res.get("data", [])
        if not items:
            log_user_activity(user.id, user.username, "RIWAYAT_TOPUP", "Tidak ada riwayat")
            await update.message.reply_text("📭 Tidak ada riwayat topup.", parse_mode="Markdown")
            return
        
        log_user_activity(user.id, user.username, "RIWAYAT_TOPUP", f"Ditemukan {len(items)} riwayat")
        lines = ["🧾 *RIWAYAT TOPUP ANDA*\n"]
        for it in items[:10]:
            # MODIFIKASI: Format tanggal
            tanggal = it.get('tanggal_request','-')
            if tanggal != '-':
                try:
                    dt = datetime.fromisoformat(tanggal.replace('Z', '+00:00'))
                    month_names = {
                        1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                        5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                        9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                    }
                    tanggal = f"{dt.year}-{month_names[dt.month]}-{dt.day}"
                except Exception:
                    pass
            
            lines.extend([
                f"🆔 {it.get('topup_id','-')} — {format_price(int(it.get('jumlah',0)))}",
                f"📅 {tanggal} — {it.get('status','pending').upper()}",
                "─"*25
            ])
        await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
    else:
        log_user_activity(user.id, user.username, "RIWAYAT_TOPUP", "Gagal ambil data")
        await update.message.reply_text("❌ Gagal mengambil riwayat topup.", parse_mode="Markdown")

async def cmd_listtopup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "LIST_TOPUP", "Bukan admin - Akses ditolak")
        await update.message.reply_text("❌ Command ini hanya untuk admin!", parse_mode="Markdown")
        return
    
    log_user_activity(user.id, user.username, "LIST_TOPUP", "Admin cek pending topup")
    
    res = await get_all_topups()
    if res.get("status") == "success":
        items = [x for x in res.get("data", []) if str(x.get("status","")).lower() == "pending"]
        if not items:
            log_user_activity(user.id, user.username, "LIST_TOPUP", "Tidak ada pending")
            await update.message.reply_text("📭 Tidak ada topup pending.", parse_mode="Markdown")
            return
        
        log_user_activity(user.id, user.username, "LIST_TOPUP", f"Ditemukan {len(items)} pending")
        lines = ["🧾 *PENDING TOPUP*\n"]
        for t in items[:10]:
            # MODIFIKASI: Format tanggal
            tanggal = t.get('tanggal_request','-')
            if tanggal != '-':
                try:
                    dt = datetime.fromisoformat(tanggal.replace('Z', '+00:00'))
                    month_names = {
                        1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                        5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                        9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                    }
                    tanggal = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
                except Exception:
                    pass
            
            lines.extend([
                f"🆔 {t.get('topup_id','-')} — {format_price(int(t.get('jumlah',0)))}",
                f"👤 {t.get('nama_user','-')} — 📱 {t.get('wa_number','-')}",
                f"📅 {tanggal}",
                "─"*25
            ])
        lines.append("💡 /approve <ID> — Setujui • /reject <ID> <alasan> — Tolak")
        await update.message.reply_text("\n".join(lines), parse_mode="Markdown")
    else:
        log_user_activity(user.id, user.username, "LIST_TOPUP", "Gagal ambil data")
        await update.message.reply_text("❌ Gagal mengambil data topup.", parse_mode="Markdown")


async def cmd_approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "APPROVE", "Bukan admin")
        await update.message.reply_text("❌ Hanya admin.", parse_mode="Markdown")
        return
    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "APPROVE", "Format salah - tanpa ID")
        await update.message.reply_text("❌ Format: /approve ID", parse_mode="Markdown")
        return
    
    tid = args[0]
    log_user_activity(user.id, user.username, "APPROVE", f"Admin approve ID: {tid}")
    
    res = await approve_topup_request_api(tid, user.id, ADMIN_IDS.get(user.id, "Admin"))
    if res.get("status") == "success":
        log_user_activity(user.id, user.username, "APPROVE", f"Berhasil approve ID: {tid}")
        await update.message.reply_text(f"✅ Topup *{tid}* disetujui.", parse_mode="Markdown")
    else:
        log_user_activity(user.id, user.username, "APPROVE", f"Gagal approve ID: {tid}")
        await update.message.reply_text(f"❌ Gagal approve: {res.get('message','unknown')}", parse_mode="Markdown")

async def cmd_reject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "REJECT", "Bukan admin")
        await update.message.reply_text("❌ Hanya admin.", parse_mode="Markdown")
        return
    args = context.args or []
    if len(args) < 2:
        log_user_activity(user.id, user.username, "REJECT", "Format salah - kurang parameter")
        await update.message.reply_text("❌ Format: /reject ID <alasan>", parse_mode="Markdown")
        return
    
    tid, reason = args[0], " ".join(args[1:])
    log_user_activity(user.id, user.username, "REJECT", f"Admin reject ID: {tid} - {reason[:30]}")
    
    res = await reject_topup_request_api(tid, user.id, ADMIN_IDS.get(user.id, "Admin"), reason)
    if res.get("status") == "success":
        log_user_activity(user.id, user.username, "REJECT", f"Berhasil reject ID: {tid}")
        await update.message.reply_text(f"✅ Topup *{tid}* ditolak.", parse_mode="Markdown")
    else:
        log_user_activity(user.id, user.username, "REJECT", f"Gagal reject ID: {tid}")
        await update.message.reply_text(f"❌ Gagal reject: {res.get('message','unknown')}", parse_mode="Markdown")
# ============================================
# GET KEY / DOWNLOAD (two-step + confirm)
# ============================================
def build_selection_message(j: Dict) -> str:
    """
    Bentuk teks pilihan provider untuk caption.
    Format:
    🎮 *GAME-XXXX - Nama Game*
    1. Via Google Drive:
    ...
    """
    data = j.get("data", {}) or {}
    links = data.get("links", []) or []
    if not links:
        return ""

    title = f"🎮 *{data.get('game_id','')} - {links[0].get('nama_game','')}*"
    lines = [title]
    for i, ln in enumerate(links, 1):
        provider = ln.get("cloud_download") or extract_domain_name(ln.get("link_tujuan", "")) or "-"
        lines.append(f"{i}. Via {provider}:")
    lines.append("\nBalas dengan nomor pilihan Anda.")
    lines.append("⏰ Kadaluarsa dalam 1 menit.")
    return "\n".join(lines)

async def cmd_getkey(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if update.effective_chat.type != "private":
        log_user_activity(user.id, user.username, "GETKEY", "Ditolak: Bukan chat pribadi")
        await update.message.reply_text("❌ Perintah ini hanya di chat pribadi\nChat bot @INDapkBot.", parse_mode="Markdown")
        return

    wa = str(user.id)
    if not await check_user_registered(wa):
        log_user_activity(user.id, user.username, "GETKEY", "Ditolak: Belum terdaftar")
        await update.message.reply_text("⚠️ *AKSES DITOLAK*\n\nKetik /daftar untuk registrasi.", parse_mode="Markdown")
        return

    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "GETKEY", "Format salah")
        await update.message.reply_text("❌ Format: /getkey IDGAME", parse_mode="Markdown")
        return

    game_id = args[0]
    if game_id.isdigit():
        game_id = f"GAME-{game_id}"

    log_user_activity(user.id, user.username, "GETKEY", f"Mencari game {game_id}")
    waiting = await update.message.reply_text("⏳ Mengambil data game.", parse_mode="Markdown")

    j = await get_game_data(game_id)
    try:
        await schedule_message_delete(context, update.effective_chat.id, waiting.message_id, 300)
    except Exception:
        pass

    if j.get("status") == "success" and j.get("data", {}).get("links"):
        links = j["data"]["links"]
        caption = build_selection_message(j)

        # kirim pilihan (foto+caption bila muat), simpan message_id untuk dihapus saat user memilih
        sent_msgs = await send_selection_with_image(update, context, caption, game_id, j)
        selection_msg_ids = [m.message_id for m in sent_msgs]

        download_choices[user.id] = {
            "type": "key",
            "game_id": game_id,
            "links": links,
            "start": datetime.utcnow().timestamp(),
            "selection_msg_ids": selection_msg_ids,
            "chat_id": update.effective_chat.id,
        }
        log_user_activity(user.id, user.username, "GETKEY", f"Menampilkan opsi untuk {game_id}")

        context.job_queue.run_once(
            job_clear_choice, when=60, chat_id=update.effective_chat.id,
            name=f"dlc-{user.id}", data={"user_id": user.id}
        )
    else:
        log_user_activity(user.id, user.username, "GETKEY", f"Game {game_id} tidak ditemukan")
        await update.message.reply_text(f"❌ Game dengan ID {game_id} tidak ditemukan.", parse_mode="Markdown")



async def cmd_download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if update.effective_chat.type != "private":
        log_user_activity(user.id, user.username, "DOWNLOAD", "Ditolak: Bukan chat pribadi")
        await update.message.reply_text("❌ Perintah ini hanya di chat pribadi\nChat bot @INDapkBot.", parse_mode="Markdown")
        return

    wa = str(user.id)
    if not await check_user_registered(wa):
        log_user_activity(user.id, user.username, "DOWNLOAD", "Ditolak: Belum terdaftar")
        await update.message.reply_text("⚠️ *AKSES DITOLAK*\n\nKetik /daftar untuk registrasi.", parse_mode="Markdown")
        return

    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "DOWNLOAD", "Format salah")
        await update.message.reply_text("❌ Format: /getkey IDGAME", parse_mode="Markdown")
        return

    game_id = args[0]
    if game_id.isdigit():
        game_id = f"GAME-{game_id}"

    log_user_activity(user.id, user.username, "DOWNLOAD", f"Mencari game {game_id}")
    waiting = await update.message.reply_text("⏳ Mengambil data game.", parse_mode="Markdown")

    j = await get_game_data(game_id)
    try:
        await schedule_message_delete(context, update.effective_chat.id, waiting.message_id, 300)
    except Exception:
        pass

    if j.get("status") == "success" and j.get("data", {}).get("links"):
        links = j["data"]["links"]
        caption = build_selection_message(j)

        # kirim pilihan (foto+caption bila muat), simpan message_id untuk dihapus saat user memilih
        sent_msgs = await send_selection_with_image(update, context, caption, game_id, j)
        selection_msg_ids = [m.message_id for m in sent_msgs]

        download_choices[user.id] = {
            "type": "link",
            "game_id": game_id,
            "links": links,
            "start": datetime.utcnow().timestamp(),
            "selection_msg_ids": selection_msg_ids,
            "chat_id": update.effective_chat.id,
        }
        log_user_activity(user.id, user.username, "DOWNLOAD", f"Menampilkan opsi untuk {game_id}")

        context.job_queue.run_once(
            job_clear_choice, when=60, chat_id=update.effective_chat.id,
            name=f"dlc-{user.id}", data={"user_id": user.id}
        )
    else:
        log_user_activity(user.id, user.username, "DOWNLOAD", f"Game {game_id} tidak ditemukan")
        await update.message.reply_text(f"❌ Game dengan ID {game_id} tidak ditemukan.", parse_mode="Markdown")





async def job_clear_choice(context: CallbackContext):
    data = context.job.data or {}
    uid = data.get("user_id")
    if uid in download_choices:
        download_choices.pop(uid, None)
        try:
            log_user_activity(uid, None, "CLEAR_CHOICE", "Waktu pemilihan habis")
            await context.bot.send_message(chat_id=context.job.chat_id, text="⏰ Waktu pemilihan habis. Ulangi perintah.", parse_mode="Markdown")
        except Exception:
            pass

async def handle_download_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    st = download_choices.get(user.id)
    if not st:
        return False

    choice_txt = (update.message.text or "").strip()
    if not choice_txt.isdigit():
        log_user_activity(user.id, user.username, "DOWNLOAD_CHOICE", "Pilihan tidak valid")
        await update.message.reply_text("⚠️ Pilih angka yang valid.", parse_mode="Markdown")
        return True

    idx = int(choice_txt) - 1
    links = st["links"]
    if idx < 0 or idx >= len(links):
        log_user_activity(user.id, user.username, "DOWNLOAD_CHOICE", "Pilihan di luar rentang")
        await update.message.reply_text("❌ Pilihan di luar rentang.", parse_mode="Markdown")
        return True

    # === HAPUS pesan pilihan sebelumnya (termasuk foto-bercaption bila ada) ===
    try:
        chat_id = st.get("chat_id", update.effective_chat.id)
        for mid in st.get("selection_msg_ids", []):
            try:
                await context.bot.delete_message(chat_id=chat_id, message_id=mid)
            except Exception as e:
                logger.debug(f"Gagal hapus pesan {mid}: {e}")
    except Exception:
        pass

    chosen = links[idx]
    download_choices.pop(user.id, None)
    log_user_activity(user.id, user.username, "DOWNLOAD_CHOICE", f"Memilih opsi {idx+1} untuk {st['game_id']}")

    if st["type"] == "key":
        await process_key_payment(update, context, chosen)
    else:
        await process_link_payment(update, context, chosen)
    return True


async def process_key_payment(update: Update, context: ContextTypes.DEFAULT_TYPE, link_data: Dict):
    user = update.effective_user
    wa = str(user.id)
    log_user_activity(user.id, user.username, "KEY_PAYMENT", "Memulai proses pembayaran key")
    await update.message.reply_text("⏳ Sedang memverifikasi.", parse_mode="Markdown")
    ud = await get_user_data(wa)
    if ud.get("status") != "success":
        log_user_activity(user.id, user.username, "KEY_PAYMENT", "Gagal verifikasi user")
        await update.message.reply_text("❌ Gagal memverifikasi status user.", parse_mode="Markdown")
        return
    d = ud["data"]
    if d.get("status") == PRICING["PREMIUM_STATUS"]:
        log_user_activity(user.id, user.username, "KEY_PAYMENT", "Akses gratis (premium)")
        msg = (
            "✨ *ANDA BERLANGGANAN — AKSES GRATIS*\n\n"
            f"🎮 *{link_data.get('game_id','')} - {link_data.get('nama_game','')}* Via {link_data.get('cloud_download','')}\n\n"
            f"🔑 *Key {link_data.get('cloud_download','')}:* {link_data.get('key','-')}\n"
            f"🔗 Shareable Link: {link_data.get('shareable_link','-')}\n\n"
            "⚠️ *Key ini akan direset setiap 24 jam*"
        )
        await update.message.reply_text(msg, parse_mode="Markdown")
        return

    saldo = int(d.get("saldo", 0))
    if saldo < PRICING["KEY"]:
        log_user_activity(user.id, user.username, "KEY_PAYMENT", f"Saldo tidak cukup: {saldo}")
        await update.message.reply_text(
            f"❌ Saldo tidak cukup.\nButuh {format_price(PRICING['KEY'])}, saldo Anda {format_price(saldo)}\n\nKetik /topup <jumlah> untuk isi saldo.",
            parse_mode="Markdown",
        )
        return

    get_key_states[user.id] = {"link": link_data, "start": datetime.utcnow().timestamp()}
    log_user_activity(user.id, user.username, "KEY_PAYMENT", "Meminta konfirmasi pembelian")
    msg = (
        "🔑 *KONFIRMASI PEMBELIAN KEY*\n\n"
        f"🎮 *{link_data.get('game_id','')} - {link_data.get('nama_game','')}* Via {link_data.get('cloud_download','')}\n"
        f"💳 *Biaya: {format_price(PRICING['KEY'])}*\n"
        f"💰 *Saldo Anda: {format_price(saldo)}*\n\n"
        "Balas dengan *YA* untuk beli atau *TIDAK* untuk batal.\n"
        "⏰ Kadaluarsa dalam 3 menit."
    )
    await update.message.reply_text(msg, parse_mode="Markdown")
    context.job_queue.run_once(job_clear_key_confirm, when=180, chat_id=update.effective_chat.id, data={"user_id": user.id})

# (opsional, agar saat timeout 60 detik pesan pilihannya juga ikut dihapus)
async def job_clear_choice(context: CallbackContext):
    data = context.job.data or {}
    uid = data.get("user_id")
    st = download_choices.pop(uid, None)
    try:
        if st:
            for mid in st.get("selection_msg_ids", []):
                try:
                    await context.bot.delete_message(chat_id=context.job.chat_id, message_id=mid)
                except Exception:
                    pass
        await context.bot.send_message(
            chat_id=context.job.chat_id,
            text="⏰ Waktu pemilihan habis. Ulangi perintah.",
            parse_mode="Markdown"
        )
    except Exception:
        pass


async def process_link_payment(update: Update, context: ContextTypes.DEFAULT_TYPE, link_data: Dict):
    user = update.effective_user
    wa = str(user.id)
    log_user_activity(user.id, user.username, "LINK_PAYMENT", "Memulai proses pembayaran link")

    # Pesan status awal + auto-delete 5 menit
    verif_msg = await update.message.reply_text("⏳ Sedang memverifikasi.", parse_mode="Markdown")
    try:
        await schedule_message_delete(context, update.effective_chat.id, verif_msg.message_id, 300)
    except Exception:
        pass

    # ===== helper lokal: cari screenshot & kirim foto+caption jika muat =====
    CAPTION_LIMIT = 1024

    async def _find_screenshot() -> Optional[str]:
        # dari link_data dulu
        url = (link_data.get("screenshot_url") or link_data.get("screenshot") or "").strip()
        if url and url.lower().startswith("http"):
            return url
        # fallback dari detail game
        try:
            j = await get_game_data(link_data.get("game_id", ""))
            data = j.get("data", {}) if isinstance(j, dict) else {}
            url = (data.get("screenshot_url") or data.get("screenshot") or "").strip()
            if url and url.lower().startswith("http"):
                return url
            for ln in data.get("links", []) or []:
                u = (ln.get("screenshot_url") or ln.get("screenshot") or "").strip()
                if u and u.lower().startswith("http"):
                    return u
        except Exception:
            pass
        # fallback terakhir: cari berdasarkan nama game di listAll
        try:
            base = extract_base_game_name(link_data.get("nama_game", ""))
            if base:
                for g in (await get_all_games()):
                    nm = g.get("nama_game", "")
                    if base.lower() in nm.lower():
                        u = (g.get("screenshot_url") or g.get("screenshot") or "").strip()
                        if u and u.lower().startswith("http"):
                            return u
        except Exception:
            pass
        return None

    async def _send_with_optional_photo(caption_text: str) -> list:
        """
        Kirim foto+caption (satu pesan) bila memungkinkan; kalau gagal atau caption > limit:
        kirim foto caption pendek + teks; kalau tak ada foto -> kirim teks saja.
        Return: list[telegram.Message] yang terkirim (untuk auto-delete).
        """
        sent = []
        try:
            screenshot_url = await _find_screenshot()
            if screenshot_url:
                if caption_text and len(caption_text) <= CAPTION_LIMIT:
                    m = await context.bot.send_photo(
                        chat_id=update.effective_chat.id,
                        photo=screenshot_url,
                        caption=caption_text,
                        parse_mode="Markdown"
                    )
                    sent.append(m)
                else:
                    m1 = await context.bot.send_photo(
                        chat_id=update.effective_chat.id,
                        photo=screenshot_url,
                        caption="Screenshot gamenya"
                    )
                    sent.append(m1)
                    m2 = await context.bot.send_message(
                        chat_id=update.effective_chat.id,
                        text=caption_text,
                        parse_mode="Markdown",
                        disable_web_page_preview=True
                    )
                    sent.append(m2)
                return sent
        except Exception as e:
            logger.warning(f"LINK_PAYMENT: kirim foto gagal, fallback teks. Err={e}")

        # Fallback: kirim teks
        m = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=caption_text,
            parse_mode="Markdown",
            disable_web_page_preview=True
        )
        sent.append(m)
        return sent

    # ===== verifikasi user =====
    ud = await get_user_data(wa)
    if ud.get("status") != "success":
        log_user_activity(user.id, user.username, "LINK_PAYMENT", "Gagal verifikasi user")
        err = await update.message.reply_text("❌ Gagal memverifikasi status user.", parse_mode="Markdown")
        try:
            await schedule_message_delete(context, update.effective_chat.id, err.message_id, 300)
        except Exception:
            pass
        return
    
    d = ud["data"]

    # ===== premium: gratis =====
    if d.get("status") == PRICING["PREMIUM_STATUS"]:
        log_user_activity(user.id, user.username, "LINK_PAYMENT", "Akses gratis (premium)")
        msg = (
            "✨ *ANDA BERLANGGANAN — AKSES GRATIS*\n\n"
            f"🎮 *{link_data.get('game_id','')} - {link_data.get('nama_game','')}* Via {link_data.get('cloud_download','')}\n\n"
            f"🌐 *Link Game:* {link_data.get('link_tujuan','-')}\n"
        )
        if link_data.get("link_dengan_iklan"):
            msg += f"📢 *Link dengan iklan:* {link_data['link_dengan_iklan']}\n"
        msg += "\n⚠️ Jangan bagikan link ini ke orang lain."

        sent_msgs = await _send_with_optional_photo(msg)
        for m in sent_msgs:
            try:
                await schedule_message_delete(context, m.chat_id, m.message_id, 300)
            except Exception:
                pass
        return

    # ===== cek saldo =====
    saldo = int(d.get("saldo", 0))
    if saldo < PRICING["DIRECT_LINK"]:
        log_user_activity(user.id, user.username, "LINK_PAYMENT", f"Saldo tidak cukup: {saldo}")
        if link_data.get("link_dengan_iklan"):
            msg = (
                "⚠️ *SALDO TIDAK CUKUP*\n\n"
                "Anda bisa download versi dengan iklan:\n"
                f"🎮 Nama Game: {link_data.get('nama_game','-')}\n"
                f"🔗 Link Game: {link_data['link_dengan_iklan']}\n\n"
                "Atau Berlanggan untuk akses semua game tanpa iklan:\n"
                f"💳 Butuh: {format_price(PRICING['DIRECT_LINK'])}\n"
                f"💰 Saldo Anda: {format_price(saldo)}\n\n"
                "Ketik /belipremium - Untuk berlangganan\n"
                "Ketik /topup <jumlah> untuk isi saldo."
            )
        else:
            msg = (
                "❌ *SALDO TIDAK CUKUP*\n\n"
                f"💳 Butuh: {format_price(PRICING['DIRECT_LINK'])}\n"
                f"💰 Saldo Anda: {format_price(saldo)}\n\n"
                "Ketik /topup <jumlah> untuk isi saldo."
            )

        sent_msgs = await _send_with_optional_photo(msg)
        for m in sent_msgs:
            try:
                await schedule_message_delete(context, m.chat_id, m.message_id, 300)
            except Exception:
                pass
        return

    # ===== saldo cukup → konfirmasi pembelian =====
    get_link_states[user.id] = {"link": link_data, "start": datetime.utcnow().timestamp()}
    log_user_activity(user.id, user.username, "LINK_PAYMENT", "Meminta konfirmasi pembelian")

    msg = (
        "🔗 *KONFIRMASI PEMBELIAN LINK*\n\n"
        f"🎮 *{link_data.get('game_id','')} - {link_data.get('nama_game','')}* Via {link_data.get('cloud_download','')}\n"
        f"💳 *Biaya: {format_price(PRICING['DIRECT_LINK'])}*\n"
        f"💰 *Saldo Anda: {format_price(saldo)}*\n"
    )
    if link_data.get("link_dengan_iklan"):
        msg += f"🔗 *Link Download Dengan Iklan:* {link_data['link_dengan_iklan']}\n"
    msg += "\nBalas *YA* untuk beli atau *TIDAK* untuk batal.\n⏰ Kadaluarsa 3 menit."

    sent_msgs = await _send_with_optional_photo(msg)
    for m in sent_msgs:
        try:
            await schedule_message_delete(context, m.chat_id, m.message_id, 300)
        except Exception:
            pass

    context.job_queue.run_once(
        job_clear_link_confirm, when=180, chat_id=update.effective_chat.id,
        data={"user_id": user.id}
    )



async def job_clear_link_confirm(context: CallbackContext):
    uid = context.job.data.get("user_id")
    if uid in get_link_states:
        get_link_states.pop(uid, None)
        try:
            log_user_activity(uid, None, "LINK_CONFIRM", "Waktu konfirmasi habis")
            await context.bot.send_message(chat_id=context.job.chat_id, text="⏰ Waktu konfirmasi habis.", parse_mode="Markdown")
        except Exception:
            pass

async def handle_key_link_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    text = (update.message.text or "").strip().lower()
    msg = update.effective_message              # aman untuk message/callback/channel post
    if not msg:
        return False
    text = ((getattr(msg, "text", None) or getattr(msg, "caption", None) or "")
            .strip().lower())
    if not text:
        return False

    # Key confirm
    if user.id in get_key_states and text in {"ya", "y", "yes", "iya"}:
        st = get_key_states.pop(user.id, None)
        link = st["link"]
        ud = await get_user_data(str(user.id))
        if ud.get("status") != "success":
            log_user_activity(user.id, user.username, "KEY_CONFIRM", "Gagal memotong saldo")
            await update.message.reply_text("❌ Gagal memotong saldo.", parse_mode="Markdown")
            return True
        cur = int(ud["data"].get("saldo", 0))
        new_saldo = max(0, cur - PRICING["KEY"])
        res = await update_user_saldo_set(str(user.id), new_saldo)
        if res.get("status") == "success":
            log_user_activity(user.id, user.username, "KEY_CONFIRM", f"Berhasil membeli key, saldo baru: {new_saldo}")
            msg = (
                "✅ *PEMBELIAN KEY BERHASIL*\n\n"
                f"🎮 *{link.get('game_id','')} - {link.get('nama_game','')}* Via {link.get('cloud_download','')}\n"
                f"💳 Biaya: {format_price(PRICING['KEY'])}\n"
                f"💵 Sisa saldo: {format_price(new_saldo)}\n\n"
                f"🔑 *Key {link.get('cloud_download','')}:* {link.get('key','-')}\n"
                f"🔗 Shareable Link: {link.get('shareable_link','-')}\n\n"
                "⚠️ *Key direset setiap 24 jam*"
            )
            await update.message.reply_text(msg, parse_mode="Markdown")
        else:
            log_user_activity(user.id, user.username, "KEY_CONFIRM", "Gagal memproses pembayaran")
            await update.message.reply_text("❌ Gagal memproses pembayaran.", parse_mode="Markdown")
        return True
    if user.id in get_key_states and text in {"tidak", "t", "no", "gak"}:
        log_user_activity(user.id, user.username, "KEY_CONFIRM", "Pembelian dibatalkan")
        get_key_states.pop(user.id, None)
        await update.message.reply_text("❌ Pembelian key dibatalkan.", parse_mode="Markdown")
        return True

    # Link confirm
    if user.id in get_link_states and text in {"ya", "y", "yes", "iya"}:
        st = get_link_states.pop(user.id, None)
        link = st["link"]
        ud = await get_user_data(str(user.id))
        if ud.get("status") != "success":
            log_user_activity(user.id, user.username, "LINK_CONFIRM", "Gagal memotong saldo")
            await update.message.reply_text("❌ Gagal memotong saldo.", parse_mode="Markdown")
            return True
        cur = int(ud["data"].get("saldo", 0))
        if cur < PRICING["DIRECT_LINK"]:
            log_user_activity(user.id, user.username, "LINK_CONFIRM", f"Saldo tidak cukup: {cur}")
            await update.message.reply_text(f"❌ Saldo tidak cukup. Saldo: {format_price(cur)}", parse_mode="Markdown")
            return True
        new_saldo = cur - PRICING["DIRECT_LINK"]
        res = await update_user_saldo_set(str(user.id), new_saldo)
        if res.get("status") == "success":
            log_user_activity(user.id, user.username, "LINK_CONFIRM", f"Berhasil membeli link, saldo baru: {new_saldo}")
            msg = (
                "✅ *PEMBELIAN LINK BERHASIL*\n\n"
                f"🎮 *{link.get('game_id','')} - {link.get('nama_game','')}* Via {link.get('cloud_download','')}\n"
                f"💳 Biaya: {format_price(PRICING['DIRECT_LINK'])}\n"
                f"💵 Sisa saldo: {format_price(new_saldo)}\n\n"
                f"🌐 *Link Game:* {link.get('link_tujuan','-')}"
            )
            if link.get("link_dengan_iklan"):
                msg += f"\n📢 Dengan iklan: {link['link_dengan_iklan']}"
            await update.message.reply_text(msg, parse_mode="Markdown")
        else:
            log_user_activity(user.id, user.username, "LINK_CONFIRM", "Gagal memproses pembayaran")
            await update.message.reply_text("❌ Gagal memproses pembayaran.", parse_mode="Markdown")
        return True
    if user.id in get_link_states and text in {"tidak", "t", "no", "gak"}:
        log_user_activity(user.id, user.username, "LINK_CONFIRM", "Pembelian dibatalkan")
        get_link_states.pop(user.id, None)
        await update.message.reply_text("❌ Pembelian link dibatalkan.", parse_mode="Markdown")
        return True

    return False

# ============================================
# PREMIUM (belipremium)
# ============================================
async def cmd_belipremium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    wa = str(user.id)
    if not await check_user_registered(wa):
        log_user_activity(user.id, user.username, "PREMIUM", "Akses ditolak: Belum terdaftar")
        await update.message.reply_text("⚠️ *AKSES DITOLAK*\n\nKetik /daftar untuk registrasi.", parse_mode="Markdown")
        return
    
    log_user_activity(user.id, user.username, "PREMIUM", "Memulai proses berlangganan")
    ud = await get_user_data(wa)
    if ud.get("status") != "success":
        log_user_activity(user.id, user.username, "PREMIUM", "Gagal memeriksa status user")
        await update.message.reply_text("❌ Gagal memeriksa status user.", parse_mode="Markdown")
        return
    
    d = ud["data"]
    if d.get("status") == PRICING["PREMIUM_STATUS"] and d.get("premium_expiry"):
        try:
            expiry = datetime.fromisoformat(d["premium_expiry"])
            days_left = (expiry - datetime.utcnow()).days
            
            # MODIFIKASI: Format tanggal menjadi Tahun-Bulan-Tanggal
            month_names = {
                1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                9: "September", 10: "Oktober", 11: "November", 12: "Desember"
            }
            expiry_str = f"{expiry.year}-{month_names[expiry.month]}-{expiry.day}"
            
            log_user_activity(user.id, user.username, "PREMIUM", f"Sudah berlangganan, sisa {days_left} hari")
            await update.message.reply_text(
                "✨ *ANDA SUDAH BERLANGGANAN*\n\n"
                f"📅 Berlaku hingga: {expiry_str}\n"
                f"⏰ Sisa waktu: {max(0, days_left)} hari\n\n"
                "Anda bisa memperpanjang sebelum masa berlaku habis.",
                parse_mode="Markdown",
            )
        except Exception as e:
            log_user_activity(user.id, user.username, "PREMIUM", f"Error cek masa aktif: {str(e)}")

    msg = (
        "💎 *Berlangganan*\n\n"
        "🌟 *Keuntungan Berlangganan:*\n"
        "• Akses gratis ke semua fitur\n"
        "• Download unlimited\n"
        "• Prioritas support\n"
        "• Tanpa biaya tambahan\n\n"
        f"💳 *Pilih Paket Berlangganan:*\n"
        f"1️⃣ {format_price(PREMIUM_PRICING['ONE_MONTH'])} (1 Bulan)\n"
        f"2️⃣ {format_price(PREMIUM_PRICING['TWO_MONTHS'])} (2 Bulan) 💰 *HEMAT*\n"
        "3️⃣ Batalkan\n\n"
        "Balas dengan angka (1/2/3). ⏰ 1 menit."
    )
    await update.message.reply_text(msg, parse_mode="Markdown")
    premium_choices[user.id] = {
        "timestamp": datetime.utcnow().timestamp(),
        "currentSaldo": int(d.get("saldo", 0)),
        "currentStatus": d.get("status"),
        "currentExpiry": d.get("premium_expiry"),
    }
    log_user_activity(user.id, user.username, "PREMIUM", "Menampilkan pilihan paket")
    context.job_queue.run_once(job_clear_premium_choice, when=60, chat_id=update.effective_chat.id, data={"user_id": user.id})


async def job_clear_premium_choice(context: CallbackContext):
    uid = context.job.data.get("user_id")
    if uid in premium_choices:
        premium_choices.pop(uid, None)
        try:
            log_user_activity(uid, None, "PREMIUM", "Waktu pemilihan habis")
            await context.bot.send_message(chat_id=context.job.chat_id, text="⏰ Waktu pemilihan Berlangganan habis.", parse_mode="Markdown")
        except Exception as e:
            log_user_activity(uid, None, "PREMIUM", f"Error clear choice: {str(e)}")

async def handle_premium_number_or_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    txt = (update.message.text or "").strip().lower()

    # Step 1: choose package number
    if user.id in premium_choices and txt in {"1", "2", "3"}:
        if txt == "3":
            premium_choices.pop(user.id, None)
            log_user_activity(user.id, user.username, "PREMIUM", "Pembelian dibatalkan")
            await update.message.reply_text("❌ Pembelian Berlangganan dibatalkan.", parse_mode="Markdown")
            return True
        
        data = premium_choices[user.id]
        if txt == "1":
            price, duration, pkg = PREMIUM_PRICING["ONE_MONTH"], PREMIUM_PRICING["DURATION_1"], "1 Bulan"
        else:
            price, duration, pkg = PREMIUM_PRICING["TWO_MONTHS"], PREMIUM_PRICING["DURATION_2"], "2 Bulan"
        
        saldo = data["currentSaldo"]
        if saldo < price:
            log_user_activity(user.id, user.username, "PREMIUM", f"Saldo tidak cukup: {saldo}")
            await update.message.reply_text(
                f"❌ Saldo tidak cukup.\nButuh {format_price(price)}, saldo Anda {format_price(saldo)}\n\nKetik /topup <jumlah> untuk isi saldo.",
                parse_mode="Markdown",
            )
            premium_choices.pop(user.id, None)
            return True
        
        # Ask confirmation
        premium_confirm_states[user.id] = {"price": price, "duration": duration, "start": datetime.utcnow().timestamp()}
        msg = (
            "💎 *KONFIRMASI BERLANGGANAN*\n\n"
            f"Paket: *{pkg}* — Harga: *{format_price(price)}*\n"
            f"Saldo Anda: *{format_price(saldo)}*\n\n"
            "Balas *YA* untuk membeli / *TIDAK* untuk batal.\n⏰ 3 menit."
        )
        await update.message.reply_text(msg, parse_mode="Markdown")
        premium_choices.pop(user.id, None)
        log_user_activity(user.id, user.username, "PREMIUM", f"Meminta konfirmasi paket {pkg}")
        context.job_queue.run_once(job_clear_premium_confirm, when=180, chat_id=update.effective_chat.id, data={"user_id": user.id})
        return True

    # Step 2: confirm
    if user.id in premium_confirm_states and txt in {"ya", "y", "yes", "iya"}:
        st = premium_confirm_states.pop(user.id, None)
        price, duration = st["price"], st["duration"]
        ud = await get_user_data(str(user.id))
        if ud.get("status") != "success":
            log_user_activity(user.id, user.username, "PREMIUM", "Gagal memproses berlangganan")
            await update.message.reply_text("❌ Gagal memproses Berlangganan.", parse_mode="Markdown")
            return True
        
        cur = int(ud["data"].get("saldo", 0))
        if cur < price:
            log_user_activity(user.id, user.username, "PREMIUM", f"Saldo tidak cukup saat konfirmasi: {cur}")
            await update.message.reply_text(f"❌ Saldo tidak cukup. Saldo: {format_price(cur)}", parse_mode="Markdown")
            return True
        
        new_saldo = cur - price
        # Set premium expiry
        expiry = datetime.utcnow() + timedelta(days=duration * 30)
        
        # MODIFIKASI: Format tanggal menjadi Tahun-Bulan-Tanggal
        month_names = {
            1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
            5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
            9: "September", 10: "Oktober", 11: "November", 12: "Desember"
        }
        expiry_str = f"{expiry.year}-{month_names[expiry.month]}-{expiry.day}"
        
        # Update saldo & status (tetap gunakan format ISO untuk penyimpanan)
        expiry_iso = expiry.strftime("%Y-%m-%dT%H:%M:%S")
        res1 = await update_user_saldo_set(str(user.id), new_saldo)
        res2 = await update_user_status(str(user.id), PRICING["PREMIUM_STATUS"], premium_expiry=expiry_iso)
        
        if res1.get("status") == "success" and res2.get("status") == "success":
            log_user_activity(user.id, user.username, "PREMIUM", f"Berlangganan berhasil: {duration} bulan, saldo baru {new_saldo}")
            msg = (
                "✅ *BERLANGGANAN AKTIF*\n\n"
                f"💳 Biaya: {format_price(price)}\n"
                f"📅 Berlaku hingga: {expiry_str}\n"
                f"⏰ Masa berlaku: {duration} bulan\n\n"
                "🌟 *Keuntungan Berlangganan:*\n"
                "✅ Akses gratis ke semua fitur\n"
                "✅ Download unlimited tanpa biaya\n"
                "✅ Prioritas support dari admin\n"
                "✅ Fitur eksklusif\n\n"
                "Ketik /profile untuk cek status Berlangganan Anda."
            )
            await update.message.reply_text(msg, parse_mode="Markdown")
        else:
            log_user_activity(user.id, user.username, "PREMIUM", "Gagal memproses pembelian")
            await update.message.reply_text("❌ Gagal memproses pembelian Berlangganan.", parse_mode="Markdown")
        return True

    if user.id in premium_confirm_states and txt in {"tidak", "t", "no", "gak"}:
        premium_confirm_states.pop(user.id, None)
        log_user_activity(user.id, user.username, "PREMIUM", "Konfirmasi dibatalkan")
        await update.message.reply_text("❌ Pembelian Berlangganan dibatalkan.", parse_mode="Markdown")
        return True

    return False

async def job_clear_premium_confirm(context: CallbackContext):
    uid = context.job.data.get("user_id")
    if uid in premium_confirm_states:
        premium_confirm_states.pop(uid, None)
        try:
            log_user_activity(uid, None, "PREMIUM", "Waktu konfirmasi habis")
            await context.bot.send_message(chat_id=context.job.chat_id, text="⏰ Waktu konfirmasi Berlangganan habis.", parse_mode="Markdown")
        except Exception as e:
            log_user_activity(uid, None, "PREMIUM", f"Error clear confirm: {str(e)}")

# ============================================
# GAME LISTS / SEARCH / SHARE
# ============================================
def _group_games_by_platform_and_format(games: List[Dict]) -> Dict[str, List[Dict]]:
    """Group games by platform and format with proper ID handling"""
    log_user_activity(0, None, "GAME_LIST", "Grouping games by platform and format")
    grouped: Dict[str, Dict[str, Dict]] = {}
    
    for g in games:
        game_name = g.get("nama_game", "")
        game_id = str(g.get("game_id", "")).replace("GAME-", "")
        
        # Skip if ID is invalid
        if not game_id.isdigit():
            continue
            
        plat = detect_game_platform(game_name)
        base_name = extract_base_game_name(game_name)
        fmt = detect_file_format(game_name)
        
        if plat not in grouped:
            grouped[plat] = {}
            
        if base_name not in grouped[plat]:
            grouped[plat][base_name] = {
                "nama_game": base_name,
                "formats": {},
                "allIds": {}
            }
            
        if fmt not in grouped[plat][base_name]["formats"]:
            grouped[plat][base_name]["formats"][fmt] = []
            grouped[plat][base_name]["allIds"][fmt] = []
            
        # Add only if ID is valid and not duplicate
        if game_id not in grouped[plat][base_name]["allIds"][fmt]:
            grouped[plat][base_name]["formats"][fmt].append(g)
            grouped[plat][base_name]["allIds"][fmt].append(game_id)
    
    # Convert to final structure
    result = {}
    for plat, games_dict in grouped.items():
        result[plat] = []
        for base_name, game_data in games_dict.items():
            # Get first valid ID
            first_id = None
            for fmt_ids in game_data["allIds"].values():
                if fmt_ids:
                    first_id = fmt_ids[0]
                    break
                    
            if not first_id:
                continue
                
            result[plat].append({
                "nama_game": base_name,
                "formats": game_data["formats"],
                "allIds": game_data["allIds"],
                "isCombined": True,
                "game_id": first_id,
            })
    
    log_user_activity(0, None, "GAME_LIST", f"Grouped into {len(result)} platforms")
    return result


def _format_game_entry(game: Dict, platform: str) -> str:
    """Improved game entry formatting with proper ID handling"""
    if game.get("isCombined"):
        # For Android and Vita, show simple format
        if platform in ["Android", "PS Vita"]:
            first_id = None
            for fmt_ids in game["allIds"].values():
                if fmt_ids:
                    first_id = fmt_ids[0]
                    break
            
            if not first_id:
                return f"⚠️ {game['nama_game']} (ID tidak valid)"
                
            icon = "📱" if platform == "Android" else "🎮"
            return f"{icon} *{game['nama_game']}*\n🆔 ID: {first_id}"
        else:
            # For other platforms, show all formats
            lines = [f"🎮 *{game['nama_game']}*"]
            for fmt, ids in game["allIds"].items():
                if ids and fmt != "Unknown":
                    lines.append(f"   🏷️ {fmt}: {', '.join(ids)}")
            return "\n".join(lines)
    else:
        gid = str(game.get("game_id", ""))
        if not gid.isdigit():
            return f"⚠️ {game.get('nama_game', '')} (ID tidak valid)"
        return f"🎮 *{game.get('nama_game', '')}*\n🆔 ID: {gid}"


async def send_game_page(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int, platform: str, page: int = 1):
    """Send game page with proper ID validation and auto-delete"""
    log_user_activity(user_id, update.effective_user.username if update.effective_user else None, 
                     "GAME_LIST", f"Request {platform} page {page}")
    
    # Get or cache games
    if user_id not in game_pagination_state or game_pagination_state[user_id]["platform"] != platform:
        all_games = await get_all_games()
        grouped = _group_games_by_platform_and_format(all_games)
        lst = grouped.get(platform, [])
        
        # Sort alphabetically
        lst.sort(key=lambda x: x.get("nama_game", "").lower())
        
        game_pagination_state[user_id] = {
            "platform": platform,
            "page": 1,
            "games": lst,
            "total_pages": math.ceil(len(lst) / 10) if lst else 1
        }
    
    state = game_pagination_state[user_id]
    games = state["games"]
    total_pages = max(1, state["total_pages"])
    page = max(1, min(page, total_pages))
    state["page"] = page
    
    # Get games for current page
    page_games = games[(page-1)*10 : page*10]
    
    if not page_games:
        log_user_activity(user_id, update.effective_user.username if update.effective_user else None,
                         "GAME_LIST", f"No games found for {platform}")
        no_games_msg = await update.message.reply_text(f"📭 Tidak ada game {platform} yang valid ditemukan.")
        await schedule_message_delete(context, update.effective_chat.id, no_games_msg.message_id, 60)
        return
    
    # Build message
    platform_icons = {
        "PS Vita": "🎮",
        "Switch": "🎮",
        "PS2": "🎮", 
        "PSP": "🎮",
        "Wii": "🎮",
        "Android": "📱"
    }
    
    header = f"{platform_icons.get(platform, '🎮')} *DAFTAR GAME {platform.upper()}* (Halaman {page}/{total_pages})\n"
    message = header + "\n"
    
    for i, game in enumerate(page_games, (page-1)*10 + 1):
        message += f"{i}. {_format_game_entry(game, platform)}\n\n"
    
    # Add navigation buttons
    buttons = []
    
    # Previous button
    if page > 1:
        buttons.append(InlineKeyboardButton("⬅️", callback_data=f"game_nav:{platform}:{page-1}"))
    
    # Page number buttons (max 5 pages around current page)
    start_page = max(1, page - 2)
    end_page = min(total_pages, start_page + 4)
    
    # Adjust if we're near the end
    if end_page - start_page < 4 and start_page > 1:
        start_page = max(1, end_page - 4)
    
    for p in range(start_page, end_page + 1):
        if p == page:
            buttons.append(InlineKeyboardButton(f"•{p}•", callback_data=f"game_nav:{platform}:{p}"))
        else:
            buttons.append(InlineKeyboardButton(str(p), callback_data=f"game_nav:{platform}:{p}"))
    
    # Next button
    if page < total_pages:
        buttons.append(InlineKeyboardButton("➡️", callback_data=f"game_nav:{platform}:{page+1}"))
    
    # Arrange buttons in rows (5 buttons per row max)
    keyboard = []
    for i in range(0, len(buttons), 5):
        keyboard.append(buttons[i:i+5])
    
    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    
    # Add footer
    footer = "\n🔑 /getkey ID • 🔗 /download ID"
    
    # Send game list and schedule delete after 5 minutes
    game_list_msg = await update.message.reply_text(
        message + footer,
        parse_mode="Markdown",
        reply_markup=reply_markup,
        disable_web_page_preview=True
    )
    
    log_user_activity(user_id, update.effective_user.username if update.effective_user else None,
                     "GAME_LIST", f"Sent {platform} page {page}")
    await schedule_message_delete(context, update.effective_chat.id, game_list_msg.message_id, 300)

async def handle_game_navigation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle pagination navigation with auto-delete"""
    query = update.callback_query
    await query.answer()
    
    _, platform, page = query.data.split(":")
    page = int(page)
    user_id = query.from_user.id
    
    log_user_activity(user_id, query.from_user.username, "GAME_NAV", f"Navigating to {platform} page {page}")
    
    # Reuse the same send_game_page logic but for editing
    state = game_pagination_state.get(user_id, {})
    if not state or state["platform"] != platform:
        log_user_activity(user_id, query.from_user.username, "GAME_NAV", "Session expired")
        await query.edit_message_text("⚠️ Sesi telah berakhir. Silakan jalankan perintah lagi.")
        await schedule_message_delete(context, query.message.chat.id, query.message.message_id, 60)
        return
    
    games = state["games"]
    total_pages = state["total_pages"]
    page = max(1, min(page, total_pages))
    state["page"] = page
    
    page_games = games[(page-1)*10 : page*10]
    
    if not page_games:
        log_user_activity(user_id, query.from_user.username, "GAME_NAV", "No games found")
        await query.edit_message_text("⚠️ Tidak ada game yang ditemukan.")
        await schedule_message_delete(context, query.message.chat.id, query.message.message_id, 60)
        return
    
    # Rebuild message (same as send_game_page)
    platform_icons = {
        "PS Vita": "🎮",
        "Switch": "🎮",
        "PS2": "🎮", 
        "PSP": "🎮",
        "Wii": "🎮",
        "Android": "📱"
    }
    
    header = f"{platform_icons.get(platform, '🎮')} *DAFTAR GAME {platform.upper()}* (Halaman {page}/{total_pages})\n"
    message = header + "\n"
    for i, game in enumerate(page_games, (page-1)*10 + 1):
        message += f"{i}. {_format_game_entry(game, platform)}\n\n"
    
    # Rebuild navigation buttons (same as send_game_page)
    buttons = []
    
    # Previous button
    if page > 1:
        buttons.append(InlineKeyboardButton("⬅️", callback_data=f"game_nav:{platform}:{page-1}"))
    
    # Page number buttons (max 5 pages around current page)
    start_page = max(1, page - 2)
    end_page = min(total_pages, start_page + 4)
    
    # Adjust if we're near the end
    if end_page - start_page < 4 and start_page > 1:
        start_page = max(1, end_page - 4)
    
    for p in range(start_page, end_page + 1):
        if p == page:
            buttons.append(InlineKeyboardButton(f"•{p}•", callback_data=f"game_nav:{platform}:{p}"))
        else:
            buttons.append(InlineKeyboardButton(str(p), callback_data=f"game_nav:{platform}:{p}"))
    
    # Next button
    if page < total_pages:
        buttons.append(InlineKeyboardButton("➡️", callback_data=f"game_nav:{platform}:{page+1}"))
    
    # Arrange buttons in rows (5 buttons per row max)
    keyboard = []
    for i in range(0, len(buttons), 5):
        keyboard.append(buttons[i:i+5])
    
    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    footer = "\n🔑 /getkey ID • 🔗 /download ID"
    
    # Edit message and schedule delete after 5 minutes
    await query.edit_message_text(
        text=message + footer,
        parse_mode="Markdown",
        reply_markup=reply_markup,
        disable_web_page_preview=True
    )
    
    log_user_activity(user_id, query.from_user.username, "GAME_NAV", f"Updated to {platform} page {page}")
    await schedule_message_delete(context, query.message.chat.id, query.message.message_id, 300)


async def handle_game_navigation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle pagination navigation with auto-delete"""
    query = update.callback_query
    await query.answer()
    
    _, platform, page = query.data.split(":")
    page = int(page)
    user_id = query.from_user.id
    
    log_user_activity(user_id, query.from_user.username, "GAME_NAV", f"Navigating to {platform} page {page}")
    
    # Reuse the same send_game_page logic but for editing
    state = game_pagination_state.get(user_id, {})
    if not state or state["platform"] != platform:
        log_user_activity(user_id, query.from_user.username, "GAME_NAV", "Session expired")
        await query.edit_message_text("⚠️ Sesi telah berakhir. Silakan jalankan perintah lagi.")
        await schedule_message_delete(context, query.message.chat.id, query.message.message_id, 60)
        return
    
    games = state["games"]
    total_pages = state["total_pages"]
    page = max(1, min(page, total_pages))
    state["page"] = page
    
    page_games = games[(page-1)*10 : page*10]
    
    if not page_games:
        log_user_activity(user_id, query.from_user.username, "GAME_NAV", "No games found")
        await query.edit_message_text("⚠️ Tidak ada game yang ditemukan.")
        await schedule_message_delete(context, query.message.chat.id, query.message.message_id, 60)
        return
    
    # Rebuild message (same as send_game_page)
    platform_icons = {
        "PS Vita": "🎮",
        "Switch": "🎮",
        "PS2": "🎮", 
        "PSP": "🎮",
        "Wii": "🎮",
        "Android": "📱"
    }
    
    header = f"{platform_icons.get(platform, '🎮')} *DAFTAR GAME {platform.upper()}* (Halaman {page}/{total_pages})\n"
    message = header + "\n"
    for i, game in enumerate(page_games, (page-1)*10 + 1):
        message += f"{i}. {_format_game_entry(game, platform)}\n\n"
    
    # Rebuild navigation buttons (same as send_game_page)
    buttons = []
    
    # Previous button
    if page > 1:
        buttons.append(InlineKeyboardButton("⬅️", callback_data=f"game_nav:{platform}:{page-1}"))
    
    # Page number buttons (max 5 pages around current page)
    start_page = max(1, page - 2)
    end_page = min(total_pages, start_page + 4)
    
    # Adjust if we're near the end
    if end_page - start_page < 4 and start_page > 1:
        start_page = max(1, end_page - 4)
    
    for p in range(start_page, end_page + 1):
        if p == page:
            buttons.append(InlineKeyboardButton(f"•{p}•", callback_data=f"game_nav:{platform}:{p}"))
        else:
            buttons.append(InlineKeyboardButton(str(p), callback_data=f"game_nav:{platform}:{p}"))
    
    # Next button
    if page < total_pages:
        buttons.append(InlineKeyboardButton("➡️", callback_data=f"game_nav:{platform}:{page+1}"))
    
    # Arrange buttons in rows (5 buttons per row max)
    keyboard = []
    for i in range(0, len(buttons), 5):
        keyboard.append(buttons[i:i+5])
    
    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    footer = "\n🔑 /getkey ID • 🔗 /download ID"
    
    # Edit message and schedule delete after 5 minutes
    await query.edit_message_text(
        text=message + footer,
        parse_mode="Markdown",
        reply_markup=reply_markup,
        disable_web_page_preview=True
    )
    
    log_user_activity(user_id, query.from_user.username, "GAME_NAV", f"Updated to {platform} page {page}")
    await schedule_message_delete(context, query.message.chat.id, query.message.message_id, 300)


async def cmd_switch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "GAME_LIST", "Requesting Switch games")
    
    # Send loading message and schedule delete
    loading_msg = await update.message.reply_text("⏳ Mengambil daftar game Switch...")
    await schedule_message_delete(context, update.effective_chat.id, loading_msg.message_id, 60)
    
    await send_game_page(update, context, user.id, "Switch")

async def cmd_psvita(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "GAME_LIST", "Requesting PS Vita games")
    
    # Send loading message and schedule delete
    loading_msg = await update.message.reply_text("⏳ Mengambil daftar game PS Vita...")
    await schedule_message_delete(context, update.effective_chat.id, loading_msg.message_id, 60)
    
    await send_game_page(update, context, user.id, "PS Vita")

async def cmd_ps2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "GAME_LIST", "Requesting PS2 games")
    
    # Send loading message and schedule delete
    loading_msg = await update.message.reply_text("⏳ Mengambil daftar game PS2...")
    await schedule_message_delete(context, update.effective_chat.id, loading_msg.message_id, 60)
    
    await send_game_page(update, context, user.id, "PS2")

async def cmd_psp(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "GAME_LIST", "Requesting PSP games")
    
    # Send loading message and schedule delete
    loading_msg = await update.message.reply_text("⏳ Mengambil daftar game PSP...")
    await schedule_message_delete(context, update.effective_chat.id, loading_msg.message_id, 60)
    
    await send_game_page(update, context, user.id, "PSP")

async def cmd_wii(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "GAME_LIST", "Requesting Wii games")
    
    # Send loading message and schedule delete
    loading_msg = await update.message.reply_text("⏳ Mengambil daftar game Wii...")
    await schedule_message_delete(context, update.effective_chat.id, loading_msg.message_id, 60)
    
    await send_game_page(update, context, user.id, "Wii")

async def cmd_android(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "GAME_LIST", "Requesting Android games")
    
    # Send loading message and schedule delete
    loading_msg = await update.message.reply_text("⏳ Mengambil daftar game Android...")
    await schedule_message_delete(context, update.effective_chat.id, loading_msg.message_id, 60)
    
    await send_game_page(update, context, user.id, "Android")

async def cmd_cari(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    args = context.args or []

    if not args:
        log_user_activity(user.id, user.username, "SEARCH", "Invalid search format")
        await update.message.reply_text(
            "❌ Format: /cari \\<nama game\\> atau /cari \\<ID GAME\\>",
            parse_mode="MarkdownV2",
        )
        return

    original_term = " ".join(args).strip()
    term_lower = original_term.lower()
    log_user_activity(user.id, user.username, "SEARCH", f"Searching for: {original_term}")
    loading_msg = await update.message.reply_text("🔍 Mencari game...")

    # Ambil semua data
    all_games = await get_all_games()

    # ==== Deteksi query ID ====
    # /cari 9301  atau  /cari GAME-9301
    id_number = None
    if term_lower.isdigit():
        id_number = term_lower
    elif term_lower.startswith("game-") and term_lower[5:].isdigit():
        id_number = term_lower[5:]

    matched_games: List[Dict] = []

    if id_number:
        # Cari satu game dengan ID tersebut
        target = None
        for g in all_games:
            gid = str(g.get("game_id", "")).replace("GAME-", "")
            if gid == id_number:
                target = g
                break

        if target:
            # Jika ketemu, tampilkan semua varian dengan base name & platform yang sama
            base = extract_base_game_name(target.get("nama_game", ""))
            platform = detect_game_platform(target.get("nama_game", ""))
            matched_games = [
                g for g in all_games
                if extract_base_game_name(g.get("nama_game", "")) == base
                and detect_game_platform(g.get("nama_game", "")) == platform
            ]
        else:
            matched_games = []
    else:
        # Query nama (perilaku lama)
        matched_games = [g for g in all_games if term_lower in (g.get("nama_game", "").lower())]

    if not matched_games:
        log_user_activity(user.id, user.username, "SEARCH", "No results found")
        await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading_msg.message_id)
        await update.message.reply_text(
            "❌ Tidak ditemukan game dengan kata kunci tersebut.\n\n"
            "Coba cari berdasarkan platform:\n"
            "/switch - Game Nintendo Switch\n"
            "/psvita - Game PS Vita\n"
            "/ps2 - Game PS2\n"
            "/psp - Game PSP\n"
            "/Wii - Game Wii\n"
            "/android - Game Android",
            parse_mode="Markdown"
        )
        return

    # --- util kecil: normalisasi format & deduplikasi yang mempertahankan urutan ---
    CANON_FMT = {
        "nsp": "NSP", "xci": "XCI",
        "nsp part": "NSP Part", "xci part": "XCI Part",
        "chd": "CHD", "iso": "ISO", "ciso": "CISO", "rvz": "RVZ", "wbfs": "WBFS", "bin": "BIN", "rar": "RAR", "texture": "TEXTURE",
        "cso": "CSO", "nonpdrm": "NoNpdrm", "vita3k": "Vita3k", "apk": "APK",
    }
    def normalize_format(fmt: str) -> str:
        if not fmt:
            return "UNKNOWN"
        return CANON_FMT.get(str(fmt).strip().lower(), fmt)

    def uniq(seq):
        seen = set()
        out = []
        for x in seq:
            if x not in seen:
                seen.add(x)
                out.append(x)
        return out
    # ------------------------------------------------------------------------------

    # Group games by base name and platform
    grouped_games = {}
    for game in matched_games:
        base_name = extract_base_game_name(game.get("nama_game", ""))
        if not base_name:
            continue

        game_id = str(game.get("game_id", "")).replace("GAME-", "")
        if not game_id.isdigit():
            continue

        file_format = normalize_format(detect_file_format(game.get("nama_game", "")))
        platform = detect_game_platform(game.get("nama_game", ""))

        group_key = f"{base_name}|{platform}"
        if group_key not in grouped_games:
            grouped_games[group_key] = {
                "base_name": base_name,
                "platform": platform,
                "formats": {},
                "all_ids": []
            }

        fmts = grouped_games[group_key]["formats"]
        if file_format not in fmts:
            fmts[file_format] = []

        # >>>> DEDUP: hanya tambahkan jika belum ada
        if game_id not in fmts[file_format]:
            fmts[file_format].append(game_id)
        if game_id not in grouped_games[group_key]["all_ids"]:
            grouped_games[group_key]["all_ids"].append(game_id)

    # (opsional) bersihkan sekali lagi: pastikan semua list unik
    for group in grouped_games.values():
        for f, ids in list(group["formats"].items()):
            group["formats"][f] = uniq(ids)

    # Build message
    term_disp = escape(original_term)
    header = f'🔍 <b>HASIL PENCARIAN: "{term_disp}"</b>\n'
    if id_number:
        header = f'🔍 <b>HASIL PENCARIAN ID: "{term_disp}"</b>\n'

    lines = [
        header,
        f"📊 Ditemukan: {len(grouped_games)} game\n"
    ]

    for i, (_, game_data) in enumerate(grouped_games.items(), 1):
        platform = game_data["platform"]
        base_name = game_data["base_name"]
        lines.append(f"{i}. <b>{escape(base_name)}</b>")

        # Platform-specific sections
        if platform == "Switch":
            if "NSP" in game_data["formats"]:
                lines.append(f"   🆔 ID Game NSP: {', '.join(game_data['formats']['NSP'])}")
            if "XCI" in game_data["formats"]:
                lines.append(f"   🆔 ID Game XCI: {', '.join(game_data['formats']['XCI'])}")
            if "NSP Part" in game_data["formats"]:
                lines.append(f"   🆔 ID Game NSP Part: {', '.join(game_data['formats']['NSP Part'])}")
            if "XCI Part" in game_data["formats"]:
                lines.append(f"   🆔 ID Game XCI Part: {', '.join(game_data['formats']['XCI Part'])}")

        elif platform == "PS2":
            if "CHD" in game_data["formats"]:
                lines.append(f"   🆔 ID Game CHD: {', '.join(game_data['formats']['CHD'])}")
            if "ISO" in game_data["formats"]:
                lines.append(f"   🆔 ID Game ISO: {', '.join(game_data['formats']['ISO'])}")
            if "BIN" in game_data["formats"]:
                lines.append(f"   🆔 ID Game BIN: {', '.join(game_data['formats']['BIN'])}")
            if "RAR" in game_data["formats"]:
                lines.append(f"   🆔 ID Game RAR: {', '.join(game_data['formats']['RAR'])}")
            if "TEXTURE" in game_data["formats"]:
                lines.append(f"   🆔 ID Game TEXTURE: {', '.join(game_data['formats']['TEXTURE'])}")

        elif platform == "PSP":
            if "CHD" in game_data["formats"]:
                lines.append(f"   🆔 ID Game CHD: {', '.join(game_data['formats']['CHD'])}")
            if "ISO" in game_data["formats"]:
                lines.append(f"   🆔 ID Game ISO: {', '.join(game_data['formats']['ISO'])}")
            if "CSO" in game_data["formats"]:
                lines.append(f"   🆔 ID Game CSO: {', '.join(game_data['formats']['CSO'])}")
            if "BIN" in game_data["formats"]:
                lines.append(f"   🆔 ID Game BIN: {', '.join(game_data['formats']['BIN'])}")

        elif platform == "Wii":
            if "CISO" in game_data["formats"]:
                lines.append(f"   🆔 ID Game CISO: {', '.join(game_data['formats']['CISO'])}")
            if "ISO" in game_data["formats"]:
                lines.append(f"   🆔 ID Game ISO: {', '.join(game_data['formats']['ISO'])}")
            if "RVZ" in game_data["formats"]:
                lines.append(f"   🆔 ID Game RVZ: {', '.join(game_data['formats']['RVZ'])}")
            if "WBFS" in game_data["formats"]:
                lines.append(f"   🆔 ID Game WBFS: {', '.join(game_data['formats']['WBFS'])}")

        elif platform == "PS Vita":
            if "NoNpdrm" in game_data["formats"]:
                lines.append(f"   🆔 ID Game NoNpDrm: {', '.join(game_data['formats']['NoNpdrm'])}")
            if "Vita3k" in game_data["formats"]:
                lines.append(f"   🆔 ID Game Vita3k: {', '.join(game_data['formats']['Vita3k'])}")

        elif platform == "Android":
            if "APK" in game_data["formats"]:
                lines.append(f"   🆔 ID Game APK: {', '.join(game_data['formats']['APK'])}")

        # Format lain (jaga-jaga)
        for fmt, ids in game_data["formats"].items():
            if fmt not in ["NSP", "XCI", "NSP Part", "XCI Part", "CHD", "ISO", "BIN", "CISO", "RVZ", "WBFS",
                           "RAR", "TEXTURE", "CSO", "NoNpdrm", "Vita3k", "APK"]:
                lines.append(f"   🆔 ID Game {fmt}: {', '.join(ids)}")

        lines.append(f"   🎮 Platform: {platform}")
        search_query = base_name.replace(' ', '+') + '+' + platform.replace(' ', '+')
        lines.append(f"   🔗 Link Game: https://www.indapk.com/?s={search_query}\n")

    lines.append("🔑 /getkey &lt;ID&gt; — Key")
    lines.append("🔗 /download &lt;ID&gt; — Download Link")

    full_message = "\n".join(lines)

    await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading_msg.message_id)
    log_user_activity(user.id, user.username, "SEARCH", f"Showing {len(grouped_games)} results")

    if len(full_message) > 4096:
        parts, cur, cur_len = [], [], 0
        for line in lines:
            if cur_len + len(line) + 1 > 4096:
                parts.append("\n".join(cur))
                cur, cur_len = [], 0
            cur.append(line)
            cur_len += len(line) + 1
        if cur:
            parts.append("\n".join(cur))
        for part in parts:
            await update.message.reply_text(part, parse_mode="HTML", disable_web_page_preview=True)
    else:
        await update.message.reply_text(full_message, parse_mode="HTML", disable_web_page_preview=True)


async def cmd_sharegame(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "SHARE_GAME", "Unauthorized attempt")
        await update.message.reply_text("❌ Hanya admin.", parse_mode="Markdown")
        return

    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "SHARE_GAME", "Invalid format")
        await update.message.reply_text("❌ Format: /share IDGAME", parse_mode="Markdown")
        return

    game_id = args[0]
    if game_id.isdigit():
        game_id = f"GAME-{game_id}"

    log_user_activity(user.id, user.username, "SHARE_GAME", f"Sharing game {game_id}")
    j = await get_game_data(game_id)

    if j.get("status") == "success" and j.get("data"):
        data = j["data"]
        base_name = extract_base_game_name(data["links"][0]["nama_game"])
        platform = detect_game_platform(data["links"][0]["nama_game"]) or "Other"

        # Ambil semua game dan PERKAYA grupnya supaya semua format ikut
        all_games = await get_all_games()
        complete_group = [
            g for g in all_games
            if extract_base_game_name(g.get("nama_game", "")) == base_name
            and (detect_game_platform(g.get("nama_game", "")) or "Other") == platform
        ]
        # Jika gagal, minimal ada satu
        if not complete_group:
            complete_group = [{"nama_game": data["links"][0]["nama_game"], "game_id": data["game_id"]}]

        # Bangun caption (dengan semua format)
        caption = create_combined_game_update_message(complete_group, include_commands=True)

        if not caption:
            log_user_activity(user.id, user.username, "SHARE_GAME", "Failed to create message")
            await update.message.reply_text("❌ Gagal membentuk pesan share.")
            return

        # Cegah duplikat (berdasarkan game_id yg diminta)
        if data["game_id"] in shared_game_history:
            log_user_activity(user.id, user.username, "SHARE_GAME", "Game already shared")
            await update.message.reply_text(f"⏩ Game {data['game_id']} sudah pernah di-share.")
            return

        # Coba kirim foto+caption ke channel target; kalau gagal, kirim teks
        screenshot_url = await find_screenshot_for_game(data["game_id"], j) or pick_group_screenshot(complete_group)
        try:
            if screenshot_url and len(caption) <= (TELEGRAM_CAPTION_LIMIT if "TELEGRAM_CAPTION_LIMIT" in globals() else 1024):
                for target in TARGET_CHANNEL_ID:
                    await context.bot.send_photo(chat_id=target, photo=screenshot_url, caption=caption, parse_mode="Markdown")
                    if len(TARGET_CHANNEL_ID) > 1:
                        await asyncio.sleep(1)
            else:
                for target in TARGET_CHANNEL_ID:
                    await context.bot.send_message(chat_id=target, text=caption, parse_mode="Markdown", disable_web_page_preview=True)
                    if len(TARGET_CHANNEL_ID) > 1:
                        await asyncio.sleep(1)
        except Exception as e_send:
            logger.error(f"Error sending to target channel(s): {e_send}")
            # Fallback terakhir: kirim teks ke admin chat saja
            await update.message.reply_text(caption, parse_mode="Markdown", disable_web_page_preview=True)

        # Simpan history share
        shared_game_history.add(data["game_id"])
        try:
            with open(SHARED_GAMES_FILE, "w", encoding="utf-8") as f:
                json.dump(sorted(list(shared_game_history)), f, ensure_ascii=False, indent=2)
        except Exception as e:
            log_user_activity(user.id, user.username, "SHARE_GAME", f"Error saving shared games: {str(e)}")

        log_user_activity(user.id, user.username, "SHARE_GAME", f"Successfully shared game {data['game_id']}")
        await update.message.reply_text(f"✅ Game {data['game_id']} di-share ke grup target.")
    else:
        log_user_activity(user.id, user.username, "SHARE_GAME", f"Game not found: {game_id}")
        await update.message.reply_text(f"❌ Game dengan ID {game_id} tidak ditemukan.", parse_mode="Markdown")


async def cmd_terbaru(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command handler untuk menampilkan 10 game terbaru berdasarkan timestamp"""
    user = update.effective_user
    log_user_activity(user.id, user.username, "LATEST_GAMES", "Requesting latest games")
    await update.message.reply_text("⏳ Mengambil daftar game terbaru...")
    
    try:
        # Ambil semua games dari API
        all_games = await get_all_games()
        
        if not all_games:
            log_user_activity(user.id, user.username, "LATEST_GAMES", "No games available")
            await update.message.reply_text("📭 Belum ada game yang tersedia.")
            return
        
        # Urutkan berdasarkan timestamp terbaru (descending)
        try:
            all_games_sorted = sorted(all_games, key=lambda x: _parse_timestamp(x.get('created_at', x.get('timestamp', ''))), reverse=True)
        except (ValueError, TypeError) as e:
            logger.error(f"Error sorting by timestamp: {e}")
            all_games_sorted = all_games
        
        # Group games by base name
        grouped_games = _group_games_by_base_name_for_latest(all_games_sorted)
        
        # Sort by latest timestamp and get top 10
        latest_games = sorted(
            grouped_games.values(), 
            key=lambda x: x["latest_timestamp"], 
            reverse=True
        )[:10]
        
        if not latest_games:
            log_user_activity(user.id, user.username, "LATEST_GAMES", "No latest games found")
            await update.message.reply_text("📭 Tidak ada game terbaru ditemukan.")
            return
        
        # Format pesan dengan HTML parse mode
        message = "🎮 <b>GAME TERBARU</b>\n\n"
        
        for i, game in enumerate(latest_games, 1):
            # Escape nama game untuk HTML
            game_name = game.get('nama_game', '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            
            # Tambahkan timestamp info
            timestamp_info = ""
            if game.get('timestamp'):
                formatted_time = _format_timestamp_for_display(game['timestamp'])
                if formatted_time:
                    timestamp_info = f" <i>({formatted_time})</i>"
            
            message += f"{i}. <b>{game_name}</b>{timestamp_info}\n"
            
            # Group by platform untuk menampilkan format
            platform_icon = _get_platform_icon(game['platform'])
            platform_name = game['platform']
            
            # Sort formats untuk konsistensi tampilan
            format_order = ["XCI", "NSP", "CHD", "ISO", "BIN", "CSO", "TEXTURE", "RAR", "APK", "NoNpdrm", "Unknown"]
            sorted_formats = sorted(
                game['formats'].items(), 
                key=lambda x: format_order.index(x[0]) if x[0] in format_order else len(format_order)
            )
            
            for fmt, games_list in sorted_formats:
                if fmt == "Unknown":
                    # Untuk format unknown, tampilkan tanpa label format
                    for game_data in games_list:
                        message += f"🏷️ 🆔 {game_data['game_id']} | {platform_icon} {platform_name}\n"
                else:
                    # Untuk format yang dikenal, tampilkan dengan label
                    # Ambil unique IDs saja
                    unique_ids = list(set([g['game_id'] for g in games_list]))
                    
                    if len(unique_ids) == 1:
                        message += f"🏷️ {fmt} 🆔 {unique_ids[0]} | {platform_icon} {platform_name}\n"
                    else:
                        # Sort IDs untuk konsistensi
                        unique_ids.sort()
                        message += f"🏷️ {fmt} 🆔 {', '.join(unique_ids)} | {platform_icon} {platform_name}\n"
            
            message += "\n"
        
        # Tambahkan footer dengan perintah
        footer = "💡 <b>Perintah:</b>\n"
        footer += "🔑 /getkey ID_GAME - Dapatkan key\n"
        footer += "🔗 /download ID_GAME - Download link\n"
        footer += "🔍 /cari NAMA_GAME - Cari game"
        
        # Check message length dan split jika perlu
        full_message = message + footer
        
        if len(full_message) > 4096:
            # Kurangi jumlah game menjadi 5 jika terlalu panjang
            latest_games = latest_games[:5]
            
            message = "🎮 <b>GAME TERBARU</b>\n\n"
            
            for i, game in enumerate(latest_games, 1):
                game_name = game.get('nama_game', '').replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                
                timestamp_info = ""
                if game.get('timestamp'):
                    formatted_time = _format_timestamp_for_display(game['timestamp'])
                    if formatted_time:
                        timestamp_info = f" <i>({formatted_time})</i>"
                
                message += f"{i}. <b>{game_name}</b>{timestamp_info}\n"
                
                platform_icon = _get_platform_icon(game['platform'])
                platform_name = game['platform']
                
                # Sort formats
                format_order = ["XCI", "NSP", "CHD", "ISO", "BIN", "CSO", "TEXTURE", "RAR", "APK", "NoNpdrm", "Unknown"]
                sorted_formats = sorted(
                    game['formats'].items(), 
                    key=lambda x: format_order.index(x[0]) if x[0] in format_order else len(format_order)
                )
                
                for fmt, games_list in sorted_formats:
                    if fmt == "Unknown":
                        for game_data in games_list:
                            message += f"🏷️ 🆔 {game_data['game_id']} | {platform_icon} {platform_name}\n"
                    else:
                        # Ambil unique IDs saja
                        unique_ids = list(set([g['game_id'] for g in games_list]))
                        
                        if len(unique_ids) == 1:
                            message += f"🏷️ {fmt} 🆔 {unique_ids[0]} | {platform_icon} {platform_name}\n"
                        else:
                            # Sort IDs untuk konsistensi  
                            unique_ids.sort()
                            message += f"🏷️ {fmt} 🆔 {', '.join(unique_ids)} | {platform_icon} {platform_name}\n"
                
                message += "\n"
            
            full_message = message + footer
        
        log_user_activity(user.id, user.username, "LATEST_GAMES", f"Showing {len(latest_games)} latest games")
        await update.message.reply_text(full_message, parse_mode="HTML", disable_web_page_preview=True)
        
    except Exception as e:
        logger.error(f"Error in cmd_terbaru: {e}")
        logger.error(f"Error traceback: {traceback.format_exc()}")
        log_user_activity(user.id, user.username, "LATEST_GAMES", f"Error: {str(e)}")
        await update.message.reply_text("❌ Terjadi kesalahan saat mengambil data game terbaru.")



def _parse_timestamp(timestamp_str):
    """Parse timestamp string ke datetime object untuk sorting"""
    if not timestamp_str:
        return datetime.min
    
    try:
        # Format yang mungkin dari Google Sheets: "14/8/2025 12:02:45" atau "d/M/yyyy HH:mm:ss"
        if '/' in timestamp_str and ':' in timestamp_str:
            # Parse format dd/MM/yyyy HH:mm:ss atau d/M/yyyy HH:mm:ss
            return datetime.strptime(timestamp_str, "%d/%m/%Y %H:%M:%S")
        elif '-' in timestamp_str:
            # Parse format ISO: yyyy-MM-dd HH:mm:ss
            if 'T' in timestamp_str:
                return datetime.fromisoformat(timestamp_str.replace('Z', ''))
            else:
                return datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
        else:
            # Fallback: coba parse sebagai string biasa
            return datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError) as e:
        logger.warning(f"Failed to parse timestamp '{timestamp_str}': {e}")
        return datetime.min

def _format_timestamp_for_display(timestamp_str):
    """Format timestamp untuk ditampilkan di bot dengan format lengkap"""
    if not timestamp_str:
        return ""
    
    try:
        dt = _parse_timestamp(timestamp_str)
        if dt == datetime.min:
            return ""
        
        # Daftar nama bulan dalam Bahasa Indonesia
        bulan = [
            "Januari", "Februari", "Maret", "April", "Mei", "Juni",
            "Juli", "Agustus", "September", "Oktober", "November", "Desember"
        ]
        
        # Format: "14 Agustus 2025 12:02 WIB" (tanggal bulan tahun jam:menit zona waktu)
        return f"{dt.day} {bulan[dt.month-1]} {dt.year} {dt.hour:02d}:{dt.minute:02d} WIB"
    except Exception as e:
        logger.warning(f"Failed to format timestamp '{timestamp_str}': {e}")
        return ""

def _group_games_by_base_name_for_latest(games: List[Dict]) -> Dict[str, Dict]:
    """Group games by base name, keeping latest timestamp for each base name"""
    grouped: Dict[str, Dict] = {}
    
    for g in games:
        game_name = g.get("nama_game", "")
        game_id = str(g.get("game_id", "")).replace("GAME-", "")
        
        # Skip if ID is invalid
        if not game_id.isdigit():
            continue
            
        base_name = extract_base_game_name(game_name)
        if not base_name:
            continue
            
        fmt = detect_file_format(game_name)
        platform = detect_game_platform(game_name)
        timestamp = g.get('created_at', g.get('timestamp', ''))
        
        # Initialize base game entry if not exists
        if base_name not in grouped:
            grouped[base_name] = {
                "nama_game": base_name,
                "platform": platform,
                "formats": {},
                "timestamp": timestamp,
                "latest_timestamp": _parse_timestamp(timestamp)
            }
        else:
            # Update timestamp if this game is newer
            current_timestamp = _parse_timestamp(timestamp)
            if current_timestamp > grouped[base_name]["latest_timestamp"]:
                grouped[base_name]["timestamp"] = timestamp
                grouped[base_name]["latest_timestamp"] = current_timestamp
        
        # Add format and ID (avoid duplicates)
        if fmt not in grouped[base_name]["formats"]:
            grouped[base_name]["formats"][fmt] = []
        
        # Check if this game_id already exists in this format
        existing_ids = [g["game_id"] for g in grouped[base_name]["formats"][fmt]]
        if game_id not in existing_ids:
            grouped[base_name]["formats"][fmt].append({
                "game_id": game_id,
                "platform": platform,
                "timestamp": timestamp
            })
    
    # Sort formats within each game by timestamp (newest first)
    for base_name, game_data in grouped.items():
        for fmt in game_data["formats"]:
            game_data["formats"][fmt].sort(
                key=lambda x: _parse_timestamp(x.get('timestamp', '')), 
                reverse=True
            )
    
    return grouped


def _get_platform_icon(platform: str) -> str:
    """Get emoji icon for platform"""
    icons = {
        "PS Vita": "🎮",
        "Switch": "🎮", 
        "PS2": "🎮",
        "PSP": "🎮",
        "Wii": "🎮",
        "Android": "📱",
        "PC": "💻"
    }
    return icons.get(platform, "🎮")


# ============================================
# REQUEST GAME (DM flow)
# ============================================
async def cmd_requestgame(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_user_activity(user.id, user.username, "REQUEST_GAME", "Starting request game flow")
    
    if update.effective_chat.type != "private":
        log_user_activity(user.id, user.username, "REQUEST_GAME", "Rejected: Not in private chat")
        await update.message.reply_text("❌ *REQUEST GAME*\n\nFitur ini hanya di chat pribadi bot.", parse_mode="Markdown")
        return
    
    wa = str(user.id)
    
    # Cek registrasi user
    if not await check_user_registered(wa):
        log_user_activity(user.id, user.username, "REQUEST_GAME", "Rejected: Not registered")
        await update.message.reply_text(
            "⚠️ *AKSES DITOLAK*\n\nAnda belum terdaftar. Silakan registrasi dengan /daftar terlebih dahulu.",
            parse_mode="Markdown"
        )
        return
    
    # Cek jika ada proses request yang sedang berjalan
    if wa in request_game_states:
        log_user_activity(user.id, user.username, "REQUEST_GAME", "Already in progress")
        await update.message.reply_text(
            "⚠️ Anda masih dalam proses request game sebelumnya.\nKetik *batal* untuk membatalkan.",
            parse_mode="Markdown"
        )
        return
    
    # Inisialisasi state baru
    request_game_states[wa] = {
        "step": "waiting_name",
        "data": {},
        "timer": datetime.utcnow().timestamp(),
        "user_id": user.id,
        "user_name": user.full_name or user.first_name
    }
    
    log_user_activity(user.id, user.username, "REQUEST_GAME", "Waiting for game name")
    await update.message.reply_text(
        "🎮 *REQUEST GAME*\n\n"
        "Silakan kirim *nama game* yang ingin direquest (2-100 karakter).\n"
        "Contoh: `The Legend of Zelda: Breath of the Wild`\n\n"
        "⏰ Kadaluarsa dalam 2 menit.\n"
        "Ketik *batal* untuk membatalkan.",
        parse_mode="Markdown"
    )

async def handle_requestgame_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    wa = str(user.id)
    text = (update.message.text or "").strip()
    
    # Cek jika user tidak dalam state request
    if wa not in request_game_states:
        return False
    
    state = request_game_states[wa]
    log_user_activity(user.id, user.username, "REQUEST_GAME", f"Processing step: {state['step']}")
    
    # Refresh timer
    state["timer"] = datetime.utcnow().timestamp()
    
    # Handle pembatalan
    if text.lower() == "batal":
        request_game_states.pop(wa, None)
        log_user_activity(user.id, user.username, "REQUEST_GAME", "Cancelled by user")
        await update.message.reply_text("❌ Request game dibatalkan.", parse_mode="Markdown")
        return True
    
    try:
        if state["step"] == "waiting_name":
            # Validasi nama game
            if len(text) < 2 or len(text) > 100:
                log_user_activity(user.id, user.username, "REQUEST_GAME", "Invalid game name length")
                await update.message.reply_text(
                    "❌ Nama game harus antara 2-100 karakter. Silakan coba lagi.",
                    parse_mode="Markdown"
                )
                return True
                
            state["data"]["nama_game"] = text
            state["step"] = "waiting_platform"
            log_user_activity(user.id, user.username, "REQUEST_GAME", f"Game name received: {text}")
            
            # Buat keyboard inline untuk platform
            keyboard = [
                [InlineKeyboardButton("Switch", callback_data="platform_1")],
                [InlineKeyboardButton("PS2", callback_data="platform_2")],
                [InlineKeyboardButton("PS Vita", callback_data="platform_3")],
                [InlineKeyboardButton("PSP", callback_data="platform_4")],
                [InlineKeyboardButton("Wii", callback_data="platform_5")],
                [InlineKeyboardButton("Android", callback_data="platform_6")],
                [InlineKeyboardButton("PC", callback_data="platform_7")],
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(
                "🕹️ Pilih platform game:",
                reply_markup=reply_markup,
                parse_mode="Markdown"
            )
            return True
            
        elif state["step"] == "waiting_version":
            state["data"]["versi_game"] = text if text.lower() != "skip" else ""
            state["step"] = "waiting_link"
            log_user_activity(user.id, user.username, "REQUEST_GAME", f"Version received: {text}")
            
            await update.message.reply_text(
                "🔗 Masukkan link bahan referensi (opsional):\n"
                "Contoh: Link Google Drive, YouTube, dll\n"
                "Ketik 'skip' untuk lewati langkah ini.",
                parse_mode="Markdown"
            )
            return True
            
        elif state["step"] == "waiting_link":
            state["data"]["link_bahan"] = text if text.lower() != "-" else ""
            log_user_activity(user.id, user.username, "REQUEST_GAME", f"Reference link received: {text}")
            
            # Konfirmasi sebelum submit
            confirm_msg = (
                "✅ *KONFIRMASI REQUEST GAME*\n\n"
                f"🎮 Nama Game: {state['data']['nama_game']}\n"
                f"🕹️ Platform: {state['data']['jenis_emulator']}\n"
                f"📦 Versi: {state['data'].get('versi_game', '-')}\n"
                f"🔗 Link Bahan: {state['data'].get('link_bahan', '-')}\n\n"
                "Ketik *YA* untuk mengirim request atau *BATAL* untuk membatalkan."
            )
            
            state["step"] = "waiting_confirmation"
            await update.message.reply_text(confirm_msg, parse_mode="Markdown")
            return True
            
        elif state["step"] == "waiting_confirmation":
            if text.upper() == "YA":
                # Submit request ke API
                payload = {
                    "action": "create",
                    "nomor_whatsapp": wa,
                    "telegram_id": wa,
                    "nama_user": state["user_name"],
                    "nama_game": state["data"]["nama_game"],
                    "jenis_emulator": state["data"]["jenis_emulator"],
                    "versi_game": state["data"].get("versi_game", ""),
                    "link_bahan": state["data"].get("link_bahan", ""),
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                try:
                    log_user_activity(user.id, user.username, "REQUEST_GAME", "Submitting to API")
                    # Kirim request ke API
                    response = await http_post(REQUEST_GAME_API_URL, payload)
                    res_data = response.json()
                    
                    if res_data.get("status") == "success":
                        request_id = res_data.get("data", {}).get("request_id", "UNKNOWN")
                        log_user_activity(user.id, user.username, "REQUEST_GAME", f"Request submitted successfully - ID: {request_id}")
                        
                        # Notifikasi ke admin
                        await notify_admins_new_request(context, {
                            "request_id": request_id,
                            "nama_user": state["user_name"],
                            "telegram_id": wa,
                            "nama_game": state["data"]["nama_game"],
                            "jenis_emulator": state["data"]["jenis_emulator"],
                            "versi_game": state["data"].get("versi_game", ""),
                            "link_bahan": state["data"].get("link_bahan", ""),
                            "timestamp": payload["timestamp"]
                        })
                        
                        # Beri feedback ke user
                        await update.message.reply_text(
                            f"🎉 *REQUEST BERHASIL DITERIMA!*\n\n"
                            f"🆔 ID Request: `{request_id}`\n"
                            f"🎮 Game: {state['data']['nama_game']}\n"
                            f"🕹️ Platform: {state['data']['jenis_emulator']}\n\n"
                            "📌 Request Anda akan diproses oleh admin. "
                            "Anda akan menerima notifikasi ketika request selesai diproses.\n\n"
                            "Gunakan /cekrequest untuk mengecek status.",
                            parse_mode="Markdown"
                        )
                    else:
                        error_msg = res_data.get("message", "Unknown error")
                        log_user_activity(user.id, user.username, "REQUEST_GAME", f"Submission failed: {error_msg}")
                        await update.message.reply_text(
                            f"❌ Gagal mengirim request: {error_msg}\n"
                            "Silakan coba lagi nanti atau hubungi admin.",
                            parse_mode="Markdown"
                        )
                        
                except Exception as e:
                    logger.error(f"Error submitting request: {str(e)}")
                    log_user_activity(user.id, user.username, "REQUEST_GAME", f"API Error: {str(e)}")
                    await update.message.reply_text(
                        "❌ Terjadi error saat mengirim request. Silakan coba lagi nanti.",
                        parse_mode="Markdown"
                    )
                    
            elif text.upper() == "BATAL":
                log_user_activity(user.id, user.username, "REQUEST_GAME", "Confirmation cancelled")
                await update.message.reply_text("❌ Request dibatalkan.", parse_mode="Markdown")
            else:
                await update.message.reply_text("❌ Pilihan tidak valid. Ketik YA atau BATAL.", parse_mode="Markdown")
                return True
                
            # Bersihkan state
            request_game_states.pop(wa, None)
            return True
            
    except Exception as e:
        logger.error(f"Error in request game flow: {str(e)}")
        log_user_activity(user.id, user.username, "REQUEST_GAME", f"Flow error: {str(e)}")
        request_game_states.pop(wa, None)
        await update.message.reply_text(
            "❌ Terjadi error dalam proses request. Silakan coba lagi.",
            parse_mode="Markdown"
        )
        return True
        
    return False

# Handler untuk platform selection
async def handle_platform_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user = query.from_user
    wa = str(user.id)
    log_user_activity(user.id, user.username, "REQUEST_GAME", "Platform selection")
    
    if wa not in request_game_states:
        log_user_activity(user.id, user.username, "REQUEST_GAME", "Session expired")
        await query.edit_message_text("❌ Session expired. Silakan mulai lagi dengan /requestgame")
        return
    
    state = request_game_states[wa]
    platform_map = {
        "platform_1": "Switch",
        "platform_2": "PS2",
        "platform_3": "PS Vita",
        "platform_4": "PSP",
        "platform_5": "Wii",
        "platform_6": "Android",
        "platform_7": "PC"
    }
    
    platform = platform_map.get(query.data)
    if not platform:
        log_user_activity(user.id, user.username, "REQUEST_GAME", "Invalid platform selection")
        await query.edit_message_text("❌ Pilihan tidak valid")
        return
    
    state["data"]["jenis_emulator"] = platform
    state["step"] = "waiting_version"
    log_user_activity(user.id, user.username, "REQUEST_GAME", f"Platform selected: {platform}")
    
    await query.edit_message_text(
        f"🕹️ Platform dipilih: {platform}\n\n"
        "📦 Masukkan versi game (opsional):\n"
        "Contoh: 'v1.0.0' atau 'Remastered'\n"
        "Ketik 'skip' untuk lewati langkah ini.",
        parse_mode="Markdown"
    )


# FUNGSI BARU UNTUK NOTIFIKASI ADMIN
async def notify_admins_new_request(context: ContextTypes.DEFAULT_TYPE, request_data: Dict):
    """Notifikasi ke admin ketika ada request game baru"""
    try:
        # MODIFIKASI: Format tanggal
        timestamp = request_data.get('timestamp', '-')
        if timestamp != '-':
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                month_names = {
                    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                }
                timestamp = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
            except Exception:
                pass
        
        msg = (
            "🚨 *REQUEST GAME BARU* 🚨\n\n"
            f"🆔 ID Request: `{request_data.get('request_id', '-')}`\n"
            f"👤 User: {request_data.get('nama_user', '-')}\n"
            f"📱 Telegram ID: {request_data.get('telegram_id', '-')}\n"
            f"🎮 Game: {request_data.get('nama_game', '-')}\n"
            f"🕹️ Platform: {request_data.get('jenis_emulator', '-')}\n"
        )
        
        if request_data.get('versi_game'):
            msg += f"📦 Versi: {request_data['versi_game']}\n"
        if request_data.get('link_bahan'):
            msg += f"🔗 Link Bahan: {request_data['link_bahan']}\n"
            
        msg += (
            f"📅 Waktu: {timestamp}\n\n"
            "⚡ *PILIHAN ADMIN:*\n"
            f"• `/reqdone {request_data.get('request_id', '-')}` — Proses request\n"
            f"• `/reqreject {request_data.get('request_id', '-')} <alasan>` — Tolak request\n\n"
            "_Gunakan command di atas untuk memproses request ini._"
        )
        
        # Send to all admins
        for admin_id, admin_name in ADMIN_IDS.items():
            try:
                await context.bot.send_message(
                    chat_id=int(admin_id),
                    text=msg,
                    parse_mode="Markdown"
                )
                log_user_activity(int(admin_id), admin_name, "ADMIN_NOTIF", f"Notified about request {request_data.get('request_id')}")
            except Exception as e:
                logger.error(f"Failed to notify admin {admin_id}: {e}")
                log_user_activity(int(admin_id), admin_name, "ADMIN_NOTIF", f"Failed to notify: {str(e)}")
                
    except Exception as e:
        logger.error(f"notify_admins_new_request error: {e}")
        log_user_activity(0, None, "ADMIN_NOTIF", f"Error: {str(e)}")


async def cmd_listreq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    # Hanya bisa di PM
    if update.effective_chat.type != "private":
        await update.message.reply_text("❌ Perintah ini hanya di chat pribadi\nChat bot @INDapkBot.", parse_mode="HTML")
        return

    wa = str(user.id)
    if not await check_user_registered(wa):
        await update.message.reply_text("⚠️ <b>AKSES DITOLAK</b>\n\nKetik /daftar untuk registrasi.", parse_mode="HTML")
        return

    j = await read_all_requests()
    if j.get("status") != "success":
        await update.message.reply_text("❌ Gagal mengambil daftar request.", parse_mode="HTML")
        return

    data = j.get("data", [])[:10]
    if not data:
        await update.message.reply_text("📭 Tidak ada request.", parse_mode="HTML")
        return

    lines = ['📝 <b>DAFTAR REQUEST (10 terbaru)</b>\n']
    for r in data:
        rid   = escape(str(r.get("request_id", "-")))
        gname = escape(str(r.get("nama_game", "-")))
        emu   = escape(str(r.get("jenis_emulator", "-")))
        ver   = escape(str(r.get("versi_game", "")))
        uname = escape(str(r.get("nama_user", "-")))
        wa_no = escape(str(r.get("nomor_whatsapp", "-")))
        
        # MODIFIKASI: Format tanggal
        ts = r.get("timestamp", "-")
        if ts != "-":
            try:
                dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                month_names = {
                    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                }
                ts = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
            except Exception:
                pass
        
        status= escape(str(r.get("status_request", "PENDING")))

        lines.extend([
            f"🆔 {rid} — {gname}",
            f"🕹 {emu} | {ver}",
            f"👤 {uname} — 📱 {wa_no}",
            f"⏰ {ts} — {status}",
            "─" * 25
        ])

    msg = "\n".join(lines)

    # Kirim dengan HTML & auto-split jika > 4096 chars
    if len(msg) <= 4096:
        await update.message.reply_text(msg, parse_mode="HTML", disable_web_page_preview=True)
    else:
        part = []
        size = 0
        for line in lines:
            if size + len(line) + 1 > 4096:
                await update.message.reply_text("\n".join(part), parse_mode="HTML", disable_web_page_preview=True)
                part, size = [], 0
            part.append(line)
            size += len(line) + 1
        if part:
            await update.message.reply_text("\n".join(part), parse_mode="HTML", disable_web_page_preview=True)

async def cmd_cekrequest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args or []
    user = update.effective_user
    log_user_activity(user.id, user.username, "CHECK_REQUEST", f"Checking request: {args}")
    
    if not args:
        log_user_activity(user.id, user.username, "CHECK_REQUEST", "Invalid format")
        await update.message.reply_text(
    "❌ Format: /cekrequest \\<ID\\_GAME\\>",
    parse_mode="MarkdownV2",
)
        return
    
    rid = args[0]
    j = await read_all_requests()
    if j.get("status") != "success":
        log_user_activity(user.id, user.username, "CHECK_REQUEST", "Failed to fetch requests")
        await update.message.reply_text("❌ Gagal mengambil data request.", parse_mode="Markdown")
        return
    
    data = j.get("data", [])
    r = next((x for x in data if str(x.get("request_id")) == str(rid)), None)
    if not r:
        log_user_activity(user.id, user.username, "CHECK_REQUEST", "Request not found")
        await update.message.reply_text("❌ Request tidak ditemukan.", parse_mode="Markdown")
        return
    
    # MODIFIKASI: Format tanggal
    timestamp = r.get('timestamp','-')
    if timestamp != '-':
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            month_names = {
                1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                9: "September", 10: "Oktober", 11: "November", 12: "Desember"
            }
            timestamp = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
        except Exception:
            pass
    
    lines = [
        f"📝 *DETAIL REQUEST {rid}*\n",
        f"🎮 {r.get('nama_game','-')} — {r.get('jenis_emulator','-')}",
        f"📦 Versi: {r.get('versi_game','-')}",
        f"🔗 Bahan: {r.get('link_bahan','-')}",
        f"⏰ Waktu: {timestamp}",
        f"📌 Status: {r.get('status_request','PENDING')}",
    ]
    
    log_user_activity(user.id, user.username, "CHECK_REQUEST", f"Showing details for request {rid}")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")

async def cmd_riwayatrequest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    wa = str(user.id)
    log_user_activity(user.id, user.username, "REQUEST_HISTORY", "Checking request history")
    
    j = await read_all_requests()
    if j.get("status") != "success":
        log_user_activity(user.id, user.username, "REQUEST_HISTORY", "Failed to fetch requests")
        await update.message.reply_text("❌ Gagal mengambil riwayat request.", parse_mode="Markdown")
        return
    
    data = [r for r in j.get("data", []) if str(r.get("nomor_whatsapp","")) == wa]
    if not data:
        log_user_activity(user.id, user.username, "REQUEST_HISTORY", "No requests found")
        await update.message.reply_text("📭 Anda belum pernah membuat request.", parse_mode="Markdown")
        return
    
    lines = ["📝 *RIWAYAT REQUEST ANDA*\n"]
    for r in data[:10]:
        # MODIFIKASI: Format tanggal
        timestamp = r.get('timestamp','-')
        if timestamp != '-':
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                month_names = {
                    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                }
                timestamp = f"{dt.year}-{month_names[dt.month]}-{dt.day}"
            except Exception:
                pass
        
        lines.extend([
            f"🆔 {r.get('request_id','-')} — {r.get('nama_game','-')}",
            f"🕹 {r.get('jenis_emulator','-')} | {r.get('versi_game','')}",
            f"⏰ {timestamp} — {r.get('status_request','PENDING')}",
            "─"*25
        ])
    
    log_user_activity(user.id, user.username, "REQUEST_HISTORY", f"Showing {len(data[:10])} requests")
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def cmd_reqdone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command handler untuk memulai proses reqdone"""
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "REQ_DONE", "Unauthorized attempt")
        await update.message.reply_text("❌ Hanya admin yang bisa menggunakan perintah ini")
        return

    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "REQ_DONE", "Invalid format")
        await update.message.reply_text("❌ Format: /reqdone request_id")
        return

    request_id = args[0]
    log_user_activity(user.id, user.username, "REQ_DONE", f"Starting process for request {request_id}")
    
    try:
        # Cek apakah request ada
        async with aiohttp.ClientSession() as session:
            async with session.post(
                REQUEST_GAME_API_URL,
                data={"action": "getByRequestId", "request_id": request_id},
                timeout=10
            ) as response:
                response_data = await response.json()
                
                if response_data.get("status") != "success":
                    log_user_activity(user.id, user.username, "REQ_DONE", f"Request {request_id} not found")
                    await update.message.reply_text(f"❌ Request ID {request_id} tidak ditemukan")
                    return

                request_data = response_data.get("data", {})
                
                # Mulai proses multi-step
                reqdone_details_states[user.id] = {
                    "request_id": request_id,
                    "request_data": request_data,
                    "step": "waiting_game_name",
                    "details": {},
                    "start": datetime.utcnow().timestamp()
                }

                log_user_activity(user.id, user.username, "REQ_DONE", f"Started multi-step for request {request_id}")
                await update.message.reply_text(
                    f"📝 Memproses Request ID: {request_id}\n"
                    f"🎮 Game: {request_data.get('nama_game', '-')}\n"
                    f"🕹️ Platform: {request_data.get('jenis_emulator', '-')}\n\n"
                    "✏️ Masukkan *ID Game* yang akan diberikan ke user:\n"
                    "(atau ketik 'batal' untuk membatalkan)",
                    parse_mode="Markdown"
                )

    except Exception as e:
        logger.error(f"Error in cmd_reqdone: {str(e)}")
        log_user_activity(user.id, user.username, "REQ_DONE", f"Error: {str(e)}")
        await update.message.reply_text("❌ Terjadi kesalahan sistem. Silakan coba lagi")


# FUNGSI BARU untuk handle input detail reqdone
async def handle_reqdone_details(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Handler untuk proses multi-step reqdone"""
    user = update.effective_user
    state = reqdone_details_states.get(user.id)
    
    if not state:
        return False

    # Handle timeout (10 menit)
    if datetime.utcnow().timestamp() - state.get("start", 0) > 600:
        reqdone_details_states.pop(user.id, None)
        log_user_activity(user.id, user.username, "REQ_DONE", "Process timed out")
        await update.message.reply_text("⏰ Waktu habis. Silakan mulai lagi dengan /reqdone")
        return True

    text = (update.message.text or "").strip()
    log_user_activity(user.id, user.username, "REQ_DONE", f"Processing step {state['step']}: {text}")

    try:
        if text.lower() == "batal":
            reqdone_details_states.pop(user.id, None)
            log_user_activity(user.id, user.username, "REQ_DONE", "Process cancelled")
            await update.message.reply_text("❌ Proses dibatalkan")
            return True

        if state["step"] == "waiting_game_name":
            if len(text) < 2:
                await update.message.reply_text("❌ Nama game terlalu pendek (min 2 karakter)")
                return True

            state["details"]["nama_game"] = text
            state["step"] = "waiting_link_game"
            log_user_activity(user.id, user.username, "REQ_DONE", f"Game name set: {text}")
            
            await update.message.reply_text(
                "🔗 Masukkan link download game:\n"
                "(harus dimulai dengan http:// atau https://)\n"
                "Contoh: https://drive.google.com/file/example",
                parse_mode="Markdown"
            )
            return True

        elif state["step"] == "waiting_link_game":
            if not re.match(r"https?://", text):
                await update.message.reply_text("❌ Format link tidak valid. Harus diawali http:// atau https://")
                return True

            state["details"]["link_game"] = text
            state["step"] = "waiting_confirmation"
            log_user_activity(user.id, user.username, "REQ_DONE", f"Link set: {text}")
            
            # Buat pesan konfirmasi
            req_data = state["request_data"]
            details = state["details"]
            
            confirm_msg = (
                f"✅ *KONFIRMASI REQUEST {state['request_id']}*\n\n"
                f"📋 Request Asli:\n"
                f"Game: {req_data.get('nama_game', '-')}\n"
                f"Platform: {req_data.get('jenis_emulator', '-')}\n\n"
                f"📦 Akan dikirim:\n"
                f"Game: {details['nama_game']}\n"
                f"Link: {details['link_game']}\n\n"
                "Ketik *YA* untuk konfirmasi atau *BATAL* untuk membatalkan"
            )
            
            await update.message.reply_text(confirm_msg, parse_mode="Markdown")
            return True

        elif state["step"] == "waiting_confirmation":
            if text.upper() == "YA":
                # Proses pengiriman
                request_id = state["request_id"]
                details = state["details"]
                log_user_activity(user.id, user.username, "REQ_DONE", f"Confirming request {request_id}")
                
                # Update status di spreadsheet
                update_result = await update_request_status_api({
                    "request_id": request_id,
                    "link_game": details["link_game"],
                    "message": f"Game: {details['nama_game']}"
                })

                if update_result.get("status") != "success":
                    error_msg = update_result.get("message", "Unknown error")
                    log_user_activity(user.id, user.username, "REQ_DONE", f"Update failed: {error_msg}")
                    await update.message.reply_text(
                        f"❌ Gagal update request: {error_msg}\n"
                        "Silakan coba lagi atau hubungi developer."
                    )
                    reqdone_details_states.pop(user.id, None)
                    return True

                # Kirim notifikasi ke user
                user_id = state["request_data"].get("telegram_id")
                if user_id:
                    try:
                        await context.bot.send_message(
                            chat_id=int(user_id),
                            text=(
                                f"🎉 *REQUEST ANDA TELAH SELESAI*\n\n"
                                f"🆔 ID Request: {request_id}\n"
                                f"🆔 ID Game: {details['nama_game']}\n"
                                f"🔗 Link: {details['link_game']}\n\n"
                                "Selamat bermain!"
                            ),
                            parse_mode="Markdown"
                        )
                        log_user_activity(int(user_id), None, "REQUEST_COMPLETED", f"Request {request_id} completed")
                    except Exception as e:
                        logger.error(f"Gagal kirim notifikasi ke user: {str(e)}")
                        log_user_activity(user.id, user.username, "REQ_DONE", f"Failed to notify user: {str(e)}")

                log_user_activity(user.id, user.username, "REQ_DONE", f"Request {request_id} completed successfully")
                await update.message.reply_text(
                    f"✅ Request {request_id} berhasil diproses!\n"
                    f"Notifikasi telah dikirim ke user."
                )
                
            elif text.upper() == "BATAL":
                log_user_activity(user.id, user.username, "REQ_DONE", "Confirmation cancelled")
                await update.message.reply_text("❌ Proses dibatalkan")
            else:
                await update.message.reply_text("❌ Perintah tidak dikenali. Ketik YA atau BATAL")
                return True
                
            # Bersihkan state
            reqdone_details_states.pop(user.id, None)
            return True

    except Exception as e:
        logger.error(f"Error in handle_reqdone_details: {str(e)}")
        log_user_activity(user.id, user.username, "REQ_DONE", f"Error: {str(e)}")
        reqdone_details_states.pop(user.id, None)
        await update.message.reply_text(
            "❌ Terjadi kesalahan sistem. Silakan mulai proses dari awal.\n"
            f"Error: {str(e)}"
        )
        return True

    return False

async def read_all_requests() -> Dict:
    """Membaca semua request dari Google Sheets"""
    try:
        log_user_activity(0, None, "API_CALL", "Reading all requests")
        async with aiohttp.ClientSession() as session:
            async with session.post(
                REQUEST_GAME_API_URL,
                data={"action": "read"},
                timeout=15
            ) as response:
                return await response.json()
    except Exception as e:
        logger.error(f"Error reading requests: {str(e)}")
        log_user_activity(0, None, "API_CALL", f"Error reading requests: {str(e)}")
        return {"status": "error", "message": str(e)}

# FUNGSI BARU untuk reject request dengan alasan
async def cmd_reqreject(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tolak request dengan alasan"""
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "REQ_REJECT", "Unauthorized attempt")
        await update.message.reply_text("❌ Hanya admin.", parse_mode="Markdown")
        return
    
    args = context.args or []
    if len(args) < 2:
        log_user_activity(user.id, user.username, "REQ_REJECT", "Invalid format")
        await update.message.reply_text("❌ Format: /reqreject ID alasan penolakan", parse_mode="Markdown")
        return
    
    rid = args[0]
    reason = " ".join(args[1:])
    log_user_activity(user.id, user.username, "REQ_REJECT", f"Rejecting request {rid} with reason: {reason}")
    
    # Get request data
    j = await read_all_requests()
    if j.get("status") != "success":
        log_user_activity(user.id, user.username, "REQ_REJECT", "Failed to fetch requests")
        await update.message.reply_text("❌ Gagal mengambil data request.", parse_mode="Markdown")
        return
    
    data = j.get("data", [])
    request = next((x for x in data if str(x.get("request_id")) == str(rid)), None)
    if not request:
        log_user_activity(user.id, user.username, "REQ_REJECT", f"Request {rid} not found")
        await update.message.reply_text("❌ Request tidak ditemukan.", parse_mode="Markdown")
        return
    
    # Update request status
    update_payload = {
        "request_id": rid,
        "status_request": "REJECTED",
        "message": reason
    }
    
    res = await update_request_status_api(update_payload)
    
    if res.get("status") == "success":
        # Notify user
        user_telegram_id = request.get("telegram_id") or request.get("nomor_whatsapp")
        if user_telegram_id:
            try:
                user_msg = (
                    "❌ *REQUEST GAME ANDA DITOLAK*\n\n"
                    f"🆔 Request ID: {rid}\n"
                    f"🎮 Game: {request.get('nama_game', '-')}\n"
                    f"🕹️ Platform: {request.get('jenis_emulator', '-')}\n\n"
                    f"📝 Alasan penolakan:\n{reason}\n\n"
                    "💡 Anda dapat mengajukan request baru dengan /requestgame"
                )
                
                await context.bot.send_message(
                    chat_id=int(user_telegram_id),
                    text=user_msg,
                    parse_mode="Markdown"
                )
                
                log_user_activity(int(user_telegram_id), None, "REQUEST_REJECTED", f"Request {rid} rejected: {reason}")
                log_user_activity(user.id, user.username, "REQ_REJECT", f"Successfully rejected request {rid}")
                await update.message.reply_text(
                    f"✅ Request {rid} berhasil ditolak.\n"
                    f"📨 Notifikasi sudah dikirim ke user: {request.get('nama_user', '-')}",
                    parse_mode="Markdown"
                )
            except Exception as e:
                logger.error(f"Failed to notify user about rejection: {e}")
                log_user_activity(user.id, user.username, "REQ_REJECT", f"Failed to notify user: {str(e)}")
                await update.message.reply_text(
                    f"✅ Request {rid} ditolak.\n"
                    f"⚠️ Gagal mengirim notifikasi ke user (ID: {user_telegram_id})",
                    parse_mode="Markdown"
                )
        else:
            log_user_activity(user.id, user.username, "REQ_REJECT", f"Rejected request {rid} (no user ID)")
            await update.message.reply_text(f"✅ Request {rid} ditolak (tidak ada Telegram ID untuk notifikasi).", parse_mode="Markdown")
    else:
        error_msg = res.get("message", "Unknown error")
        log_user_activity(user.id, user.username, "REQ_REJECT", f"Failed to reject: {error_msg}")
        await update.message.reply_text(f"❌ Gagal menolak request: {error_msg}", parse_mode="Markdown")

async def cmd_listpendingreq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    # Hanya admin yang bisa mengakses
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "LIST_PENDING_REQ", "Unauthorized access")
        await update.message.reply_text("❌ Hanya admin yang bisa menggunakan perintah ini.")
        return
    
    log_user_activity(user.id, user.username, "LIST_PENDING_REQ", "Fetching pending requests")
    
    # Ambil semua request
    j = await read_all_requests()
    if j.get("status") != "success":
        log_user_activity(user.id, user.username, "LIST_PENDING_REQ", "Failed to fetch requests")
        await update.message.reply_text("❌ Gagal mengambil data request.")
        return
    
    # Filter hanya yang statusnya pending
    all_requests = j.get("data", [])
    pending_requests = [r for r in all_requests if str(r.get("status_request", "")).upper() == "PENDING"]
    
    if not pending_requests:
        log_user_activity(user.id, user.username, "LIST_PENDING_REQ", "No pending requests")
        await update.message.reply_text("📭 Tidak ada request yang pending.")
        return
    
    # Urutkan berdasarkan timestamp (terbaru pertama)
    pending_requests.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    
    # Simpan state pagination
    request_pagination_state[user.id] = {
        "page": 1,
        "data": pending_requests,
        "total_pages": math.ceil(len(pending_requests) / 5),
        "message_id": None
    }
    
    # Tampilkan halaman pertama
    await show_pending_requests_page(update, context, user.id)

async def show_pending_requests_page(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id: int):
    """Menampilkan halaman tertentu dari pending requests"""
    if user_id not in request_pagination_state:
        return
    
    state = request_pagination_state[user_id]
    page = state["page"]
    data = state["data"]
    total_pages = state["total_pages"]
    
    # Hitung index untuk halaman saat ini
    start_idx = (page - 1) * 5
    end_idx = start_idx + 5
    page_data = data[start_idx:end_idx]
    
    # Buat pesan
    message = f"📋 *REQUEST PENDING - HALAMAN {page}/{total_pages}*\n\n"
    message += f"📊 Total: {len(data)} request pending\n\n"
    
    for i, req in enumerate(page_data, start=start_idx + 1):
        # Format tanggal
        timestamp = req.get('timestamp', '-')
        if timestamp != '-':
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                month_names = {
                    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
                    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
                    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
                }
                timestamp = f"{dt.year}-{month_names[dt.month]}-{dt.day} {dt.hour:02d}:{dt.minute:02d}"
            except Exception:
                pass
        
        message += (
            f"🔹 *Request #{i}*\n"
            f"🆔 ID: `{req.get('request_id', '-')}`\n"
            f"🎮 Game: {req.get('nama_game', '-')}\n"
            f"🕹️ Platform: {req.get('jenis_emulator', '-')}\n"
            f"👤 User: {req.get('nama_user', '-')}\n"
            f"📱 WA: {req.get('nomor_whatsapp', '-')}\n"
            f"⏰ Waktu: {timestamp}\n"
        )
        
        if req.get('versi_game'):
            message += f"📦 Versi: {req.get('versi_game')}\n"
        if req.get('link_bahan'):
            message += f"🔗 Bahan: {req.get('link_bahan')}\n"
        
        message += "─" * 30 + "\n\n"
    
    # Buat keyboard navigation
    keyboard = []
    if total_pages > 1:
        if page > 1:
            keyboard.append([InlineKeyboardButton("⬅️ Sebelumnya", callback_data=f"pending_req_prev:{page}")])
        if page < total_pages:
            if page == 1:
                keyboard.append([InlineKeyboardButton("Selanjutnya ➡️", callback_data=f"pending_req_next:{page}")])
            else:
                # Jika ada tombol sebelumnya dan selanjutnya, gabungkan dalam satu baris
                keyboard[-1].append(InlineKeyboardButton("Selanjutnya ➡️", callback_data=f"pending_req_next:{page}"))
    
    # Tambahkan tombol refresh
    keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data="pending_req_refresh")])
    
    reply_markup = InlineKeyboardMarkup(keyboard) if keyboard else None
    
    # Kirim atau update message
    try:
        if state.get("message_id"):
            # Update existing message
            await context.bot.edit_message_text(
                chat_id=user_id,
                message_id=state["message_id"],
                text=message,
                parse_mode="Markdown",
                reply_markup=reply_markup,
                disable_web_page_preview=True
            )
        else:
            # Send new message
            sent_message = await context.bot.send_message(
                chat_id=user_id,
                text=message,
                parse_mode="Markdown",
                reply_markup=reply_markup,
                disable_web_page_preview=True
            )
            state["message_id"] = sent_message.message_id
            
    except Exception as e:
        logger.error(f"Error showing pending requests page: {str(e)}")
        # Jika error, kirim message baru
        sent_message = await context.bot.send_message(
            chat_id=user_id,
            text=message,
            parse_mode="Markdown",
            reply_markup=reply_markup,
            disable_web_page_preview=True
        )
        state["message_id"] = sent_message.message_id

# HANDLER UNTUK PENDING REQUESTS NAVIGATION
async def handle_pending_requests_nav(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user = query.from_user
    data = query.data
    
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "PENDING_REQ_NAV", "Unauthorized access")
        await query.edit_message_text("❌ Akses ditolak.")
        return
    
    if user.id not in request_pagination_state:
        log_user_activity(user.id, user.username, "PENDING_REQ_NAV", "No pagination state")
        await query.edit_message_text("❌ Session expired. Silakan gunakan /listpendingreq lagi.")
        return
    
    state = request_pagination_state[user.id]
    
    if data == "pending_req_refresh":
        log_user_activity(user.id, user.username, "PENDING_REQ_NAV", "Refreshing pending requests")
        # Refresh data
        j = await read_all_requests()
        if j.get("status") == "success":
            all_requests = j.get("data", [])
            pending_requests = [r for r in all_requests if str(r.get("status_request", "")).upper() == "PENDING"]
            pending_requests.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            
            state["data"] = pending_requests
            state["total_pages"] = math.ceil(len(pending_requests) / 5)
            
            # Jika halaman saat ini melebihi total pages, set ke halaman terakhir
            if state["page"] > state["total_pages"] and state["total_pages"] > 0:
                state["page"] = state["total_pages"]
            
            await show_pending_requests_page(update, context, user.id)
        return
    
    if data.startswith("pending_req_prev:"):
        page = int(data.split(":")[1])
        if page > 1:
            state["page"] = page - 1
            log_user_activity(user.id, user.username, "PENDING_REQ_NAV", f"Navigating to page {state['page']}")
            await show_pending_requests_page(update, context, user.id)
    
    elif data.startswith("pending_req_next:"):
        page = int(data.split(":")[1])
        if page < state["total_pages"]:
            state["page"] = page + 1
            log_user_activity(user.id, user.username, "PENDING_REQ_NAV", f"Navigating to page {state['page']}")
            await show_pending_requests_page(update, context, user.id)

# CLEANUP PAGINATION STATE
async def cleanup_pagination_states():
    """Bersihkan state pagination yang sudah expired"""
    current_time = datetime.utcnow().timestamp()
    expired_users = []
    
    for user_id, state in request_pagination_state.items():
        # Jika state lebih dari 1 jam, hapus
        if current_time - state.get("timestamp", 0) > 3600:
            expired_users.append(user_id)
    
    for user_id in expired_users:
        request_pagination_state.pop(user_id, None)



# ============================================
# BROADCAST (bc)
# ============================================
async def cmd_bc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin.", parse_mode="Markdown")
        return
    broadcast_states[update.effective_user.id] = {"step": "confirm", "start": datetime.utcnow().timestamp()}
    await update.message.reply_text("⚠️ *BROADCAST*\n\nApakah anda yakin ingin melakukan Broadcast?\n\n1. Ya\n2. Batalkan\n\n⏰ 3 menit", parse_mode="Markdown")

async def handle_bc_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    st = broadcast_states.get(user.id)
    if not st:
        return False
    txt = (update.message.text or "").strip()
    if st["step"] == "confirm":
        if txt == "1":
            st["step"] = "message"
            await update.message.reply_text("📢 *BROADCAST*\n\nSilakan kirim pesan yang ingin di-broadcast.\n⏰ 3 menit", parse_mode="Markdown")
            return True
        elif txt == "2":
            broadcast_states.pop(user.id, None)
            await update.message.reply_text("✅ Broadcast dibatalkan.", parse_mode="Markdown")
            return True
        else:
            await update.message.reply_text("❌ Pilihan tidak valid. Ketik 1 (Ya) atau 2 (Batalkan).", parse_mode="Markdown")
            return True
    if st["step"] == "message":
        st["message"] = txt
        st["step"] = "target"
        await update.message.reply_text("🎯 *PILIH TARGET*\n\n1. 1 Grup (grup target)\n2. Semua Grup yang terlihat bot\n\n⏰ 3 menit", parse_mode="Markdown")
        return True
    if st["step"] == "target":
        msg = st.get("message", "")
        if txt == "1":
            try:
                await context.bot.send_message(chat_id=TARGET_GROUP_ID, text=msg)
                await update.message.reply_text("✅ Pesan berhasil dikirim ke grup target.")
            except Exception as e:
                await update.message.reply_text(f"❌ Gagal kirim ke grup target: {e}")
        elif txt == "2":
            success = 0
            fail = 0
            for gid in list(seen_groups) + [TARGET_GROUP_ID]:
                try:
                    await context.bot.send_message(chat_id=gid, text=msg)
                    success += 1
                    await asyncio.sleep(1)
                except Exception:
                    fail += 1
            await update.message.reply_text(f"📢 *BROADCAST SELESAI*\n\n✅ Berhasil: {success}\n❌ Gagal: {fail}", parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ Pilihan tidak valid. Broadcast dibatalkan.")
        broadcast_states.pop(user.id, None)
        return True
    return False

# ============================================
# SCHEDULE / GROUP INFO
# ============================================
async def cmd_enableschedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gid = update.effective_chat.id
    if gid > 0 and not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin dapat mengaktifkan jadwal di grup.", parse_mode="Markdown")
        return
    gs = group_settings.setdefault(gid, {"enabled": False, "welcome": ""})
    gs["enabled"] = True
    await update.message.reply_text("✅ Auto-share *AKTIF* untuk grup ini.", parse_mode="Markdown")

async def cmd_disableschedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gid = update.effective_chat.id
    if gid > 0 and not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin dapat menonaktifkan jadwal di grup.", parse_mode="Markdown")
        return
    gs = group_settings.setdefault(gid, {"enabled": False, "welcome": ""})
    gs["enabled"] = False
    await update.message.reply_text("✅ Auto-share *DINONAKTIFKAN* untuk grup ini.", parse_mode="Markdown")

async def cmd_schedulestatus(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gid = update.effective_chat.id
    gs = group_settings.get(gid, {"enabled": False})
    await update.message.reply_text(f"📅 Auto-share: {'AKTIF' if gs.get('enabled') else 'NONAKTIF'}", parse_mode="Markdown")

async def cmd_groupinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type not in {"group", "supergroup"}:
        await update.message.reply_text("❌ Perintah ini hanya bisa digunakan di grup.", parse_mode="Markdown")
        return
    chat = update.effective_chat
    created = getattr(chat, "created_date", None)
    info = (
        "📌 *INFO GRUP*\n\n"
        f"🔹 Nama Grup: {chat.title}\n"
        f"🔹 ID Grup: {chat.id}\n"
        f"🔹 Jumlah Anggota: tidak tersedia via Bot API\n"
    )
    await update.message.reply_text(info, parse_mode="Markdown")

# Job: auto message to target group
async def job_auto_message(context: CallbackContext):
    global last_auto_message_id
    
    try:
        # Delete previous auto message if exists
        if last_auto_message_id:
            try:
                await context.bot.delete_message(chat_id=TARGET_GROUP_ID, message_id=last_auto_message_id)
            except Exception as delete_error:
                logger.warning(f"Failed to delete previous auto message: {delete_error}")
        
        # Generate message with game soon list (HANYA ke GROUP)
        message_content = generate_auto_message_with_soon()
        
        # Send new auto message HANYA ke GROUP dan store its ID
        sent_message = await context.bot.send_message(
            chat_id=TARGET_GROUP_ID,  # Hanya ke grup, bukan channel
            text=message_content
        )
        last_auto_message_id = sent_message.message_id
        
    except Exception as e:
        logger.error(f"job_auto_message error: {e}")



# ============================================
# AUTO SHARE HELPER FUNCTIONS
# ============================================

def save_last_checked_games():
    """Save last checked games to file"""
    try:
        with open(LAST_CHECKED_GAMES_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(list(last_checked_games)), f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save last checked games: {e}")

def save_shared_games():
    """Save shared games history to file"""
    try:
        with open(SHARED_GAMES_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(list(shared_game_history)), f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Failed to save shared games: {e}")

async def detect_new_games() -> List[Dict]:
    """Detect new games that haven't been checked before"""
    try:
        all_games = await get_all_games()
        if not all_games:
            return []
        
        new_games = []
        for game in all_games:
            game_id = str(game.get("game_id", "")).replace("GAME-", "")
            if not game_id or not game_id.isdigit():
                continue
                
            full_game_id = f"GAME-{game_id}"
            
            # Check if this is a new game (not in last_checked_games)
            if full_game_id not in last_checked_games:
                new_games.append(game)
                last_checked_games.add(full_game_id)
        
        # Save updated checked games
        if new_games:
            save_last_checked_games()
            logger.info(f"Detected {len(new_games)} new games")
        
        return new_games
        
    except Exception as e:
        logger.error(f"Error detecting new games: {e}")
        return []


# ============================================
# ADMIN COMMANDS FOR AUTO SHARE CONTROL
# ============================================

async def cmd_autoshare_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check auto share status"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan command ini.")
        return
    
    status = "🟢 AKTIF" if AUTO_SHARE_ENABLED else "🔴 NONAKTIF"
    
    # Update message untuk menunjukkan target yang berbeda
    message = f"""📊 STATUS AUTO SHARE

🔄 Status: {status}
⏱️ Interval Check: {AUTO_SHARE_CHECK_INTERVAL // 60} menit
📦 Batch Size: {AUTO_SHARE_BATCH_SIZE} game/batch
⏰ Delay: {AUTO_SHARE_DELAY_BETWEEN_GAMES} detik
🏢 Target Grup (Auto Message): {TARGET_GROUP_ID}
📺 Target Channel (Game Baru): {TARGET_CHANNEL_ID}

📈 Statistik:
🔍 Games Checked: {len(last_checked_games)}
📤 Games Shared: {len(shared_game_history)}

Commands:
/autoshare_on → Aktifkan auto share
/autoshare_off → Matikan auto share
/autoshare_reset → Reset tracking
/autoshare_test → Test deteksi game baru"""

    await update.message.reply_text(message)

async def cmd_autoshare_on(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enable auto share"""
    global AUTO_SHARE_ENABLED
    
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan command ini.")
        return
    
    AUTO_SHARE_ENABLED = True
    await update.message.reply_text("✅ Auto share DIAKTIFKAN")
    logger.info(f"Auto share enabled by admin {update.effective_user.id}")

async def cmd_autoshare_off(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Disable auto share"""
    global AUTO_SHARE_ENABLED
    
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan command ini.")
        return
    
    AUTO_SHARE_ENABLED = False
    await update.message.reply_text("🔴 Auto share DIMATIKAN")
    logger.info(f"Auto share disabled by admin {update.effective_user.id}")

async def cmd_autoshare_reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reset auto share tracking"""
    global last_checked_games, shared_game_history
    
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan command ini.")
        return
    
    # Backup current state
    backup_checked = len(last_checked_games)
    backup_shared = len(shared_game_history)
    
    # Reset
    last_checked_games.clear()
    shared_game_history.clear()
    
    # Save reset state
    save_last_checked_games()
    save_shared_games()
    
    message = f"""🔄 AUTO SHARE RESET

📊 Data yang direset:
🔍 Checked games: {backup_checked}
📤 Shared games: {backup_shared}

⚠️ Setelah reset:
→ Semua game akan dianggap baru
→ Auto share akan mulai dari awal  
→ History akan kosong"""

    await update.message.reply_text(message)
    logger.info(f"Auto share reset by admin {update.effective_user.id}")

async def cmd_autoshare_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Test auto share detection"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan command ini.")
        return
    
    await update.message.reply_text("🔍 Testing deteksi game baru...")
    
    try:
        new_games = await detect_new_games()
        
        if not new_games:
            message = "✅ Test selesai → Tidak ada game baru terdeteksi"
        else:
            platforms = {}
            for game in new_games:
                platform = detect_game_platform(game.get("nama_game", ""))
                platforms[platform] = platforms.get(platform, 0) + 1
            
            platform_info = "\n".join([f"  • {p}: {count}" for p, count in platforms.items()])
            
            message = f"""✅ TEST SELESAI

🆕 Game baru terdeteksi: {len(new_games)}

📊 Per Platform:
{platform_info}

🔄 Status auto share: {'🟢 Aktif' if AUTO_SHARE_ENABLED else '🔴 Nonaktif'}

Note: Game ini sudah ditandai sebagai 'checked' dan tidak akan dishare otomatis lagi."""
        
        await update.message.reply_text(message)
        
    except Exception as e:
        await update.message.reply_text(f"❌ Error saat test: {str(e)}")
        logger.error(f"Auto share test error: {e}")

async def cmd_autoshare_force(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Force run auto share for testing"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Hanya admin yang bisa menggunakan perintah ini.")
        return
    
    await update.message.reply_text("🔄 Menjalankan auto share secara paksa...")
    
    try:
        await job_auto_share_games(context)
        await update.message.reply_text("✅ Auto share selesai dijalankan.")
    except Exception as e:
        await update.message.reply_text(f"❌ Error saat menjalankan auto share: {str(e)}")
        logger.error(f"Error in force auto share: {e}")

async def job_auto_share_games(context: ContextTypes.DEFAULT_TYPE):
    """
    Auto-share game baru ke TARGET_CHANNEL_ID.
    Selalu kirim foto + caption (satu pesan).
    Jika caption > 1024:
      - hapus blok "🤖 Bot Commands ..."
      - jika masih panjang, diringkas dengan shrink_caption_to_fit()
    """
    try:
        if not AUTO_SHARE_ENABLED:
            return

        logger.info("Starting auto share games check...")

        # Ambil semua game dari API
        all_games = await get_all_games()
        if not all_games:
            logger.info("No games found from API")
            return

        # Deteksi game baru (belum pernah di-check & belum di-share)
        new_games: List[Dict] = []
        current_ids: Set[str] = set()

        for game in all_games:
            gid = str(game.get("game_id", "")).strip()
            if not gid:
                continue
            current_ids.add(gid)
            if gid not in last_checked_games and gid not in shared_game_history:
                new_games.append(game)

        logger.info(f"Found {len(new_games)} new games to potentially share")

        if not new_games:
            # update checkpoint lalu selesai
            last_checked_games.update(current_ids)
            save_last_checked_games()
            return

        # Kelompokkan "yang baru" berdasarkan base name + platform
        grouped_new: Dict[str, List[Dict]] = {}
        for game in new_games:
            name = game.get("nama_game", "")
            base = extract_base_game_name(name)
            platform = detect_game_platform(name) or "Other"
            gkey = f"{base}__{platform}"
            grouped_new.setdefault(gkey, []).append(game)

        logger.info(f"Grouped into {len(grouped_new)} unique game groups")

        shared_groups = 0
        CAPTION_LIMIT = TELEGRAM_CAPTION_LIMIT if "TELEGRAM_CAPTION_LIMIT" in globals() else 1024

        # Proses per grup
        for gkey, games_group in list(grouped_new.items()):
            if shared_groups >= AUTO_SHARE_BATCH_SIZE:
                break

            try:
                # ====== PERKAYA GRUP DENGAN SEMUA VARIAN FORMAT ======
                # Ambil base + platform dari salah satu item grup
                probe_name = games_group[0].get("nama_game", "")
                base = extract_base_game_name(probe_name)
                platform = detect_game_platform(probe_name) or "Other"

                # Cari semua entry lain (lama/baru) dengan base & platform yang sama
                complete_group = [
                    g for g in all_games
                    if extract_base_game_name(g.get("nama_game", "")) == base
                    and (detect_game_platform(g.get("nama_game", "")) or "Other") == platform
                ]
                # Jika karena alasan tertentu tidak ketemu, fallback ke games_group
                if not complete_group:
                    complete_group = games_group

                # 1) Build caption lengkap (pakai grup hasil perkaya)
                caption = create_combined_game_update_message(complete_group, include_commands=True)
                # 2) Jika terlalu panjang, buang Bot Commands
                if len(caption) > CAPTION_LIMIT:
                    caption = create_combined_game_update_message(complete_group, include_commands=False)
                # 3) Masih panjang? shrink
                if len(caption) > CAPTION_LIMIT:
                    caption = shrink_caption_to_fit(caption, CAPTION_LIMIT)

                # Pilih screenshot dari grup lengkap
                screenshot_url = pick_group_screenshot(complete_group)
                if not screenshot_url:
                    # Kalau tak ada gambar, kirim teks saja (fallback)
                    for target in TARGET_CHANNEL_ID:
                        try:
                            await context.bot.send_message(
                                chat_id=target,
                                text=caption,
                                parse_mode="Markdown",
                                disable_web_page_preview=True
                            )
                            if len(TARGET_CHANNEL_ID) > 1:
                                await asyncio.sleep(1)
                        except Exception as e_send:
                            logger.error(f"Error sending text to {target}: {e_send}")
                    # Tandai shared untuk item yang benar-benar baru (games_group)
                    for g in games_group:
                        shared_game_history.add(str(g.get("game_id", "")).strip())
                    shared_groups += 1
                    if shared_groups < AUTO_SHARE_BATCH_SIZE and len(grouped_new) > shared_groups:
                        await asyncio.sleep(AUTO_SHARE_DELAY_BETWEEN_GAMES)
                    continue

                # —— kirim SATU pesan: foto + caption ——
                for target in TARGET_CHANNEL_ID:
                    try:
                        await context.bot.send_photo(
                            chat_id=target,
                            photo=screenshot_url,
                            caption=caption,
                            parse_mode="Markdown"
                        )
                        if len(TARGET_CHANNEL_ID) > 1:
                            await asyncio.sleep(1)
                    except Exception as e_send:
                        logger.error(f"Error sending photo+caption to {target}: {e_send}")
                        # fallback darurat: kirim teks saja
                        try:
                            await context.bot.send_message(
                                chat_id=target,
                                text=caption,
                                parse_mode="Markdown",
                                disable_web_page_preview=True
                            )
                        except Exception as e2:
                            logger.error(f"Fallback text also failed for {target}: {e2}")

                # Tandai shared dan jeda antarkelompok
                for g in games_group:
                    shared_game_history.add(str(g.get("game_id", "")).strip())
                shared_groups += 1

                if shared_groups < AUTO_SHARE_BATCH_SIZE and len(grouped_new) > shared_groups:
                    await asyncio.sleep(AUTO_SHARE_DELAY_BETWEEN_GAMES)

            except Exception as e_group:
                logger.error(f"Error auto-sharing group {gkey}: {e_group}")
                logger.error(traceback.format_exc())
                continue

        if shared_groups > 0:
            save_shared_games()

        last_checked_games.update(current_ids)
        save_last_checked_games()

        logger.info(f"Auto share completed: {shared_groups} group(s) shared")

    except Exception as e:
        logger.error(f"Error in auto share job: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")


def create_combined_game_update_message(
    games: List[Dict],
    include_commands: bool = True,
    all_games_catalog: Optional[List[Dict]] = None,  # NEW: sumber lengkap untuk memperkaya format
) -> str:
    if not games:
        return ""

    grouped = {}
    primary_base = None
    primary_platform = None

    # 1) data dasar dari batch yang diterima (biasanya 'yang terbaru')
    for game in games:
        game_name = game.get("nama_game", "")
        game_id = str(game.get("game_id", "")).replace("GAME-", "")
        if not game_id.isdigit():
            continue
        base = extract_base_game_name(game_name)
        platform = detect_game_platform(game_name) or "Other"
        fmt = detect_file_format(game_name)

        if primary_base is None:
            primary_base, primary_platform = base, platform

        key = f"{base}__{platform}"
        if key not in grouped:
            grouped[key] = {
                "base": base,
                "platform": platform,
                "formats": {},
                "original_name": game_name,
            }
        grouped[key]["formats"].setdefault(fmt, [])
        if game_id not in grouped[key]["formats"][fmt]:
            grouped[key]["formats"][fmt].append(game_id)

    # 2) PERKAYA dari katalog lengkap → supaya CHD/BIN/RAR/TEXTURE ikut terbaca
    if all_games_catalog and primary_base:
        key = f"{primary_base}__{primary_platform}"
        grouped.setdefault(
            key,
            {"base": primary_base, "platform": primary_platform, "formats": {}, "original_name": games[0].get("nama_game", "")},
        )
        for g2 in all_games_catalog:
            name2 = g2.get("nama_game", "")
            base2 = extract_base_game_name(name2)
            plat2 = detect_game_platform(name2) or "Other"
            if base2 != primary_base or plat2 != primary_platform:
                continue
            gid2 = str(g2.get("game_id", "")).replace("GAME-", "")
            if not gid2.isdigit():
                continue
            fmt2 = detect_file_format(name2)
            grouped[key]["formats"].setdefault(fmt2, [])
            if gid2 not in grouped[key]["formats"][fmt2]:
                grouped[key]["formats"][fmt2].append(gid2)

    if not grouped:
        return ""

    # ===== OUTPUT (tetap seperti sebelumnya) =====
    _, data = next(iter(grouped.items()))
    base_name = data["base"]
    platform = data["platform"]
    platform_upper = (platform or "").upper()
    formats = data["formats"]

    web_link = create_game_web_link(base_name)

    lines = []
    lines.append(f"🆕 UPDATE GAME BARU {platform}!\n")
    lines.append(f"🎮 Nama Game : {base_name}")

    if platform_upper == "SWITCH":
        order = ["NSP", "XCI", "NSP Part", "XCI Part"]
        for fmt in order:
            if fmt in formats and formats[fmt]:
                ids = ", ".join(sorted(set(formats[fmt])))
                lines.append(f"🏷️ ID Game {fmt}: {ids}")
    elif platform_upper in {"PS2", "PSP", "WII"}:
        # urutan format di bawah ini sudah ada di kode kamu
        order = ["CHD", "ISO", "CSO", "TEXTURE", "BIN", "RAR", "CISO", "RVZ", "WBFS"]
        for fmt in order:
            if fmt in formats and formats[fmt]:
                ids = ", ".join(sorted(set(formats[fmt])))
                lines.append(f"🏷️ ID Game {fmt}: {ids}")
    elif platform_upper in {"PS VITA", "PSVITA", "ANDROID"}:
        all_ids: List[str] = []
        for arr in formats.values():
            all_ids.extend(arr)
        if all_ids:
            ids = ", ".join(sorted(set(all_ids)))
            lines.append(f"🏷️ ID Game : {ids}")
    else:
        for fmt, arr in formats.items():
            if fmt and fmt != "Unknown" and arr:
                ids = ", ".join(sorted(set(arr)))
                lines.append(f"🏷️ ID Game {fmt}: {ids}")

    lines.append(f"🖥️ Emulator : {platform}")
    lines.append(f"🔗 Link Game : {web_link}")
    lines.append("✨ Join Grup INDapk ✨ :")
    lines.append("📲 Telegram : https://t.me/indapkgroup")
    lines.append("💬 WhatsApp : https://chat.whatsapp.com/EQGL0y5OTwUGYWsbuoJ7pA\n")
    lines.append(
        "📌 Catatan Penting : Jika di web belum ada gamenya, silahkan gunakan di bot, karna di bot lebih update, silahkan ketik aja /download ID Gamenya, dan sudah bisa download lebih awal daripada harus nunggu di web!\n"
    )

    if include_commands:
        lines.append("🎮 Cara Akses Game atau Download")
        lines.append("🔑 Gunakan perintah: /download ID GAME")
        lines.append("📌 Contoh Penggunaan:")
        lines.append("/download 1234 (Gunakan perintah ini di chat pribadi dengan bot)")
        lines.append("🤖 Bot Commands:")
        lines.append("• /help - Lihat menu bot")
        lines.append("• /terbaru - Lihat game terbaru dari web indapk")
        lines.append("• /requestgame - Untuk Request Game")
        lines.append("• /cari - Pencarian game")
        lines.append("• /switch - Lihat list game Switch")
        lines.append("• /psvita - Lihat list game PSVita")
        lines.append("• /ps2 - Lihat list game PS2")
        lines.append("• /psp - Lihat list game PSP")
        lines.append("• /Wii - Lihat list game Wii")

    return "\n".join(lines)






# ============================================
# ADD SOON FITUR
# ============================================
async def cmd_addsoon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command untuk menambah game soon"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan perintah ini.")
        return
    
    # Mulai state untuk add soon
    addsoon_states[user_id] = {
        "step": "nama_game",
        "data": {},
        "timeout": datetime.utcnow() + timedelta(minutes=3)
    }
    
    await update.message.reply_text(
        "🎮 *Tambah Game Soon*\n\n"
        "Silahkan masukkan Nama Gamenya\n"
        "⏰ Kadaluarsa dalam 3 menit",
        parse_mode="Markdown"
    )

async def cmd_donesoon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command untuk menandai game soon sebagai selesai"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan perintah ini.")
        return
    
    if not game_soon_data:
        await update.message.reply_text("❌ Tidak ada game dalam daftar soon.")
        return
    
    # Mulai state untuk done soon
    donesoon_states[user_id] = {
        "step": "pilih_game",
        "timeout": datetime.utcnow() + timedelta(minutes=3)
    }
    
    game_list = ""
    for i, game in enumerate(game_soon_data, 1):
        game_list += f"{i}. {game['nama_game']} | {game['emulator']}\n"
    
    await update.message.reply_text(
        "✅ *Game Soon Selesai*\n\n"
        "Silahkan pilih game yang sudah selesai dimasukkan ke web:\n\n"
        f"{game_list}\n"
        "⏰ Kadaluarsa dalam 3 menit\n\n"
        "Ketik nomor game yang dipilih:",
        parse_mode="Markdown"
    )

async def cmd_deletesoon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command untuk menghapus game soon"""
    user_id = update.effective_user.id
    
    if not is_admin(user_id):
        await update.message.reply_text("❌ Hanya admin yang dapat menggunakan perintah ini.")
        return
    
    if not game_soon_data:
        await update.message.reply_text("❌ Tidak ada game dalam daftar soon.")
        return
    
    # Mulai state untuk delete soon
    deletesoon_states[user_id] = {
        "step": "pilih_game",
        "timeout": datetime.utcnow() + timedelta(minutes=3)
    }
    
    game_list = ""
    for i, game in enumerate(game_soon_data, 1):
        game_list += f"{i}. {game['nama_game']} | {game['emulator']}\n"
    
    await update.message.reply_text(
        "🗑️ *Hapus Game Soon*\n\n"
        "Silahkan pilih game yang ingin dihapus dari data sistem:\n\n"
        f"{game_list}\n"
        "⏰ Kadaluarsa dalam 3 menit\n\n"
        "Ketik nomor game yang dipilih:",
        parse_mode="Markdown"
    )


async def handle_addsoon_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Handle text untuk proses add soon"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    
    if user_id not in addsoon_states:
        return False
    
    state = addsoon_states[user_id]
    
    # Check timeout
    if datetime.utcnow() > state["timeout"]:
        del addsoon_states[user_id]
        await update.message.reply_text("⏰ Waktu habis. Silahkan mulai lagi dengan /addsoon")
        return True
    
    if state["step"] == "nama_game":
        state["data"]["nama_game"] = text
        state["step"] = "emulator"
        state["timeout"] = datetime.utcnow() + timedelta(minutes=3)
        
        await update.message.reply_text(
            "🎮 Silahkan pilih emulatornya:\n\n"
            "1. Switch\n"
            "2. PS2\n"
            "3. PSP\n"
            "4. Wii\n"
            "5. PS Vita\n"
            "6. Android\n"
            "7. PC\n\n"
            "⏰ Kadaluarsa dalam 3 menit\n\n"
            "Ketik nomor emulator:",
            parse_mode="Markdown"
        )
        
    elif state["step"] == "emulator":
        emulator_map = {
            "1": "Switch",
            "2": "PS2", 
            "3": "PSP",
            "4": "Wii",
            "5": "PS Vita",
            "6": "Android",
            "7": "PC"
        }
        
        if text not in emulator_map:
            await update.message.reply_text("❌ Pilihan tidak valid. Ketik nomor 1-6.")
            return True
        
        state["data"]["emulator"] = emulator_map[text]
        state["data"]["tanggal_tambah"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        
        # Simpan ke data
        game_soon_data.append(state["data"])
        save_game_soon_data()
        
        await update.message.reply_text(
            f"✅ *Game Soon Berhasil Ditambahkan*\n\n"
            f"🎮 Nama Game: {state['data']['nama_game']}\n"
            f"📱 Emulator: {state['data']['emulator']}\n"
            f"📅 Tanggal: {state['data']['tanggal_tambah']}",
            parse_mode="Markdown"
        )
        
        del addsoon_states[user_id]
    
    return True

async def handle_donesoon_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Handle text untuk proses done soon"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    
    if user_id not in donesoon_states:
        return False
    
    state = donesoon_states[user_id]
    
    # Check timeout
    if datetime.utcnow() > state["timeout"]:
        del donesoon_states[user_id]
        await update.message.reply_text("⏰ Waktu habis. Silahkan mulai lagi dengan /donesoon")
        return True
    
    if state["step"] == "pilih_game":
        try:
            game_index = int(text) - 1
            if game_index < 0 or game_index >= len(game_soon_data):
                await update.message.reply_text("❌ Nomor game tidak valid.")
                return True
            
            selected_game = game_soon_data[game_index]
            
            # Buat link web check
            web_link = create_game_web_link(selected_game["nama_game"])
            
            # Hapus dari data soon
            game_soon_data.pop(game_index)
            save_game_soon_data()
            
            await update.message.reply_text(
                f"✅ *Game Selesai*\n\n"
                f"🎮 {selected_game['nama_game']} | {selected_game['emulator']}\n\n"
                f"Cek di web: {web_link}",
                parse_mode="Markdown"
            )
            
            del donesoon_states[user_id]
            
        except ValueError:
            await update.message.reply_text("❌ Masukkan nomor yang valid.")
            return True
    
    return True

async def handle_deletesoon_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Handle text untuk proses delete soon"""
    user_id = update.effective_user.id
    text = update.message.text.strip()
    
    if user_id not in deletesoon_states:
        return False
    
    state = deletesoon_states[user_id]
    
    # Check timeout
    if datetime.utcnow() > state["timeout"]:
        del deletesoon_states[user_id]
        await update.message.reply_text("⏰ Waktu habis. Silahkan mulai lagi dengan /deletesoon")
        return True
    
    if state["step"] == "pilih_game":
        try:
            game_index = int(text) - 1
            if game_index < 0 or game_index >= len(game_soon_data):
                await update.message.reply_text("❌ Nomor game tidak valid.")
                return True
            
            selected_game = game_soon_data[game_index]
            
            # Hapus dari data soon
            game_soon_data.pop(game_index)
            save_game_soon_data()
            
            await update.message.reply_text(
                f"🗑️ *Game Dihapus*\n\n"
                f"🎮 {selected_game['nama_game']} | {selected_game['emulator']}\n\n"
                f"Game berhasil dihapus dari daftar soon.",
                parse_mode="Markdown"
            )
            
            del deletesoon_states[user_id]
            
        except ValueError:
            await update.message.reply_text("❌ Masukkan nomor yang valid.")
            return True
    
    return True


# ============================================
# APKSGI LIST GAME - AUTO SHARE GAME - Download Game
# ============================================
# === APKSGI: ambil semua game (dari Google Apps Script) ===
async def get_all_apksgi_games() -> List[Dict]:
    """
    Mengambil list game dari APKSGI_API_URL (action=getGames).
    Struktur item yang dipakai: { id|game_id|ID|ID Game, nama_game|Nama Game, ukuran_game|Ukuran Game, ... }
    """
    try:
        log_user_activity(0, "SYSTEM", "APKSGI_FETCH_START", "Fetching all APKSGI games from API")
        r = await http_post(APKSGI_API_URL, {"action": "getGames"}, 25)
        j = r.json()
        if j.get("status") == "success":
            data = j.get("data", [])
            log_user_activity(0, "SYSTEM", "APKSGI_FETCH_SUCCESS", f"Retrieved {len(data)} games")
            return data
        
        log_user_activity(0, "SYSTEM", "APKSGI_FETCH_EMPTY", "API returned no data")
        return []
    except Exception as e:
        logger.error(f"get_all_apksgi_games error: {e}")
        log_user_activity(0, "SYSTEM", "APKSGI_FETCH_ERROR", f"API error: {str(e)}")
        return []



# --- REPLACE: _format_apksgi_page ---
def _format_apksgi_page(games: List[Dict], page: int, per_page: int = 20) -> Tuple[str, int]:
    if not games:
        log_user_activity(0, "SYSTEM", "APKSGI_FORMAT_EMPTY", "No games to format")
        return "📭 Tidak ada data game APKSGI.", 1

    log_user_activity(0, "SYSTEM", "APKSGI_FORMAT_START", f"Formatting {len(games)} games for page {page}")

    # Kelompokkan: base -> {plat -> entry}, dedup per platform (ambil yang pertama)
    groups: Dict[str, Dict[str, Dict]] = {}
    order: List[str] = []

    for g in games:
        gid  = str(g.get("id") or g.get("game_id") or g.get("ID") or g.get("ID Game") or "").strip()
        name = str(g.get("nama_game") or g.get("Nama Game") or "").strip()
        size = str(g.get("ukuran_game") or g.get("Ukuran Game") or "-").strip()

        base, plat = apksgi_split_name_platform(name)
        plat = (plat or "OTHER").upper()

        if base not in groups:
            groups[base] = {}
            order.append(base)
        if plat not in groups[base]:  # dedup per platform
            groups[base][plat] = {"id": gid, "plat": plat, "name": name, "size": size}

    plat_icon = {"APK": "📱", "PC": "🖥️"}

    # Bangun baris-baris untuk paginasi
    rows: List[str] = []
    for idx, base in enumerate(order):
        variants = groups[base]

        # Nama game di atas (selalu ditampilkan)
        rows.append(f"{escape(base)}")

        # Urutkan: PC → APK → lainnya (jika ada)
        def _append_variant(plat_key: str):
            v = variants.get(plat_key)
            if not v:
                return
            icon = plat_icon.get(plat_key, "🎮")
            rows.append(f"{escape(v['id'])} {icon} {plat_key} • {escape(v['size'])}")

        _append_variant("APK")
        _append_variant("PC")

        # Platform lain (jarang, tapi dukung)
        for p, v in variants.items():
            if p in {"PC", "APK"}:
                continue
            rows.append(f"{escape(v['id'])} 🎮 {escape(p)} • {escape(v['size'])}")

        # Spasi antar judul (kecuali terakhir supaya rapi)
        if idx != len(order) - 1:
            rows.append("")

    total_pages = max(1, math.ceil(len(rows) / per_page))
    page = max(1, min(page, total_pages))
    start = (page - 1) * per_page
    chunk = rows[start:start + per_page]

    log_user_activity(0, "SYSTEM", "APKSGI_FORMAT_COMPLETE",
                      f"groups={len(groups)} rows={len(rows)} page={page}/{total_pages}")

    # Header + isi + footer (tanpa tag <b> agar sesuai contoh)
    lines = [f"📱 DAFTAR GAME APKSGI (Hal {page}/{total_pages})", ""]
    lines.append("ID | Nama Game | Ukuran")
    lines.extend(chunk)
    lines.append("")
    lines.append("•  Join Channel: https://t.me/patreongamessID")
    lines.append("•  Join Grup Diskusi: https://t.me/patreonGamesID")
    lines.append("")
    lines.append("❗GUNAKAN BOT NYA DI CHAT PRIBADI!")
    lines.append("@INDapkBot ← Gunakan di chat bot")
    lines.append("")
    lines.append("•  🔗 /downloadapksgi &lt;ID&gt;")
    lines.append("•  🔍 /cari_apksgi &lt;nama/category/ID&gt;")

    return "\n".join(lines), total_pages


async def cmd_apksgi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tampilkan daftar APKSGI (ID | Nama | Ukuran) dengan paginasi.
       Hanya untuk user yang sudah register.
    """
    user = update.effective_user
    log_user_activity(user.id, user.username, "APKSGI_LIST_REQUEST", "User requesting APKSGI games list")

    # ✅ Cek registrasi
    ud = await get_user_data(str(user.id))
    if ud.get("status") != "success":
        log_user_activity(user.id, user.username, "APKSGI_LIST_BLOCKED", "User not registered")
        await update.message.reply_text(
            "🚧 Fitur khusus pengguna terdaftar.\n"
            "Silakan daftar dulu dengan mengetik /daftar (atau /register)."
        )
        return

    loading = await update.message.reply_text("⏳ Mengambil daftar game APKSGI...")
    try:
        games = await get_all_apksgi_games()
        log_user_activity(user.id, user.username, "APKSGI_LIST_FETCH_DONE", f"Retrieved {len(games)} games")
        
        # Sort default: terbaru di atas jika ada timestamp, else nama
        try:
            games.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            log_user_activity(user.id, user.username, "APKSGI_LIST_SORTED", "Sorted by timestamp")
        except Exception:
            games.sort(key=lambda x: (x.get("nama_game") or x.get("Nama Game") or "").lower())
            log_user_activity(user.id, user.username, "APKSGI_LIST_SORTED", "Sorted by name")

        # Simpan state
        apksgi_pages_state[user.id] = {
            "games": games,
            "page": 1,
            "per_page": 20,
            "total_pages": math.ceil(len(games) / 20)
        }
        log_user_activity(user.id, user.username, "APKSGI_LIST_STATE_SAVED", f"Saved pagination state for {len(games)} games")

        msg, total_pages = _format_apksgi_page(games, 1, 20)
        
        # Buat tombol navigasi dengan angka halaman
        buttons = _create_apksgi_pagination_buttons(1, total_pages)
        
        await update.message.reply_text(
            msg,
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons) if buttons else None
        )
        log_user_activity(user.id, user.username, "APKSGI_LIST_SENT", f"Sent page 1/{total_pages} with {len(games)} games")
    except Exception as e:
        log_user_activity(user.id, user.username, "APKSGI_LIST_ERROR", f"Error: {str(e)}")
    finally:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading.message_id)
        except Exception:
            pass

async def handle_apksgi_nav(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Navigasi paginasi untuk /apksgi"""
    q = update.callback_query
    await q.answer()
    user_id = q.from_user.id
    username = getattr(q.from_user, "username", "")

    # Handle tombol pencarian
    if q.data == "apksgi_search":
        # Set mode pencarian
        context.user_data["apksgi_search_mode"] = True
        
        # Set timeout untuk search mode (5 menit)
        context.job_queue.run_once(
            lambda ctx: clear_apksgi_search_mode(ctx, user_id),
            when=300,  # 5 menit
            chat_id=update.effective_chat.id
        )
        
        await q.edit_message_text(
            "🔍 *Mode Pencarian APKSGI Aktif*\n\n"
            "Silahkan masukkan kata kunci pencarian:\n\n"
            "📝 *Yang bisa dicari:*\n"
            "• Nama Game (contoh: `Genshin Impact`)\n"
            "• Category (contoh: `RPG`, `Action`)\n"
            "• ID Game (contoh: `1234`)\n\n"
            "💡 *Tips:*\n"
            "• Gunakan kata kunci yang umum\n"
            "• Tidak perlu mengetik nama lengkap\n"
            "• Ketik `batal` untuk membatalkan\n\n"
            "⏱️ Mode pencarian akan berakhir dalam 5 menit",
            parse_mode="Markdown"
        )
        return

    # Handle tombol navigasi halaman
    if q.data.startswith("apksgi_nav:"):
        try:
            _, page_str = q.data.split(":")
            page = int(page_str)
            log_user_activity(user_id, username, "APKSGI_NAV_PAGE_PARSED", f"Navigating to page {page}")
        except Exception as e:
            logger.error(f"Error parsing page from {q.data}: {e}")
            await q.edit_message_text("❌ Error navigasi. Silakan jalankan /apksgi lagi.")
            return

        state = apksgi_pages_state.get(user_id)
        if not state:
            log_user_activity(user_id, username, "APKSGI_NAV_NO_STATE", "Session expired")
            await q.edit_message_text("⚠️ Sesi sudah berakhir. Jalankan /apksgi lagi.", parse_mode="HTML")
            return

        games = state["games"]
        per_page = state["per_page"]
        
        # Format message dengan search info jika ada
        msg, total_pages = _format_apksgi_page(games, page, per_page)
        
        # Add search header if this is search results
        if state.get("is_search") and state.get("search_query"):
            search_query = state["search_query"]
            search_header = f"🔍 *Hasil pencarian untuk '{search_query}'*\n📊 Ditemukan {len(games)} game\n\n"
            msg = search_header + msg

        # Update state dengan halaman baru
        state["page"] = page
        
        # Buat tombol pagination baru
        buttons = _create_apksgi_pagination_buttons(page, total_pages)

        await q.edit_message_text(
            msg, parse_mode="HTML", disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons) if buttons else None
        )
        log_user_activity(user_id, username, "APKSGI_NAV_SUCCESS", f"Navigated to page {page}/{total_pages}")
        return

    # Handle callback yang tidak dikenali
    logger.warning(f"Unknown callback data: {q.data}")
    await q.answer("❌ Perintah tidak dikenali", show_alert=True)


async def handle_apksgi_search_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Tangani input pencarian dalam mode pencarian APKSGI"""
    user = update.effective_user
    user_id = user.id
    
    # Cek apakah user sedang dalam mode pencarian
    if not context.user_data.get("apksgi_search_mode", False):
        return False
    
    search_query = (update.message.text or "").strip()
    
    # Jika user membatalkan pencarian
    if search_query.lower() in ['batal', 'cancel', 'exit', 'stop']:
        context.user_data["apksgi_search_mode"] = False
        await update.message.reply_text("❌ Pencarian dibatalkan.")
        return True
    
    # Proses pencarian
    loading = await update.message.reply_text("🔍 Mencari game...")
    
    try:
        # Dapatkan semua game dari API
        games = await get_all_apksgi_games()
        if not games:
            await update.message.reply_text("❌ Tidak ada data game yang tersedia.")
            context.user_data["apksgi_search_mode"] = False
            return True
        
        # Filter game berdasarkan query
        results = []
        search_lower = search_query.lower()
        
        for game in games:
            game_id = str(game.get("id") or game.get("game_id") or game.get("ID") or game.get("ID Game") or "").strip()
            game_name = str(game.get("nama_game") or game.get("Nama Game") or "").strip().lower()
            game_category = str(game.get("category") or game.get("Category") or "").strip().lower()
            
            # Cek apakah query cocok dengan ID, nama, atau category
            if (search_lower in game_name or 
                search_lower in game_category or 
                search_query == game_id):
                results.append(game)
        
        if not results:
            await update.message.reply_text(
                f"❌ Tidak ditemukan game untuk '{search_query}'\n\n"
                f"💡 Tips:\n"
                f"• Coba kata kunci yang lebih umum\n"
                f"• Periksa ejaan\n"
                f"• Gunakan category seperti 'RPG', 'Action', dll\n"
                f"• Atau gunakan ID game langsung\n\n"
                f"Ketik 'batal' untuk keluar dari pencarian."
            )
            # Tetap dalam mode pencarian untuk mencoba lagi
            return True
        
        # Simpan hasil pencarian ke state
        apksgi_pages_state[user_id] = {
            "games": results,
            "page": 1,
            "per_page": 20,
            "total_pages": math.ceil(len(results) / 20),
            "is_search": True,
            "search_query": search_query
        }
        
        # Format dan tampilkan hasil
        msg, total_pages = _format_apksgi_page(results, 1, 20)
        buttons = _create_apksgi_pagination_buttons(1, total_pages)
        
        # Add search info to message
        search_header = f"🔍 *Hasil pencarian untuk '{search_query}'*\n📊 Ditemukan {len(results)} game\n\n"
        
        await update.message.reply_text(
            search_header + msg,
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons) if buttons else None
        )
        
        # Keluar dari mode pencarian setelah berhasil menampilkan hasil
        context.user_data["apksgi_search_mode"] = False
        
    except Exception as e:
        logger.error(f"Error in APKSGI search: {e}")
        await update.message.reply_text("❌ Terjadi error saat mencari game. Silakan coba lagi.")
    
    finally:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading.message_id)
        except Exception:
            pass
    
    return True

async def handle_apksgi_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Tangani pencarian game APKSGI"""
    user = update.effective_user
    
    # Debug: Tampilkan status mode pencarian
    logger.info(f"APKSGI Search Mode Check: {context.user_data.get('apksgi_search_mode')}")
    logger.info(f"User ID: {user.id}, Message: {update.message.text}")
    
    # Cek apakah user dalam mode pencarian
    if not context.user_data.get("apksgi_search_mode"):
        logger.info("Not in APKSGI search mode")
        return False
    
    search_query = (update.message.text or "").strip()
    logger.info(f"Search query received: {search_query}")
    
    if not search_query:
        await update.message.reply_text("❌ Masukkan kata kunci pencarian.")
        # Tetap dalam mode pencarian
        return True
    
    # Check if user wants to exit search mode
    if search_query.lower() in ['batal', 'cancel', 'exit', 'stop']:
        context.user_data["apksgi_search_mode"] = False
        await update.message.reply_text("❌ Pencarian dibatalkan.")
        logger.info(f"User {user.id} cancelled search mode")
        return True
    
    log_user_activity(user.id, user.username, "APKSGI_SEARCH", f"Search query: {search_query}")
    
    loading = await update.message.reply_text("🔍 Mencari game...")
    
    try:
        # Dapatkan semua game dari API
        games = await get_all_apksgi_games()
        if not games:
            await update.message.reply_text("❌ Tidak ada data game yang tersedia.")
            context.user_data["apksgi_search_mode"] = False
            return True
        
        # Filter game berdasarkan query (case insensitive)
        results = []
        search_lower = search_query.lower()
        
        for game in games:
            game_id = str(game.get("id") or game.get("game_id") or game.get("ID") or game.get("ID Game") or "").strip()
            game_name = str(game.get("nama_game") or game.get("Nama Game") or "").strip()
            game_category = str(game.get("category") or game.get("Category") or "").strip()
            
            # Cek apakah query cocok dengan ID, nama, atau category
            if (search_lower in game_name.lower() or 
                search_lower in game_category.lower() or 
                search_query == game_id):
                results.append(game)
        
        logger.info(f"Search results found: {len(results)}")
        
        if not results:
            await update.message.reply_text(
                f"❌ Tidak ditemukan game untuk '{search_query}'\n\n"
                f"💡 Tips:\n"
                f"• Coba kata kunci yang lebih umum\n"
                f"• Periksa ejaan\n"
                f"• Gunakan category seperti 'RPG', 'Action', dll\n"
                f"• Atau gunakan ID game langsung\n\n"
                f"Ketik 'batal' untuk keluar dari pencarian."
            )
            # Tetap dalam mode pencarian untuk mencoba lagi
            return True
        
        # Simpan hasil pencarian ke state
        apksgi_pages_state[user.id] = {
            "games": results,
            "page": 1,
            "per_page": 20,
            "total_pages": math.ceil(len(results) / 20),
            "is_search": True,
            "search_query": search_query
        }
        
        # Format dan tampilkan hasil
        msg, total_pages = _format_apksgi_page(results, 1, 20)
        buttons = _create_apksgi_pagination_buttons(1, total_pages)
        
        # Add search info to message
        search_header = f"🔍 *Hasil pencarian untuk '{search_query}'*\n📊 Ditemukan {len(results)} game\n\n"
        
        await update.message.reply_text(
            search_header + msg,
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons) if buttons else None
        )
        
        log_user_activity(user.id, user.username, "APKSGI_SEARCH_SUCCESS", f"Found {len(results)} results")
        
    except Exception as e:
        logger.error(f"Error in APKSGI search: {e}")
        log_user_activity(user.id, user.username, "APKSGI_SEARCH_ERROR", f"Error: {str(e)}")
        await update.message.reply_text("❌ Terjadi error saat mencari game. Silakan coba lagi.")
    
    finally:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading.message_id)
        except Exception:
            pass
    
    # Keluar dari mode pencarian setelah berhasil menampilkan hasil
    context.user_data["apksgi_search_mode"] = False
    logger.info(f"Exited APKSGI search mode for user {user.id}")
    return True

async def cmd_cari_apksgi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Command untuk mencari game APKSGI"""
    user = update.effective_user
    
    # Cek registrasi
    ud = await get_user_data(str(user.id))
    if ud.get("status") != "success":
        await update.message.reply_text(
            "🚧 Fitur khusus pengguna terdaftar.\n"
            "Silakan daftar dulu dengan mengetik /daftar (atau /register)."
        )
        return
    
    args = context.args
    if not args:
        await update.message.reply_text(
            "🔍 *Cari Game APKSGI*\n\n"
            "Format: `/cari_apksgi <kata_kunci>`\n\n"
            "Cari berdasarkan:\n"
            "- Nama Game\n"
            "- Category\n"
            "- ID Game\n\n"
            "Contoh: `/cari_apksgi Genshin Impact` atau `/cari_apksgi RPG` atau `/cari_apksgi 1234`",
            parse_mode="Markdown"
        )
        return
    
    search_query = " ".join(args)
    log_user_activity(user.id, user.username, "APKSGI_SEARCH_CMD", f"Search command: {search_query}")
    
    loading = await update.message.reply_text("🔍 Mencari game...")
    
    try:
        games = await get_all_apksgi_games()
        
        # Filter game berdasarkan query
        results = []
        for game in games:
            game_id = str(game.get("id") or game.get("game_id") or game.get("ID") or game.get("ID Game") or "").strip()
            game_name = str(game.get("nama_game") or game.get("Nama Game") or "").strip().lower()
            game_category = str(game.get("category") or game.get("Category") or "").strip().lower()
            
            if (search_query.lower() in game_name or 
                search_query.lower() in game_category or 
                search_query == game_id):
                results.append(game)
        
        if not results:
            await update.message.reply_text(f"❌ Tidak ditemukan game untuk '{search_query}'")
            return
        
        # Simpan hasil pencarian ke state
        apksgi_pages_state[user.id] = {
            "games": results,
            "page": 1,
            "per_page": 20,
            "total_pages": math.ceil(len(results) / 20),
            "is_search": True,
            "search_query": search_query
        }
        
        # Format dan tampilkan hasil
        msg, total_pages = _format_apksgi_page(results, 1, 20)
        buttons = _create_apksgi_pagination_buttons(1, total_pages)
        
        await update.message.reply_text(
            f"🔍 *Hasil pencarian untuk '{search_query}':*\n\n{msg}",
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=InlineKeyboardMarkup(buttons) if buttons else None
        )
        
        log_user_activity(user.id, user.username, "APKSGI_SEARCH_SUCCESS", f"Found {len(results)} results")
        
    except Exception as e:
        log_user_activity(user.id, user.username, "APKSGI_SEARCH_ERROR", f"Error: {str(e)}")
        await update.message.reply_text("❌ Terjadi error saat mencari game.")
    
    finally:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading.message_id)
        except Exception:
            pass


# ---------- Helper normalisasi & detail game (robust ke beda field/action) ----------
def _create_apksgi_pagination_buttons(current_page: int, total_pages: int) -> List[List[InlineKeyboardButton]]:
    """Buat tombol pagination dengan angka halaman"""
    buttons = []
    
    # Tombol navigasi utama
    nav_row = []
    if current_page > 1:
        nav_row.append(InlineKeyboardButton("⬅️ Sebelumnya", callback_data=f"apksgi_nav:{current_page-1}"))
    
    # Tombol angka halaman (maksimal 5 tombol)
    page_buttons = []
    
    # Tampilkan maksimal 5 tombol halaman
    if total_pages <= 7:
        # Tampilkan semua halaman jika jumlahnya sedikit
        for page in range(1, total_pages + 1):
            if page == current_page:
                page_buttons.append(InlineKeyboardButton(f"•{page}•", callback_data=f"apksgi_nav:{page}"))
            else:
                page_buttons.append(InlineKeyboardButton(str(page), callback_data=f"apksgi_nav:{page}"))
    else:
        # Tampilkan halaman dengan ellipsis untuk jumlah halaman banyak
        if current_page > 3:
            page_buttons.append(InlineKeyboardButton("1", callback_data="apksgi_nav:1"))
            if current_page > 4:
                page_buttons.append(InlineKeyboardButton("...", callback_data=f"apksgi_nav:{current_page-3}"))
        
        start_page = max(1, current_page - 2)
        end_page = min(total_pages, current_page + 2)
        
        for page in range(start_page, end_page + 1):
            if page == current_page:
                page_buttons.append(InlineKeyboardButton(f"•{page}•", callback_data=f"apksgi_nav:{page}"))
            else:
                page_buttons.append(InlineKeyboardButton(str(page), callback_data=f"apksgi_nav:{page}"))
        
        if current_page < total_pages - 2:
            if current_page < total_pages - 3:
                page_buttons.append(InlineKeyboardButton("...", callback_data=f"apksgi_nav:{current_page+3}"))
            page_buttons.append(InlineKeyboardButton(str(total_pages), callback_data=f"apksgi_nav:{total_pages}"))
    
    if current_page < total_pages:
        nav_row.append(InlineKeyboardButton("Selanjutnya ➡️", callback_data=f"apksgi_nav:{current_page+1}"))
    
    # Tombol pencarian - PASTIKAN callback_data-nya benar
    search_button = [InlineKeyboardButton("🔍 Cari Game", callback_data="apksgi_search")]
    
    # Susun layout tombol
    if page_buttons:
        # Bagi tombol angka menjadi baris yang lebih rapi
        chunk_size = 5
        for i in range(0, len(page_buttons), chunk_size):
            buttons.append(page_buttons[i:i+chunk_size])
    
    if nav_row:
        buttons.append(nav_row)
    
    buttons.append(search_button)
    
    return buttons

def _only_digits(s: str) -> str:
    m = re.search(r"\d+", str(s) or "")
    return m.group(0) if m else ""


def save_apksgi_last_checked():
    try:
        with open(APKSGI_LAST_CHECKED_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(list(apksgi_last_checked)), f, ensure_ascii=False, indent=2)
        log_user_activity(0, "SYSTEM", "APKSGI_SAVE_LAST_CHECKED", f"Saved {len(apksgi_last_checked)} checked IDs")
    except Exception as e:
        logger.error(f"Failed to save apksgi_last_checked: {e}")
        log_user_activity(0, "SYSTEM", "APKSGI_SAVE_ERROR", f"Save error: {str(e)}")


def _normalize_apksgi_item(raw: Dict) -> Dict:
    return {
        "id": str(raw.get("id") or raw.get("game_id") or raw.get("ID") or raw.get("ID Game") or "").strip(),
        "nama_game": raw.get("nama_game") or raw.get("Nama Game") or "",
        "ukuran_game": raw.get("ukuran_game") or raw.get("Ukuran Game") or "",
        "category": raw.get("category") or raw.get("Category") or "",
        "screenshot_game": raw.get("screenshot_game") or raw.get("Screenshot Game") or raw.get("screenshot") or "",
        "link_original": raw.get("link_original") or raw.get("Link Original") or [],
        "link_iklan": raw.get("link_iklan") or raw.get("Link Iklan") or [],
        "domains": raw.get("domains") or raw.get("Domains") or []
    }


def apksgi_split_name_platform(raw_name: str) -> Tuple[str, str]:
    name = (raw_name or "").strip()

    # Deteksi platform
    platform = "APK" if re.search(r"\bAPK\b", name, re.I) else ("PC" if re.search(r"\bPC\b", name, re.I) else "")

    # Buang token platform di ekor
    name = re.sub(r"\b(APK|PC)\b\s*$", "", name, flags=re.I).strip()

    # Ambil nama dasar (hapus versi di ujung)
    base = extract_base_game_name(name)
    return base, platform or ""


def group_apksgi_by_name(items: List[Dict]) -> Dict[str, Dict]:
    log_user_activity(0, "SYSTEM", "APKSGI_GROUP_START", f"Grouping {len(items)} items by name")

    groups: Dict[str, Dict] = {}
    for r in items:
        gid  = str(r.get("id") or r.get("game_id") or r.get("ID") or r.get("ID Game") or "").strip()
        name = str(r.get("nama_game") or r.get("Nama Game") or "").strip()
        size = str(r.get("ukuran_game") or r.get("Ukuran Game") or "-").strip()
        cat  = str(r.get("category") or r.get("Category") or "").strip()
        shot = str(r.get("screenshot_game") or r.get("Screenshot Game") or r.get("screenshot") or "").strip()

        base, plat = apksgi_split_name_platform(name)
        plat = (plat or "OTHER").upper()

        g = groups.setdefault(base, {"base": base, "variants": {}})
        # dedup per platform (ambil yang pertama; list sudah di-sort desc sebelumnya)
        if plat not in g["variants"]:
            g["variants"][plat] = {"id": gid, "size": size, "cat": cat, "name": name, "shot": shot}

    log_user_activity(0, "SYSTEM", "APKSGI_GROUP_COMPLETE", f"Created {len(groups)} game groups")
    return groups

def _pick_first_url(s: Any) -> str:
    """Ambil URL pertama dari string/list/dict yang mungkin berisi url screenshot."""
    if not s:
        return ""
    if isinstance(s, (list, tuple)):
        for x in s:
            u = _pick_first_url(x)
            if u:
                return u
        return ""
    if isinstance(s, dict):
        for k in ("url", "link", "src", "image", "screenshot", "original"):
            if s.get(k) and isinstance(s[k], str) and s[k].startswith("http"):
                return s[k]
        for v in s.values():
            if isinstance(v, str) and v.startswith("http"):
                return v
        return ""
    # string
    m = re.search(r"https?://\S+", str(s))
    return m.group(0) if m else ""

def _pick_screenshot_for_group(group: Dict) -> str:
    """Prioritas screenshot: APK → PC → varian lain (kalau ada)."""
    v = group.get("variants", {})
    for key in ("APK", "PC"):
        if key in v:
            url = _pick_first_url(v[key].get("shot"))
            if url:
                return url
    # varian lain
    for meta in v.values():
        url = _pick_first_url(meta.get("shot"))
        if url:
            return url
    return ""


async def detect_new_apksgi_games() -> Dict[str, Dict]:
    """
    Kembalikan dict {id: item_normalized} hanya untuk ID yang belum pernah dicek sebelumnya.
    Satu game di sheet bisa muncul berkali-kali (mirror), jadi kita group per ID.
    """
    log_user_activity(0, "SYSTEM", "APKSGI_DETECT_NEW_START", "Starting new games detection")
    
    items = await get_all_apksgi_games()
    if not items:
        log_user_activity(0, "SYSTEM", "APKSGI_DETECT_NEW_NO_DATA", "No games data available")
        return {}

    by_id: Dict[str, Dict] = {}
    for raw in items:
        it = _normalize_apksgi_item(raw)
        gid = _only_digits(it.get("id"))
        if not gid:
            continue
        if gid not in by_id:
            by_id[gid] = it

    new_items: Dict[str, Dict] = {}
    for gid, it in by_id.items():
        if gid not in apksgi_last_checked:
            new_items[gid] = it
            apksgi_last_checked.add(gid)

    if new_items:
        save_apksgi_last_checked()
        log_user_activity(0, "SYSTEM", "APKSGI_DETECT_NEW_FOUND", f"Found {len(new_items)} new games")
    else:
        log_user_activity(0, "SYSTEM", "APKSGI_DETECT_NEW_NONE", "No new games found")

    return new_items


# helper baru: ambil versi dari nama (mis. "Shadows [v0.7] APK" -> "v0.7")
def _extract_version_from_name(name: str) -> str:
    if not name:
        return ""
    # cari kurung terakhir [ ... ] atau ( ... ) di ekor
    m = re.search(r"[\(\[]\s*([^\]\)]+?)\s*[\)\]]\s*(?:APK|PC)?\s*$", name, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()
    # fallback: token versi tanpa kurung di ekor (v1.0 / 1.0.2)
    m2 = re.search(r"(?:^|\s)(v?\d[\w\.\-]*)\s*(?:APK|PC)?\s*$", name, flags=re.IGNORECASE)
    return m2.group(1).strip() if m2 else ""



def build_apksgi_share_message(group: Dict) -> str:
    base = group["base"]
    v = group["variants"]
    apk = v.get("APK")
    pc  = v.get("PC")

    log_user_activity(0, "SYSTEM", "APKSGI_BUILD_MESSAGE", f"Building share message for: {base}")

    # Ambil versi dari nama varian (jika ada)
    apk_ver = _extract_version_from_name(apk.get("name")) if apk else ""
    pc_ver  = _extract_version_from_name(pc.get("name")) if pc else ""

    # Ambil size & category (prioritas APK lalu PC)
    apk_size = (apk and (apk.get("size") or "").strip()) or ""
    pc_size  = (pc  and (pc.get("size")  or "").strip()) or ""
    cat      = (apk and (apk.get("cat")   or "").strip()) or (pc and (pc.get("cat") or "").strip()) or "-"

    # Helper bandingkan size dengan normalisasi sederhana
    def _norm_size(s: str) -> str:
        return re.sub(r"\s+", "", (s or "-").lower())

    sizes_different = bool(apk_size and pc_size and _norm_size(apk_size) != _norm_size(pc_size))
    log_user_activity(0, "SYSTEM", "APKSGI_BUILD_MESSAGE_SIZES",
                      f"apk='{apk_size}' pc='{pc_size}' different={sizes_different}")

    lines = ["🆕 UPDATE GAME BARU ADULT 18+", ""]
    lines.append(f"🎮 Nama Game: {base}")

    # --- tampilkan versi per platform (sesuai permintaan) ---
    # hanya tampilkan jika varian ada
    if apk: lines.append(f"📱 Versi APK:  [{apk_ver or '-'}]")
    if pc:  lines.append(f"💻 Versi PC:  [{pc_ver  or '-'}]")

    # ID per platform
    if apk and apk.get("id"): lines.append(f"🔑 ID Game APK: {apk['id']}")
    if pc  and pc.get("id"):  lines.append(f"🔑 ID Game PC: {pc['id']}")

    # Varian lain (jika ada)
    for k, meta in v.items():
        if k in {"APK", "PC"}:
            continue
        if meta.get("id"):
            lines.append(f"🔑 ID Game {k}: {meta['id']}")

    # Jika ukuran APK dan PC berbeda → tampilkan keduanya
    if sizes_different:
        if apk_size:
            lines.append(f"📦 Ukuran Game APK: {apk_size}")
        if pc_size:
            lines.append(f"📦 Ukuran Game PC: {pc_size}")
    else:
        size_to_show = apk_size or pc_size or "-"
        lines.append(f"📦 Ukuran Game: {size_to_show}")

    lines += [
        f"🗂️ Category: {cat}",
        "",
        "❗GUNAKAN BOT NYA DI CHAT PRIBADI!",
        "@INDapkBot <- Gunakan di chat bot",
        "",
        "💡NOTE: Jika ingin lihat detail game termasuk Screenshotnya, silahkan ketik /downloadapksgi IDGame"
    ]
    return "\n".join(lines)



async def job_apksgi_auto_share(context: CallbackContext):
    try:
        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_START", "Starting auto share job")

        # Ambil semua item dari API
        all_items = await get_all_apksgi_games()
        if not all_items:
            log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_NO_DATA", "No games available for auto share")
            return

        # Urutkan (pakai timestamp bila ada, fallback ID desc)
        try:
            all_items.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SORTED", f"Sorted {len(all_items)} items by timestamp")
        except Exception:
            all_items.sort(key=lambda x: str(x.get("id") or x.get("game_id") or ""), reverse=True)
            log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SORTED", f"Sorted {len(all_items)} items by ID")

        # Kelompokkan jadi base name (APK/PC jadi satu grup)
        groups = group_apksgi_by_name(all_items)
        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_GROUPED", f"Created {len(groups)} groups")

        # Siapkan target(s)
        targets = (
            list(TARGET_APKSGI_GROUPID)
            if isinstance(TARGET_APKSGI_GROUPID, (list, tuple, set))
            else [TARGET_APKSGI_GROUPID]
        )

        shared_batch = 0

        for base, group in groups.items():
            # Semua ID varian dalam 1 grup (APK, PC, dll)
            variant_ids = [meta["id"] for meta in group["variants"].values() if meta.get("id")]
            if not variant_ids:
                continue

            # Lewati jika semua ID varian sudah pernah dishare
            if all(vid in apksgi_shared_ids for vid in variant_ids):
                continue

            log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_ATTEMPT", f"Attempting to share: {base}")

            caption = build_apksgi_share_message(group)
            photo_url = _pick_screenshot_for_group(group) if apksgi_img_enabled else ""

            # Kirim ke semua target; catat berapa yang sukses
            success_count = 0
            for tg in targets:
                try:
                    if apksgi_img_enabled and photo_url:
                        await context.bot.send_photo(chat_id=tg, photo=photo_url, caption=caption)
                        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SENT_PHOTO", f"Shared '{base}' as photo to chat_id={tg}")
                    else:
                        await context.bot.send_message(chat_id=tg, text=caption)
                        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SENT_TEXT", f"Shared '{base}' as text to chat_id={tg}")
                    success_count += 1
                    await asyncio.sleep(0.8)
                except Exception as e:
                    logger.error(f"Failed to send to {tg}: {e}")
                    # fallback: jika IMG=ON dan kirim foto gagal → coba teks
                    if apksgi_img_enabled and photo_url:
                        try:
                            await context.bot.send_message(chat_id=tg, text=caption)
                            log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_FALLBACK_TEXT", f"Fallback text sent for '{base}' to chat_id={tg}")
                            success_count += 1
                        except Exception as ee:
                            log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SEND_ERROR", f"Failed '{base}' to chat_id={tg} err={str(ee)}")
                    else:
                        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SEND_ERROR", f"Failed '{base}' to chat_id={tg} err={str(e)}")

            # Tandai shared hanya jika minimal terkirim ke satu target
            if success_count > 0:
                apksgi_shared_ids.update(variant_ids)
                save_apksgi_shared()

                shared_batch += 1
                log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SUCCESS",
                                  f"Group '{base}' shared to {success_count}/{len(targets)} targets (IMG={'ON' if apksgi_img_enabled else 'OFF'})")

                if shared_batch >= AUTO_SHARE_BATCH_SIZE:
                    log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_BATCH_LIMIT", f"Reached batch limit: {AUTO_SHARE_BATCH_SIZE}")
                    break

                await asyncio.sleep(AUTO_SHARE_DELAY_BETWEEN_GAMES)
            else:
                log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_SKIPPED", f"Skipped marking '{base}' as shared (no target succeeded)")

        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_COMPLETE", f"Auto share job completed, shared {shared_batch} groups")

    except Exception as e:
        logger.error(f"job_apksgi_auto_share error: {e}")
        log_user_activity(0, "SYSTEM", "APKSGI_AUTO_SHARE_FATAL", f"Fatal error: {str(e)}")





async def apksgi_get_game_by_id_any(game_id: str) -> Optional[Dict]:
    """
    Coba beberapa payload (id/game_id + nama action berbeda), lalu fallback scan dari get_all_apksgi_games().
    Return dict hasil _normalize_apksgi_item atau None.
    """
    gid = _only_digits(game_id)
    if not gid:
        log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_INVALID", f"Invalid ID: {game_id}")
        return None

    log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_START", f"Getting game by ID: {gid}")

    tries = [
        {"action": "getGameById", "id": gid},
        {"action": "getGameById", "game_id": gid},
        {"action": "getByGameId",  "game_id": gid},
        {"action": "getById",      "id": gid},
    ]
    for payload in tries:
        try:
            log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_TRY", f"Trying action: {payload['action']}")
            r = await http_post(APKSGI_API_URL, payload, 20)
            j = r.json()
            data = j.get("data")
            if j.get("status") == "success" and data:
                if isinstance(data, list):
                    data = data[0]
                item = _normalize_apksgi_item(data)
                if _only_digits(item.get("id")) == gid:
                    log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_SUCCESS", f"Found game {gid} via {payload['action']}")
                    return item
        except Exception as e:
            log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_TRY_ERROR", f"Action {payload['action']} failed: {str(e)}")
            logger.debug(f"apksgi_get_game_by_id_any try {payload} -> {e}")

    log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_FALLBACK", f"Falling back to full scan for ID: {gid}")
    all_items = await get_all_apksgi_games()
    for it in all_items:
        item = _normalize_apksgi_item(it)
        if _only_digits(item.get("id")) == gid:
            log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_FALLBACK_SUCCESS", f"Found game {gid} via full scan")
            return item
    
    log_user_activity(0, "SYSTEM", "APKSGI_GET_BY_ID_NOT_FOUND", f"Game not found: {gid}")
    return None


# ---------- Util judul domain ----------
def _domain_title(u: str) -> str:
    try:
        host = urlparse(u).netloc.lower()
    except Exception:
        host = str(u or "")
    mapping = {
        # Google Services
        "drive.google": "Google Drive",
        "docs.google": "Google Docs",
        "photos.google": "Google Photos",
        "googleusercontent": "Google Drive",
        
        # Cloud Storage & File Sharing
        "dropbox": "Dropbox",
        "mega": "MEGA",
        "pcloud": "pCloud",
        "mediafire": "MediaFire",
        "apkadmin": "APKAdmin",
        "mixdrop": "MixDrop",
        "upshare": "UpShare",
        "ranoz": "Ranoz",
        "4shared": "4Shared",
        "zippyshare": "ZippyShare",
        "send-anywhere": "Send Anywhere",
        "wetransfer": "WeTransfer",
        "filefactory": "FileFactory",
        "uploaded": "Uploaded",
        "rapidgator": "Rapidgator",
        "nitroflare": "NitroFlare",
        "1fichier": "1Fichier",
        "ifichier": "1Fichier",
        "gofile": "GoFile",
        "pixeldrain": "Pixeldrain",
        "anonfiles": "AnonFiles",
        "bayfiles": "BayFiles",
        "catbox": "CatBox",
        "litterbox.catbox": "Catbox Litterbox",
        "files.catbox": "Catbox Files",
        "mediafire.moe": "MediaFire (Moe)",
        "vikingfile": "VikingFile",
        "buzzheavier": "BuzzHeavier",
        "qiwi": "Qiwi",
        "qiwi-gg": "Qiwi.gg",
        "datanodes": "DataNodes",
        "multiup": "Multiup",
        "upload.ee": "UploadEE",
        "file.io": "File.io",
        "tmp.ninja": "tmp.ninja",
        "filebin": "Filebin",
        
        # New additions from your list
        "upload.click": "Upload.click",
        "ddownload": "DDownload",
        "filer.net": "Filer.net",
        "katfile": "KatFile",
        "onedrive.live": "OneDrive",
        "send.now": "Send.now",
        "turbobit": "Turbobit",
        "dailyuploads": "DailyUploads",
        "docdrive": "DocDrive",
        "fikper": "Fikper",
        "files.fm": "Files.fm",
        "krakenfiles": "KrakenFiles",
        "megaup": "MegaUp",
        "streamtape": "StreamTape",
        "uploadboy": "UploadBoy",
        "darkibox": "DarkiBox",
        "fireload": "FireLoad",
        "hexload": "HexLoad",
        "media.cm": "Media.cm",
        "mixdrop": "MixDrop",
        "theuser.cloud": "TheUser Cloud",
        "chomikuj": "Chomikuj",
        "dropadownload": "Dropadownload",
        "filemoon": "FileMoon",
        "indishare": "IndiShare",
        "saverflies": "SaverFlies",
        "transfert.free.fr": "Free.fr Transfer",
        "workupload": "WorkUpload",
        
        # Video Streaming & Hosting
        "youtube": "YouTube",
        "youtu.be": "YouTube",
        "vimeo": "Vimeo",
        "dailymotion": "Dailymotion",
        "streamable": "Streamable",
        "twitch": "Twitch",
        
        # Image Hosting
        "imgur": "Imgur",
        "flickr": "Flickr",
        "deviantart": "DeviantArt",
        "artstation": "ArtStation",
        "postimg.cc": "PostImages",
        "ibb.co": "ImgBB",
        "imageshack": "ImageShack",
        "prntscr": "Lightshot",
        
        # Document & Code Sharing
        "github": "GitHub",
        "gitlab": "GitLab",
        "pastebin": "Pastebin",
        "hastebin": "Hastebin",
        "justpaste.it": "JustPaste",
        "scribd": "Scribd",
        "slideshare": "SlideShare",
        "issuu": "Issuu",
        
        # Social Media
        "reddit": "Reddit",
        "discord": "Discord",
        "discordapp": "Discord",
        "telegram": "Telegram",
        "t.me": "Telegram",
        
        # Audio & Music
        "soundcloud": "SoundCloud",
        "bandcamp": "Bandcamp",
        
        # Torrent & P2P (Note: These are protocols, not domains)
        "torrent": "Torrent File",
        "magnet": "Magnet Link"
    }
    for key, title in mapping.items():
        if key in host:
            return title
    return host.split(":")[0] or "Mirror"


# ---------- /downloadapksgi ----------
async def cmd_downloadapksgi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Detail + pilihan mirror (angka) untuk APKSGI (dengan Category).
       Menyimpan message_id detail agar bisa dihapus ketika user memilih angka.
       Hanya untuk user yang sudah register.
    """
    user = update.effective_user
    log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_START", "Starting download APKSGI command")
    
    if update.effective_chat.type != "private":
        log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_NOT_PRIVATE", "Command used outside private chat")
        await update.message.reply_text("❌ Perintah ini hanya di chat pribadi\nChat bot @INDapkBot.")
        return

    # ✅ Cek registrasi
    ud = await get_user_data(str(user.id))
    if ud.get("status") != "success":
        log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_BLOCKED", "User not registered")
        await update.message.reply_text(
            "🚧 Fitur khusus pengguna terdaftar.\n"
            "Silakan daftar dulu dengan mengetik /daftar (atau /register)."
        )
        return

    args = context.args or []
    if not args:
        log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_NO_ID", "No game ID provided")
        await update.message.reply_text("❌ Format: /downloadapksgi <ID_GAME>")
        return

    game_id = args[0].strip()
    log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_REQUEST", f"Requesting download for ID: {game_id}")

    loading = await update.message.reply_text("⏳ Mengambil detail game APKSGI...")
    try:
        d = await apksgi_get_game_by_id_any(game_id)
        if not d:
            log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_NOT_FOUND", f"Game not found: {game_id}")
            await update.message.reply_text("❌ Game tidak ditemukan.")
            return

        gid = str(d.get("id") or game_id)
        name = d.get("nama_game") or "-"
        size = d.get("ukuran_game") or "-"
        cat  = d.get("category") or "-"
        shot = d.get("screenshot_game") or ""

        log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_FOUND", f"Found game: {name} (ID: {gid})")

        def _to_list(x):
            if not x: return []
            if isinstance(x, (list, tuple)): return list(x)
            return [str(x)]

        orig = _to_list(d.get("link_original") or [])
        ads  = _to_list(d.get("link_iklan") or [])

        def _extract_url(v):
            if isinstance(v, dict):
                for k in ("url", "link", "original", "link_original", "value"):
                    if v.get(k): return v.get(k)
                for val in v.values():
                    if isinstance(val, str) and val.startswith("http"): return val
            return v

        orig = [_extract_url(x) for x in orig]
        ads  = [_extract_url(x) for x in ads]

        pairs = list(zip(orig, ads))
        if not pairs:
            log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_NO_MIRRORS", f"No mirrors for game: {gid}")
            await update.message.reply_text("📭 Belum ada link mirror untuk game ini.")
            return

        titles = [_domain_title(o) for o, _ in pairs]
        opts_lines = [f"{i+1}. {t}" for i, t in enumerate(titles)]
        opts_lines.append(f"{len(pairs)+1}. Cancel")
        opts_text = "\n".join(opts_lines)

        price = PRICING.get("APKSGI_DIRECT", 2000)
        caption = (
            f"🎮 Nama Game: {name}\n"
            f"🆔 ID Game: {gid}\n"
            f"📦 Ukuran Game: {size}\n"
            f"🗂️ Category: {cat}\n\n"
            f"🔻 Link Download (pilih angka):\n{opts_text}\n\n"
            f"ℹ️ Setelah memilih, bot akan mengirim <b>link dengan iklan</b>.\n"
            f"Untuk <b>link original tanpa iklan</b> biayanya {format_price(price)} "
            f"atau <b>GRATIS</b> bagi pengguna <i>{PRICING.get('PREMIUM_STATUS','Premium')}</i>."
        )

        sent_photo = False
        detail_msg = None
        if shot:
            try:
                detail_msg = await update.message.reply_photo(shot, caption=caption, parse_mode="HTML")
                sent_photo = True
                log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_PHOTO_SENT", f"Sent photo for game: {gid}")
            except Exception as e:
                logger.warning(f"Gagal kirim foto, fallback ke link: {e}")
                log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_PHOTO_FAILED", f"Photo failed, fallback to text: {str(e)}")

        if not sent_photo:
            msg_txt = (f"🖼️ Screenshot: {shot}\n\n" if shot else "") + caption
            detail_msg = await update.message.reply_text(msg_txt, parse_mode="HTML", disable_web_page_preview=True)
            log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_TEXT_SENT", f"Sent text detail for game: {gid}")

        apksgi_download_states[user.id] = {
            "id": gid,
            "nama": name,
            "ukuran": size,
            "pairs": pairs,
            "detail_message_id": detail_msg.message_id if detail_msg else None,
            "start": datetime.utcnow().timestamp()
        }

        context.job_queue.run_once(
            job_clear_apksgi,
            when=180,
            chat_id=update.effective_chat.id,
            data={"user_id": user.id}
        )

        log_user_activity(user.id, user.username, "APKSGI_DOWNLOAD_STATE_SAVED", f"Saved download state for game: {gid}, {len(pairs)} mirrors available")
    finally:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading.message_id)
        except Exception:
            pass



# ---------- Handler angka pilihan mirror ----------
async def handle_apksgi_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user = update.effective_user
    st = apksgi_download_states.get(user.id)
    if not st:
        return False

    text = (update.message.text or "").strip()
    if not text.isdigit():
        return False

    log_user_activity(user.id, user.username, "APKSGI_NUMBER_INPUT", f"User selected: {text}")

    choice = int(text)
    total = len(st["pairs"]) + 1  # +1 untuk Cancel
    if choice < 1 or choice > total:
        log_user_activity(user.id, user.username, "APKSGI_NUMBER_INVALID", f"Invalid choice: {choice}, valid range: 1-{total}")
        await update.message.reply_text("❌ Angka tidak valid. Pilih sesuai daftar.")
        return True

    # Cancel
    if choice == total:
        log_user_activity(user.id, user.username, "APKSGI_NUMBER_CANCEL", "User cancelled download")
        detail_id = st.get("detail_message_id")
        if detail_id:
            try:
                await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=detail_id)
                log_user_activity(user.id, user.username, "APKSGI_NUMBER_CANCEL_DELETED", f"Deleted detail message: {detail_id}")
            except Exception:
                log_user_activity(user.id, user.username, "APKSGI_NUMBER_CANCEL_DELETE_FAILED", f"Failed to delete message: {detail_id}")
        apksgi_download_states.pop(user.id, None)
        apksgi_link_confirm_states.pop(user.id, None)
        await update.message.reply_text("✅ Dibatalkan.")
        return True

    idx = choice - 1
    orig_link, ad_link = st["pairs"][idx]
    dom_title = _domain_title(orig_link)
    price = PRICING.get("APKSGI_DIRECT", 2000)

    log_user_activity(user.id, user.username, "APKSGI_NUMBER_SELECTED", f"Selected mirror {choice}: {dom_title}")

    msg_html = (
        f"📢 <b>{escape(dom_title)}</b> (dengan iklan): {escape(ad_link)}\n\n"
        f"🔓 Ingin <b>link original</b> tanpa iklan?\n"
        f"💳 Biaya: <b>{escape(format_price(price))}</b> • "
        f"<i>GRATIS untuk {escape(PRICING.get('PREMIUM_STATUS','Premium'))}</i>\n"
        f"Balas <b>YA</b> untuk beli atau <b>TIDAK</b> untuk batal."
    )
    ad_msg = await update.message.reply_text(msg_html, parse_mode="HTML", disable_web_page_preview=True)
    log_user_activity(user.id, user.username, "APKSGI_NUMBER_AD_SENT", f"Sent ad link for {dom_title}")

    detail_id = st.get("detail_message_id")
    if detail_id:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=detail_id)
            log_user_activity(user.id, user.username, "APKSGI_NUMBER_DETAIL_DELETED", f"Deleted detail message: {detail_id}")
        except Exception:
            log_user_activity(user.id, user.username, "APKSGI_NUMBER_DETAIL_DELETE_FAILED", f"Failed to delete detail message: {detail_id}")

    await schedule_message_delete(context, update.effective_chat.id, ad_msg.message_id, 300)

    apksgi_link_confirm_states[user.id] = {
        "idx": idx,
        "st": st,
        "start": datetime.utcnow().timestamp()
    }

    log_user_activity(user.id, user.username, "APKSGI_NUMBER_CONFIRM_STATE", f"Set confirmation state for mirror {choice}")
    return True


# ---------- Konfirmasi beli (YA/TIDAK) ----------
async def handle_apksgi_buy_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Tangani balasan YA/TIDAK setelah menampilkan link iklan.
       Link Original juga dihapus otomatis setelah 5 menit.
    """
    user = update.effective_user
    stc = apksgi_link_confirm_states.get(user.id)
    if not stc:
        return False

    txt = (update.message.text or "").strip().lower()
    if txt not in {"ya", "y", "yes", "iya", "tidak", "t", "no", "gak"}:
        return False

    log_user_activity(user.id, user.username, "APKSGI_CONFIRM_INPUT", f"User confirmation: {txt}")

    if txt in {"tidak", "t", "no", "gak"}:
        log_user_activity(user.id, user.username, "APKSGI_CONFIRM_DECLINE", "User declined original link purchase")
        apksgi_link_confirm_states.pop(user.id, None)
        await update.message.reply_text("❌ Dibatalkan.")
        return True

    idx = stc["idx"]
    st = stc["st"]
    orig_link, _ad = st["pairs"][idx]
    price = PRICING.get("APKSGI_DIRECT", 2000)
    game_name = st.get("nama", "Unknown")

    log_user_activity(user.id, user.username, "APKSGI_CONFIRM_ACCEPT", f"User wants original link for: {game_name}")

    ud = await get_user_data(str(user.id))
    if ud.get("status") != "success":
        log_user_activity(user.id, user.username, "APKSGI_CONFIRM_USER_ERROR", "Failed to get user data")
        await update.message.reply_text("❌ Gagal memverifikasi status user.")
        return True

    data = ud["data"]
    user_status = str(data.get("status", "")).lower()
    premium_status = str(PRICING.get("PREMIUM_STATUS", "Premium")).lower()

    if user_status == premium_status:
        log_user_activity(user.id, user.username, "APKSGI_CONFIRM_PREMIUM", f"Premium user getting free access to: {game_name}")
        orig_msg = await update.message.reply_text(
            f"✨ <b>PREMIUM</b> — Akses gratis.\n🔗 <b>Link Original:</b> {escape(orig_link)}",
            parse_mode="HTML",
            disable_web_page_preview=True,
        )
        await schedule_message_delete(context, update.effective_chat.id, orig_msg.message_id, 300)
        apksgi_link_confirm_states.pop(user.id, None)
        apksgi_download_states.pop(user.id, None)
        return True

    cur = int(data.get("saldo", 0))
    if cur < price:
        log_user_activity(user.id, user.username, "APKSGI_CONFIRM_INSUFFICIENT", f"Insufficient balance: need={price}, have={cur}")
        await update.message.reply_text(
            f"❌ Saldo tidak cukup.\nButuh {format_price(price)}, saldo Anda {format_price(cur)}.\n"
            f"Ketik /topup <jumlah> atau berlangganan /belipremium.",
            parse_mode="Markdown",
        )
        return True

    new_saldo = max(0, cur - price)
    log_user_activity(user.id, user.username, "APKSGI_CONFIRM_PAYMENT_ATTEMPT", f"Attempting payment: {price}, new balance: {new_saldo}")
    
    res = await update_user_saldo_set(str(user.id), new_saldo)
    if res.get("status") == "success":
        log_user_activity(user.id, user.username, "APKSGI_CONFIRM_PAYMENT_SUCCESS", f"Payment successful for {game_name}, remaining balance: {new_saldo}")
        ok_msg = await update.message.reply_text(
            f"✅ <b>Pembelian berhasil</b>\n💵 Sisa saldo: <b>{escape(format_price(new_saldo))}</b>\n"
            f"🔗 <b>Link Original:</b> {escape(orig_link)}",
            parse_mode="HTML",
            disable_web_page_preview=True,
        )
        await schedule_message_delete(context, update.effective_chat.id, ok_msg.message_id, 300)
    else:
        log_user_activity(user.id, user.username, "APKSGI_CONFIRM_PAYMENT_FAILED", f"Payment failed: {str(res)}")
        await update.message.reply_text("❌ Gagal memproses pembayaran.", parse_mode="Markdown")

    apksgi_link_confirm_states.pop(user.id, None)
    apksgi_download_states.pop(user.id, None)
    return True


# ---------- Auto clear ----------
async def job_clear_apksgi(context: CallbackContext):
    """Hapus state /downloadapksgi setelah timeout."""
    uid = (context.job.data or {}).get("user_id")
    log_user_activity(uid or 0, "SYSTEM", "APKSGI_SESSION_TIMEOUT", f"Clearing APKSGI session for user: {uid}")
    
    apksgi_download_states.pop(uid, None)
    apksgi_link_confirm_states.pop(uid, None)
    
    try:
        await context.bot.send_message(
            chat_id=context.job.chat_id,
            text="⏰ Sesi APKSGI berakhir. Jalankan /downloadapksgi lagi."
        )
        log_user_activity(uid or 0, "SYSTEM", "APKSGI_SESSION_TIMEOUT_NOTIFIED", "Sent timeout notification")
    except Exception as e:
        log_user_activity(uid or 0, "SYSTEM", "APKSGI_SESSION_TIMEOUT_NOTIFY_FAILED", f"Failed to send timeout notification: {str(e)}")


def save_apksgi_shared():
    try:
        with open(SHARED_APKSGI_FILE, "w", encoding="utf-8") as f:
            json.dump(sorted(list(apksgi_shared_ids)), f, ensure_ascii=False, indent=2)
        log_user_activity(0, "SYSTEM", "APKSGI_SAVE_SHARED", f"Saved {len(apksgi_shared_ids)} shared APKSGI IDs")
    except Exception as e:
        logger.error(f"Failed to save shared APKSGI games: {e}")
        log_user_activity(0, "SYSTEM", "APKSGI_SAVE_SHARED_ERROR", f"Failed to save shared IDs: {str(e)}")


# Load initial data with logging
try:
    with open(APKSGI_LAST_CHECKED_FILE, "r", encoding="utf-8") as f:
        apksgi_last_checked: Set[str] = set(json.load(f))
    log_user_activity(0, "SYSTEM", "APKSGI_LOAD_LAST_CHECKED", f"Loaded {len(apksgi_last_checked)} last checked IDs")
except Exception as e:
    apksgi_last_checked: Set[str] = set()
    log_user_activity(0, "SYSTEM", "APKSGI_LOAD_LAST_CHECKED_FAILED", f"Failed to load last checked, starting fresh: {str(e)}")

async def job_clear_apksgi_search_mode(context: CallbackContext):
    """Hapus mode pencarian setelah timeout"""
    try:
        user_data = context.job.data or {}
        user_id = user_data.get("user_id")
        chat_id = context.job.chat_id
        
        # Get user_data from application context
        application = context.application
        if hasattr(application, 'user_data'):
            user_context = application.user_data.get(user_id, {})
        else:
            # Fallback: use context.user_data if available
            user_context = getattr(context, 'user_data', {})
        
        if user_context.get("apksgi_search_mode"):
            user_context["apksgi_search_mode"] = False
            logger.info(f"Cleared APKSGI search mode for user {user_id} due to timeout")
            
            try:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text="⏰ Mode pencarian berakhir. Gunakan /apksgi lagi untuk mencari game."
                )
            except Exception as e:
                logger.error(f"Failed to send timeout message: {e}")
                
    except Exception as e:
        logger.error(f"Error clearing search mode: {e}")
# APKSGI ADMIN COMMANDS (Optional - for monitoring)
# ============================================

async def cmd_apksgi_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin command to check APKSGI statistics"""
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "APKSGI_STATS_UNAUTHORIZED", "Non-admin tried to access stats")
        await update.message.reply_text("❌ Akses ditolak.")
        return
    
    log_user_activity(user.id, user.username, "APKSGI_STATS_REQUEST", "Admin requesting APKSGI stats")
    
    loading = await update.message.reply_text("⏳ Mengambil statistik APKSGI...")
    
    try:
        all_games = await get_all_apksgi_games()
        total_games = len(all_games)
        
        # Count by category
        categories = {}
        for game in all_games:
            cat = str(game.get("category") or game.get("Category") or "Unknown").strip()
            categories[cat] = categories.get(cat, 0) + 1
        
        # Count by platform
        platforms = {}
        for game in all_games:
            name = str(game.get("nama_game") or game.get("Nama Game") or "").strip()
            _, plat = apksgi_split_name_platform(name)
            plat = plat or "OTHER"
            platforms[plat] = platforms.get(plat, 0) + 1
        
        stats_msg = f"📊 *STATISTIK APKSGI*\n\n"
        stats_msg += f"🎮 Total Games: {total_games}\n"
        stats_msg += f"✅ Shared Games: {len(apksgi_shared_ids)}\n"
        stats_msg += f"👀 Checked Games: {len(apksgi_last_checked)}\n\n"
        
        stats_msg += "*📂 By Category:*\n"
        for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True)[:10]:
            stats_msg += f"• {cat}: {count}\n"
        
        stats_msg += f"\n*🖥️ By Platform:*\n"
        for plat, count in sorted(platforms.items(), key=lambda x: x[1], reverse=True):
            stats_msg += f"• {plat}: {count}\n"
        
        await update.message.reply_text(stats_msg, parse_mode="Markdown")
        log_user_activity(user.id, user.username, "APKSGI_STATS_SUCCESS", f"Stats sent - Total: {total_games}, Shared: {len(apksgi_shared_ids)}")
        
    except Exception as e:
        log_user_activity(user.id, user.username, "APKSGI_STATS_ERROR", f"Error getting stats: {str(e)}")
        await update.message.reply_text("❌ Gagal mengambil statistik.")
    finally:
        try:
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=loading.message_id)
        except Exception:
            pass


async def cmd_apksgi_reset_shared(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin command to reset shared APKSGI games list"""
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "APKSGI_RESET_UNAUTHORIZED", "Non-admin tried to reset shared")
        await update.message.reply_text("❌ Akses ditolak.")
        return
    
    log_user_activity(user.id, user.username, "APKSGI_RESET_REQUEST", f"Admin requesting reset of {len(apksgi_shared_ids)} shared games")
    
    old_count = len(apksgi_shared_ids)
    apksgi_shared_ids.clear()
    save_apksgi_shared()
    
    await update.message.reply_text(f"✅ Reset berhasil! {old_count} game dihapus dari daftar shared.")
    log_user_activity(user.id, user.username, "APKSGI_RESET_SUCCESS", f"Reset {old_count} shared games")


async def cmd_apksgi_reset_checked(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin command to reset last checked APKSGI games list"""
    user = update.effective_user
    if not is_admin(user.id):
        log_user_activity(user.id, user.username, "APKSGI_RESET_CHECKED_UNAUTHORIZED", "Non-admin tried to reset checked")
        await update.message.reply_text("❌ Akses ditolak.")
        return
    
    log_user_activity(user.id, user.username, "APKSGI_RESET_CHECKED_REQUEST", f"Admin requesting reset of {len(apksgi_last_checked)} checked games")
    
    old_count = len(apksgi_last_checked)
    apksgi_last_checked.clear()
    save_apksgi_last_checked()
    
    await update.message.reply_text(f"✅ Reset berhasil! {old_count} game dihapus dari daftar checked.")
    log_user_activity(user.id, user.username, "APKSGI_RESET_CHECKED_SUCCESS", f"Reset {old_count} checked games")

async def cmd_img(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin only: /img on | /img off  → kontrol screenshot pada auto share APKSGI."""
    user = update.effective_user
    if not is_admin(user.id):
        await update.message.reply_text("❌ Akses ditolak.")
        return

    arg = (context.args[0].lower() if context.args else "").strip()
    global apksgi_img_enabled

    if arg == "on":
        apksgi_img_enabled = True
        save_apksgi_img_state()
        await update.message.reply_text("🖼️ IMG: *ON* — Auto share APKSGI akan menyertakan screenshot (jika ada).", parse_mode="Markdown")
    elif arg == "off":
        apksgi_img_enabled = False
        save_apksgi_img_state()
        await update.message.reply_text("🖼️ IMG: *OFF* — Auto share APKSGI akan dikirim tanpa screenshot.", parse_mode="Markdown")
    else:
        status = "ON" if apksgi_img_enabled else "OFF"
        await update.message.reply_text(f"ℹ️ Status IMG saat ini: *{status}*\nGunakan: `/img on` atau `/img off`.", parse_mode="Markdown")

def clear_apksgi_search_mode(context: CallbackContext, user_id: int):
    """Hapus mode pencarian setelah timeout"""
    try:
        # Dapatkan user_data dari context
        if hasattr(context, 'user_data') and user_id in context.user_data:
            context.user_data[user_id]["apksgi_search_mode"] = False
        logger.info(f"Cleared APKSGI search mode for user {user_id} due to timeout")
    except Exception as e:
        logger.error(f"Error clearing search mode: {e}")
# ============================================
# ROUTER FOR TEXT (order matters)
# ============================================
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Track seen groups for broadcast target=2
    if update.effective_chat.type in {"group", "supergroup"}:
        seen_groups.add(update.effective_chat.id)

    # Handler download choice number HARUS DULUAN
    if await handle_download_number(update, context): return
    
    # Baru kemudian handler APKSGI
    if await handle_apksgi_search(update, context): return
    if await handle_apksgi_number(update, context): return
    if await handle_apksgi_buy_confirmation(update, context): return

    # Handler lainnya...
    # Registration name
    if await handle_registration_text(update, context): return
    # Admin quick reply approve/reject topup
    if await handle_admin_approval_text(update, context): return
    # Key/Link confirm
    if await handle_key_link_confirmation(update, context): return
    # Premium steps
    if await handle_premium_number_or_confirm(update, context): return
    # Requestgame steps
    if await handle_requestgame_text(update, context): return
    # Broadcast steps
    if await handle_bc_text(update, context): return
    # Reqdone steps
    if await handle_addsoon_text(update, context): return
    if await handle_donesoon_text(update, context): return
    if await handle_deletesoon_text(update, context): return
    # Reqdone details steps
    if await handle_reqdone_details(update, context): return
    if await handle_apksgi_search_mode(update, context): return

    # Otherwise ignore or prompt help
    if update.message and update.message.text and update.message.text.startswith("/"):
        return
    # No-op on random text
# ============================================
# MAIN
# ============================================
def main():
    app = Application.builder().token(TOKEN).build()

    # Record start time
    app.bot_data["start_time"] = datetime.utcnow()

    # Commands
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("profile", cmd_profile))
    app.add_handler(CommandHandler("saldo", cmd_saldo))
    app.add_handler(CommandHandler("daftar", cmd_register))
    app.add_handler(CommandHandler("register", cmd_register))

    # Topup
    app.add_handler(CommandHandler("topup", cmd_topup))
    app.add_handler(CommandHandler("cektopup", cmd_cektopup))
    app.add_handler(CommandHandler("riwayattopup", cmd_riwayat_topup))
    app.add_handler(CommandHandler("listtopup", cmd_listtopup))
    app.add_handler(CommandHandler("approve", cmd_approve))
    app.add_handler(CommandHandler("reject", cmd_reject))

    # Get key / download
    app.add_handler(CommandHandler("getkey", cmd_getkey))
    app.add_handler(CommandHandler("download", cmd_download))

    # Premium
    app.add_handler(CommandHandler("belipremium", cmd_belipremium))
    app.add_handler(CommandHandler("premium", cmd_belipremium))
    app.add_handler(CommandHandler("upgrade", cmd_belipremium))

    # Games
    app.add_handler(CommandHandler("switch", cmd_switch))
    app.add_handler(CommandHandler("psvita", cmd_psvita))
    app.add_handler(CommandHandler("ps2", cmd_ps2))
    app.add_handler(CommandHandler("psp", cmd_psp))
    app.add_handler(CommandHandler("wii", cmd_wii))
    app.add_handler(CommandHandler("android", cmd_android))
    app.add_handler(CommandHandler("cari", cmd_cari))
    app.add_handler(CommandHandler("sharegame", cmd_sharegame))
    app.add_handler(CommandHandler("terbaru", cmd_terbaru))

    # Request Game
    app.add_handler(CommandHandler("requestgame", cmd_requestgame))
    app.add_handler(CallbackQueryHandler(handle_platform_selection, pattern="^platform_"))
    app.add_handler(CommandHandler("listreq", cmd_listreq))
    app.add_handler(CommandHandler("cekrequest", cmd_cekrequest))
    app.add_handler(CommandHandler("reqsaya", cmd_riwayatrequest))
    app.add_handler(CommandHandler("riwayatrequest", cmd_riwayatrequest))
    app.add_handler(CommandHandler("reqdone", cmd_reqdone))
    app.add_handler(CommandHandler("listpendingreq", cmd_listpendingreq))
    app.add_handler(CallbackQueryHandler(handle_pending_requests_nav, pattern="^pending_req_"))

    # Juga tambahkan job untuk cleanup state pagination (opsional)
    app.job_queue.run_repeating(cleanup_pagination_states, interval=3600, first=3600) 


    # Broadcast & schedule & group
    app.add_handler(CommandHandler("bc", cmd_bc))
    app.add_handler(CommandHandler("broadcast", cmd_bc))
    app.add_handler(CommandHandler("enableschedule", cmd_enableschedule))
    app.add_handler(CommandHandler("disableschedule", cmd_disableschedule))
    app.add_handler(CommandHandler("schedulestatus", cmd_schedulestatus))
    app.add_handler(CommandHandler("groupinfo", cmd_groupinfo))
    app.add_handler(CallbackQueryHandler(handle_game_navigation, pattern="^game_nav:"))

    # AUTO SHARE COMMANDS
    app.add_handler(CommandHandler("autoshare", cmd_autoshare_status))
    app.add_handler(CommandHandler("autoshare_status", cmd_autoshare_status))
    app.add_handler(CommandHandler("autoshare_on", cmd_autoshare_on))
    app.add_handler(CommandHandler("autoshare_off", cmd_autoshare_off))
    app.add_handler(CommandHandler("autoshare_reset", cmd_autoshare_reset))
    app.add_handler(CommandHandler("autoshare_test", cmd_autoshare_test))
    app.add_handler(CommandHandler("autoshare_force", cmd_autoshare_force))

    # Proof (photo/document) and text router
    app.add_handler(MessageHandler((filters.PHOTO | (filters.Document.IMAGE)), handle_topup_proof))

    # ADD SOON FITUR
    app.add_handler(CommandHandler("addsoon", cmd_addsoon))
    app.add_handler(CommandHandler("donesoon", cmd_donesoon))
    app.add_handler(CommandHandler("deletesoon", cmd_deletesoon))
    app.add_error_handler(on_error)


    # APKsgi
    app.add_handler(CommandHandler("apksgi", cmd_apksgi))
    app.add_handler(CallbackQueryHandler(handle_apksgi_nav, pattern="^apksgi_"))
    app.add_handler(CommandHandler("downloadapksgi", cmd_downloadapksgi))

    #app.add_handler(MessageHandler(filters.Regex(r"^\d+$"), handle_apksgi_number))
    app.add_handler(CommandHandler("apksgistats", cmd_apksgi_stats))
    app.add_handler(CommandHandler("apksgi_reset_shared", cmd_apksgi_reset_shared))
    app.add_handler(CommandHandler("apksgi_reset_checked", cmd_apksgi_reset_checked))
    app.add_handler(CommandHandler("img", cmd_img))
    app.add_handler(MessageHandler(filters.Regex(r"^(ya|y|yes|iya|tidak|t|no|gak)$"), handle_apksgi_buy_confirmation))
    app.add_handler(CommandHandler("cari_apksgi", cmd_cari_apksgi))





    # Jobs
    app.job_queue.run_repeating(job_auto_message, interval=AUTO_MESSAGE_INTERVAL, first=30)
    app.job_queue.run_repeating(job_cleanup_expired_states, interval=300, first=300)
    # AUTO SHARE JOB - Tambahkan ini
    app.job_queue.run_repeating(
        job_auto_share_games, 
        interval=AUTO_SHARE_CHECK_INTERVAL, 
        first=60  # Start setelah 1 menit
    )
    app.job_queue.run_repeating(
        job_apksgi_auto_share,
        interval=AUTO_SHARE_CHECK_INTERVAL,   # sama interval dengan yang lain
        first=90                              # mulai sedikit setelah bot hidup
    )


    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    # Run
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
