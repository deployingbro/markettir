import asyncio
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Optional

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode, ChatMemberStatus, ChatType
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    BotCommand
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

# ============================================================
# AYARLAR
# ============================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "9187528971:AAFdLe8MEesF6Vt9ihrgQO3d0YWSSqzRxxw")
OWNER_ID = int(os.getenv("OWNER_ID", "8913966694"))
DATA_FILE = os.getenv("DATA_FILE", "market_data.json")

# ============================================================
# PREMIUM EMOJİ HARİTASI
# ============================================================
PE = {
    "6098337704682984714": "6098337704682984714", "🛑": "6325507973896472524",
    "👋": "6026306335715365949", "🤕": "6325636152900453913",
    "❤": "5287446418909328171", "💙": "5285528007342058142",
    "💚": "5287724290408477329", "💛": "5287501467505161665",
    "💜": "5287590605256418477", "🧡": "5287614480979618146",
    "🖤": "5287447767529055897", "🤍": "5287767360340519834",
    "🤎": "5285242409196741959", "💕": "5284987172175246592",
    "💖": "5287448931465194557", "💗": "5287503091002794719",
    "💘": "5287249000737564644", "💔": "5285051678289063571",
    "💓": "5285273758163038115", "💎": "5042050649248760772",
    "⭐": "4981032847738406684", "🦋": "5287474383441390368",
    "☹": "5287450700991720181", "🍬": "5287389347383897591",
    "✅": "5039793437776282663", "❌": "6224185666704511761",
    "🔥": "6221958163520819301", "⚡": "5042334757040423886",
    "💳": "6192895915125116350", "💠": "6192532968913767492",
    "📝": "5444860552310457690", "🌐": "6217776222584179897",
    "📊": "5042290883949495533", "📦": "5854908544712707500",
    "📋": "5042050649248760772", "⏳": "5319190934510904031",
    "🚀": "6231283430873635587", "💡": "5301275719681190738",
    "📈": "6244492465353529537", "🔢": "6235257207630338543",
    "🔌": "5364052602357044385", "🆓": "6203750195130274981",
    "👑": "5039727497143387500", "🔍": "6206139863394162614",
    "⏱": "5303243514782443814", "💥": "6120742083754988398",
    "🆔": "6035239240625820254", "👤": "6102856637343600044",
    "📅": "6213192311363342410", "🔄": "5041837837914211014",
    "🏦": "5303159080020372094", "🥰": "6120953460570460166",
    "😱": "6120511091823874486", "🔷": "6150159998392472064",
    "🔑": "5454386656628991407", "📆": "5454074580010295588",
    "👥": "5372926953978341366", "🥕": "5116599934203724812",
    "🌳": "5305346287820895195", "🦉": "5123344136665039833",
    "🍑": "5258121851091043775", "💪": "6269240200057065969",
    "🌝": "5404494035891023578", "📁": "6147910582285639579",
    "ℹ": "5861792677208528033", "💀": "6122735807573789902",
    "📢": "5780405967527089720", "💰": "5039789890133296083",
    "🔘": "5219901967916084166", "🔗": "5042101437237036298",
    "👇": "6147439566107186310", "📌": "6147915796375935782",
    "💸": "6086742169157114816", "🎉": "5039529134078821602",
    "🎁": "5039823300683891773", "🚫": "5039671744172917707",
    "🛒": "6188026942629874549", "🔧": "4904936030232117798",
    "⛔": "5954107450138304985", "🥲": "6120844364106174811",
    "☠": "6120897827859075223", "📸": "6231107453178611892",
    "💬": "5447510826304959724", "😺": "5118590136149345664",
    "🌍": "5303440357428586778", "🔹": "6120653847946858913",
    "📹": "6294056533978256325", "📡": "5256134032852278918",
    "📍": "6235576525563895420", "🔐": "5350619413533958825",
    "🎯": "5350460637182993292", "🤖": "5355051922862653659",
    "🤵": "5445174334031166029", "⏸": "5258113901106580375",
    "▶": "6217462750101113987", "✉": "5444860552310457690",
    "🛰": "5447602197439218445", "🩺": "5444931419270839381",
    "🎚": "6122690796316529045", "📐": "5444931419270839381",
    "🏓": "5219943216781995020", "🔎": "5429571366384842791",
    "📭": "5444860552310457690", "📩": "5444860552310457690",
    "🔻": "6255738287462288807", "🏛": "5303159080020372094",
    "🏪": "5208573502046610594", "📖": "5444860552310457690",
    "🗂": "5447408120752013199", "🔁": "5454245266305604993",
    "🧭": "6233326134499477163", "🤬": "6122742804075515400",
    "🏏": "6120922936237887899", "🖐": "6120878569225719661",
    "😜": "6120564207684424205", "🥵": "6120823267226817240",
    "🏵": "6120660174433685452", "❔": "6123195798571192930",
    "🎂": "6120941035230072875", "🙋": "6217705961214185208",
    "💌": "6217662152547766453", "😋": "6217417515505553046",
    "😓": "6215201222186504195", "🤨": "6217585788029243171",
    "🌺": "6150216099255292006", "👛": "6152025410063306888",
    "©": "6149833649597453201", "☕": "6089065106514123273",
    "😢": "6296341890371422476", "😄": "6217259795716509492",
    "🗺": "6233101473350158283", "😊": "6217610733199299120",
    "😃": "6120586382600572861", "🔺": "6255793039705377676",
    "➕": "6120625823285251747", "✖": "6232982631605077725",
    "😀": "6298599647304746497", "🤠": "6298540449770506365",
    "🧐": "6122821423451869694", "👩‍🚒": "6298452746538321740",
    "🇮🇳": "6186109523200053022", "😑": "6104827683735078900",
    "😆": "6120822472657867538", "🕺": "6105135237753210602",
    "🫶": "6298454498884978957", "💫": "6255705323588290387",
    "😘": "6298321174510175872", "🍄": "6102848541330249485",
    "🧧": "6188124296653573591", "😉": "6122949727009902469",
    "🎟": "6190651597144461028", "💴": "6192643001680923894",
    "➿": "6192757110372044507", "🍼": "6122730271360946438",
    "😅": "6120952356763865136", "🚩": "6122772353450513089",
    "🤪": "6123154893302664652", "🤣": "6120503378062610525",
    "👹": "6120912366323372060", "😕": "6217489679546061357",
    "🫣": "6217448456449953075", "🥸": "6120403485713240823",
    "⛈": "6122784297754562671", "🔡": "6120918546781311412",
    "🐈‍⬛": "6122849095926157453", "👺": "6120915480174661950",
    "💊": "6120420098646741263", "🤟": "6122706550256570631",
    "🤯": "6120428916214600679", "😩": "6120457606596138064",
    "😐": "6120900718372066162", "📱": "6122883069117469256",
    "🥺": "6217351025116844106", "🙁": "6123077085675130174",
    "😠": "6120624852622642650", "🔸": "6120950917949820631",
    "✌": "6120576998097031526", "🔒": "5355051922862653659",
    "😮": "6217333213887467674", "🕷": "6271789847262794913",
    "🃏": "6269504804402238187", "🥇": "6269283970068779695",
    "🥈": "6269089377985500798", "🥉": "6269425154233734007",
    "👎": "6271521295842677109", "🆗": "6271322417382037300",
    "⬅": "6123107313654960925", "⬆": "6296484719508852786",
    "⬇": "6120575357419524440", "🤝": "6122854391620832944",
    "🗝": "6271515214168986339", "🎛": "6271285755541197273",
    "🗑": "6269406359456846873", "💍": "6102555792064386359",
    "🔛": "6271412787788910796", "☑": "6104973532234516855",
    "🪙": "6294131764625413083", "🎄": "6294224574573712379",
    "🏆": "6296443771290653086", "👌": "6296466637696537883",
    "📧": "6296223684281504620", "📲": "6296511099197984944",
    "👾": "6294024630961184230", "💣": "6296470906894029416",
    "👈": "6293831782634624024", "😡": "6123030506754805624",
    "🥹": "6298817866003122559", "😍": "6086978121775456234",
    "😚": "6298298582982199311", "😥": "6298333093044422573",
    "👽": "6298566954013689358", "🌚": "6123069097035959979",
    "😔": "6123205406413033871", "👁": "6220029508456548253",
    "🐺": "6220014823963363136", "🐱": "6222091698349017452",
    "🐹": "6219810752887262728", "🐋": "6219882697884436514",
    "😴": "6217653060102001095", "😇": "6298292943690139437",
    "😭": "6122950087787155667", "🔵": "6256052494384760637",
    "🟣": "5415990168693776118", "🩷": "6123125485661591081",
    "🔴": "5042042652019655612", "🟡": "6152099532608901223",
    "⚪": "5415586905624420894", "⚫": "5418186099572874916",
    "🔂": "5415764425212698514", "🇺🇿": "5451985980363906293",
    "👩‍🚀": "5429092129638980960", "👨‍💼": "5429546348200337444",
    "🏖": "5429254496582639310", "☺": "6298394017155516458",
    "👨‍💻": "5444965061749644170", "⚜": "6215194556397260680",
    "🤩": "6091119969192384900", "📷": "6269159312937981739",
    "🕊": "6120794284787502425", "📞": "5453965363286925977",
    "☀": "5274141151392179118", "❓": "6206306186002698906",
    "🎥": "5260291556899831755", "💦": "5260713314098362314",
    "🚨": "5260750418320836046", "🆕": "6271315261966520732",
    "😈": "6120806499674492772", "💞": "5260276176621943377",
    "🩵": "5321167461280662157", "🎤": "5321004106494526877",
    "❎": "6269355257935958587", "👀": "6120886321641689477",
    "🙂": "6296400014163838663", "🛍": "6269085044363498231",
    "❗": "6217519860281249464", "‼": "6269325223229658407",
    "⁉": "6269083884722328380", "🔽": "6293928470938390953",
    "🔼": "6269197658405999856", "💵": "6192940535540354545",
    "🫦": "6269230643754832867", "🤫": "6269420172071670681",
    "🆒": "6170120369274358018", "🔔": "6293903989624804646",
    "💯": "6296586935435530452", "🔜": "6271373175305540829",
    "🍽": "6244501154072368012", "📣": "6217507701228834325",
    "🌛": "6244609189679731707", "🔝": "6271295273188726314",
    "🪶": "6242011198322119983", "🎩": "6240088109535467051",
    "❣": "6192825207078523687", "🔤": "6151958460113096778",
    "🔮": "6235361334817464637", "🕯": "6237680784661027514",
    "🇯🇴": "6237930648678440568", "🥃": "6120464813551260125",
    "⌚": "6237951208686886271", "🍭": "6237581029750610380",
    "🏡": "6239846277106898871", "🥚": "6237800150392119554",
    "🐍": "5765002595600963236", "🎇": "6239785052348095215",
    "🍏": "5350556204500263431", "🍎": "6271264890590073815",
    "💤": "5350404510550335262", "🏃‍♂": "5350710934992069206",
    "🌙": "5350494198057412369", "✈": "6120795006342009113",
    "🖼": "6269412303691585040", "⚙": "5039808285478224750",
    "✨": "6296199546565301986", "🏠": "6287333711864143316",
    "💻": "5350374755016909685", "🔇": "6296594765160910408",
    "🛌": "6269549532191682156", "🎮": "5319120041780726017",
    "😂": "6086977211242388100", "✍": "5350337715218949216",
    "🛡": "5197288647275071607", "🪫": "5370688996844249600",
    "🔋": "6269442699175139309", "💧": "5371058888017715839",
    "🌀": "6269225129016824906", "♾": "6120721519451574392",
    "🧠": "6120687391641440754", "🤔": "6122759597397643017",
    "❄": "5370862723976405092", "🟠": "5415911411878469764",
    "😎": "6217686187184754146", "🌟": "6086967775199238536",
    "😁": "6122648555313171965", "❤‍🔥": "6271496672795168606",
    "👍": "6122785564769915622", "😬": "6215060802525729284",
    "✔": "6217721388736712699", "🗓": "5274055917766202507",
    "🤑": "6149924939127329092", "🦁": "6237585380552480043",
    "➡": "6120393512799178325", "↪": "6235234890980269200",
    "☄": "6123040393769521180", "😒": "6120706182123360381",
    "🐬": "6237490543379619005", "🦖": "6235524376070984680",
    "👼": "6235332768989976110", "⏩": "6235307467337635626",
    "🤡": "6235447586350699315", "👻": "6120459079769919827",
    "🚦": "6235553568963696976", "🚬": "6120680030067495201",
    "👏": "6235289248086365655", "🔲": "6235285623133968567",
    "🟦": "6235439400143034173", "🟢": "5192812028632274956",
    "🐦": "5431900484199783449", "🟥": "6269407523392983630",
    "😶": "6235251284870435787", "🗿": "6122681197064623018",
    "🍂": "6120916334873153887", "🥂": "6235275083284223858",
    "🌕": "6237718408574539239", "🍾": "6235635353730946325",
    "📉": "6269516224720278809", "🌹": "6102617459204822706",
    "🔫": "6120482173809070536", "👆": "6161166474858730868",
    "🙏": "6120432682900918474", "🥳": "6217410570543435341",
    "🕐": "5814212947899059780", "🌎": "5224450179368767019",
    "📤": "5445355530111437729", "📄": "6224161941305169199",
    "📥": "5433811242135331842", "📛": "5370695190187105084",
    "🌿": "5397610882647741167", "🎨": "5431456208487716895",
    "➖": "6120625823285251747", "🔙": "6123107313654960925",
}

def pe(emoji: str) -> str:
    eid = PE.get(emoji)
    if eid:
        return f'<tg-emoji emoji-id="{eid}">{emoji}</tg-emoji>'
    return emoji

# ============================================================
# RENKLİ BUTON YARDIMCISI (Bot API 9.4+)
# ============================================================
def rbtn(text: str, data: str = None, style: str = None,
         url: str = None, icon: str = None) -> InlineKeyboardButton:
    kwargs = {"text": text}
    if style:
        kwargs["style"] = style
    if icon and PE.get(icon):
        kwargs["icon_custom_emoji_id"] = PE[icon]
    if url:
        kwargs["url"] = url
    else:
        kwargs["callback_data"] = data
    return InlineKeyboardButton(**kwargs)

# ============================================================
# VERİ YÖNETİMİ
# ============================================================
def default_data() -> dict:
    return {
        "users": {},
        "products": [],
        "channels": [],
        "support_tickets": [],
        "orders": [],
        "ref_map": {},
        "pending_refs": {},
        "promo_codes": {},
        "maintenance": False,
    }

def load_data() -> dict:
    try:
        os.makedirs(os.path.dirname(DATA_FILE) or ".", exist_ok=True)
    except Exception:
        pass
    if not os.path.exists(DATA_FILE):
        return default_data()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        base = default_data()
        for k in base:
            if k not in d:
                d[k] = base[k]
        return d
    except Exception:
        return default_data()

def save_data():
    try:
        os.makedirs(os.path.dirname(DATA_FILE) or ".", exist_ok=True)
    except Exception:
        pass
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(DATA, f, ensure_ascii=False, indent=2)

DATA = load_data()

# ============================================================
# BOT
# ============================================================
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

# ============================================================
# FSM
# ============================================================
class AdminStates(StatesGroup):
    add_product = State()
    add_channel = State()
    ban_user = State()
    unban_user = State()
    add_points = State()
    remove_points = State()
    create_promo_name = State()
    create_promo_amount = State()
    update_stock = State()
    broadcast = State()

class UserStates(StatesGroup):
    support = State()
    promo_code = State()

# ============================================================
# YARDIMCILAR
# ============================================================
def is_owner(uid: int) -> bool:
    return uid == OWNER_ID

def is_banned(uid: int) -> bool:
    u = DATA["users"].get(str(uid))
    return bool(u and u.get("banned"))

def is_maintenance() -> bool:
    return bool(DATA.get("maintenance", False))

def pick_greeting() -> str:
    hour = datetime.now().hour
    if 5 <= hour < 12:
        return "Günaydın"
    elif 12 <= hour < 18:
        return "İyi günler"
    elif 18 <= hour < 23:
        return "İyi akşamlar"
    return "İyi geceler"

def pick_thanks() -> str:
    msgs = [
        "Harika seçim! 🎯",
        "Zevkine güveniyorum! ✨",
        "Bu ürün tam sana göre! 💫",
        "Güzel tercih, pişman olmayacaksın 😎",
    ]
    return msgs[int(time.time()) % len(msgs)]

def pick_welcome_extra() -> str:
    msgs = [
        "Bugün neler yapacaksın bakalım? 🚀",
        "Hadi bir şeyler yapalım! 💪",
        "Seni burada görmek güzel 😊",
        "Hazırsan başlayalım! ✨",
    ]
    return msgs[int(time.time() * 7) % len(msgs)]

def ensure_user(msg: Message):
    uid = str(msg.from_user.id)
    if uid not in DATA["users"]:
        DATA["users"][uid] = {
            "id": msg.from_user.id,
            "name": msg.from_user.full_name,
            "username": msg.from_user.username or "",
            "points": 0,
            "refs": 0,
            "joined": datetime.now().isoformat(),
            "banned": False,
            "anti_flood": True,
        }
        save_data()
    else:
        DATA["users"][uid]["name"] = msg.from_user.full_name
        DATA["users"][uid]["username"] = msg.from_user.username or ""
        save_data()

def fmt_time(iso: str) -> str:
    try:
        dt = datetime.fromisoformat(iso)
        return dt.strftime("%d.%m.%Y %H:%M")
    except Exception:
        return "-"

# ============================================================
# DAVET ÖDÜLÜ
# ============================================================
async def process_pending_ref(uid: int, user_name: str):
    uid_s = str(uid)
    inviter = DATA["pending_refs"].pop(uid_s, None)
    if not inviter:
        return False
    if uid_s in DATA["ref_map"]:
        return False
    inviter_s = str(inviter)
    if inviter_s not in DATA["users"]:
        return False
    if inviter_s == uid_s:
        return False
    DATA["ref_map"][uid_s] = inviter
    DATA["users"][inviter_s]["points"] += 1
    DATA["users"][inviter_s]["refs"] += 1
    save_data()
    try:
        await bot.send_message(
            inviter,
            f"{pe('🎉')} <b>Davetin onaylandı!</b>\n\n"
            f"{pe('👤')} <b>{user_name}</b> senin linkinle geldi ve tüm zorunlu kanallara katıldı.\n"
            f"{pe('💎')} Hesabına <b>+1 puan</b> eklendi. Teşekkürler! 🙌"
        )
    except Exception:
        pass
    return True

# ============================================================
# ANTI FLOOD
# ============================================================
FLOOD_WINDOW = 2.0
FLOOD_MAX = 5
_flood_cache: Dict[int, List[float]] = {}

def check_flood(uid: int) -> bool:
    now = time.time()
    arr = _flood_cache.setdefault(uid, [])
    arr[:] = [t for t in arr if now - t < FLOOD_WINDOW]
    arr.append(now)
    return len(arr) > FLOOD_MAX

# ============================================================
# ZORUNLU KANAL
# ============================================================
async def check_channels(uid: int) -> bool:
    if not DATA["channels"]:
        return True
    for ch in DATA["channels"]:
        try:
            chat_id = ch["chat_id"]
            try:
                chat_id_int = int(chat_id)
            except (ValueError, TypeError):
                return False
            member = await bot.get_chat_member(chat_id=chat_id_int, user_id=uid)
            if member.status in (ChatMemberStatus.LEFT, ChatMemberStatus.KICKED):
                return False
        except Exception:
            return False
    return True

async def channels_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    for ch in DATA["channels"]:
        b.row(rbtn(ch["name"], url=ch["link"], style="primary", icon="📢"))
    b.row(rbtn("Katıldım, Devam Et", "check_join", style="success", icon="✅"))
    return b.as_markup()

# ============================================================
# ANA MENÜ
# ============================================================
def main_menu_kb(uid: int) -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        rbtn("Market", "market", style="success", icon="🛒"),
        rbtn("Profilim", "profile", style="primary", icon="👤"),
    )
    b.row(
        rbtn("Referans Linkim", "reflink", style="primary", icon="🎁"),
        rbtn("Destek", "support", style="danger", icon="💬"),
    )
    b.row(
        rbtn("Siparişlerim", "my_orders", style="primary", icon="📦"),
        rbtn("Promo Kod", "promo_code", style="success", icon="🎟"),
    )
    b.row(rbtn("Liderlik Tablosu", "leaderboard", style="primary", icon="📊"))
    if is_owner(uid):
        b.row(rbtn("Admin Paneli", "admin_panel", style="danger", icon="👑"))
    return b.as_markup()

async def send_main_menu(msg_or_call, edit: bool = False):
    u = msg_or_call.from_user
    uid = u.id
    name = u.first_name or u.full_name
    text = (
        f"{pe('👋')} <b>{pick_greeting()}, {name}!</b>\n\n"
        f"{pe('🛒')} <i>Markete hoş geldin — burada puanların gerçek değere dönüşüyor.</i>\n"
        f"{pe('💎')} <i>Arkadaşlarını davet et, her davet için <b>+1 puan</b> kazan.</i>\n"
        f"{pe('🎁')} <i>Biriken puanlarınla dilediğin ürünü al.</i>\n\n"
        f"{pe('📌')} <b>{pick_welcome_extra()}</b>"
    )
    kb = main_menu_kb(uid)
    if edit and isinstance(msg_or_call, CallbackQuery):
        try:
            await msg_or_call.message.edit_text(text, reply_markup=kb)
        except TelegramBadRequest:
            await msg_or_call.message.answer(text, reply_markup=kb)
    else:
        await msg_or_call.answer(text, reply_markup=kb)

# ============================================================
# BAKIM MESAJI
# ============================================================
MAINTENANCE_TEXT = (
    f"{pe('🔧')} <b>Bot Bakımda!</b>\n\n"
    f"{pe('⏳')} <i>Şu anda bot üzerinde bakım çalışması yapılıyor.</i>\n"
    f"{pe('🚀')} <i>Kısa süre içinde tekrar hizmetinizde olacağız.</i>\n\n"
    f"{pe('🙏')} <i>Anlayışınız için teşekkürler!</i>"
)

async def send_maintenance(msg: Message):
    await msg.answer(MAINTENANCE_TEXT)

# ============================================================
# KOMUTLAR
# ============================================================
@router.message(CommandStart())
async def cmd_start(msg: Message, state: FSMContext):
    await state.clear()
    ensure_user(msg)
    uid = msg.from_user.id

    if is_banned(uid):
        await msg.answer(
            f"{pe('🚫')} <b>Hesabın kapatılmış durumda kanka.</b>\n\n"
            f"{pe('💬')} <i>Bir yanlışlık olduğunu düşünüyorsan destek üzerinden admin'e ulaşabilirsin.</i>"
        )
        return

    # Bakım modu — sadece admin geçebilir
    if is_maintenance() and not is_owner(uid):
        await send_maintenance(msg)
        return

    args = msg.text.split()
    if len(args) > 1:
        try:
            inviter = int(args[1])
            uid_s = str(uid)
            inviter_s = str(inviter)
            if inviter != uid and inviter_s in DATA["users"]:
                if uid_s not in DATA["ref_map"] and uid_s not in DATA["pending_refs"]:
                    DATA["pending_refs"][uid_s] = inviter
                    save_data()
        except Exception:
            pass

    if not is_owner(uid):
        if not await check_channels(uid):
            await msg.answer(
                f"{pe('🛑')} <b>Bir saniye kanka — önce şuralara bir uğraman lazım!</b>\n\n"
                f"{pe('👇')} <i>Aşağıdaki kanallara/gruplara katıldıktan sonra 'Katıldım, Devam Et' butonuna bas.</i>\n\n"
                f"{pe('💡')} <i>Not: Davet eden kişi, sen kanallara katıldıktan sonra puan kazanır.</i>",
                reply_markup=await channels_kb()
            )
            return
        await process_pending_ref(uid, msg.from_user.full_name)

    await send_main_menu(msg)

@router.callback_query(F.data == "check_join")
async def cb_check_join(call: CallbackQuery):
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda, lütfen sonra tekrar deneyin.", show_alert=True)
        return
    if not is_owner(call.from_user.id):
        if not await check_channels(call.from_user.id):
            await call.answer("❌ Hâlâ katılmadığın kanallar var! Lütfen hepsine katıl.", show_alert=True)
            return
        await process_pending_ref(call.from_user.id, call.from_user.full_name)
    await call.answer("✅ Teşekkürler!")
    await send_main_menu(call, edit=True)

@router.callback_query(F.data == "main_menu")
async def cb_main(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda, lütfen sonra tekrar deneyin.", show_alert=True)
        return
    if not is_owner(call.from_user.id):
        if not await check_channels(call.from_user.id):
            await call.message.edit_text(
                f"{pe('🛑')} <b>Önce aşağıdaki kanallara/gruplara katılman gerekiyor!</b>",
                reply_markup=await channels_kb()
            )
            return
        await process_pending_ref(call.from_user.id, call.from_user.full_name)
    await send_main_menu(call, edit=True)

# ============================================================
# PROFİL
# ============================================================
@router.callback_query(F.data == "profile")
async def cb_profile(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    u = DATA["users"].get(str(call.from_user.id))
    if not u:
        await call.answer("Seni bulamadım, tekrar /start yazar mısın?", show_alert=True)
        return
    status = "Banlı 🚫" if u.get("banned") else "Aktif ✅"
    text = (
        f"{pe('👤')} <b>Profilin</b>\n"
        f"<i>Hesabının tüm detayları burada.</i>\n\n"
        f"{pe('🆔')} <b>ID:</b> <code>{u['id']}</code>\n"
        f"{pe('📝')} <b>Ad:</b> {u['name']}\n"
        f"{pe('🔗')} <b>Kullanıcı Adı:</b> @{u['username'] or 'yok'}\n"
        f"{pe('💎')} <b>Puan:</b> <code>{u['points']}</code>\n"
        f"{pe('👥')} <b>Davet ettiğin:</b> <code>{u['refs']}</code> kişi\n"
        f"{pe('📅')} <b>Katılım:</b> {fmt_time(u['joined'])}\n"
        f"{pe('🛡')} <b>Durum:</b> {status}"
    )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# REFERANS
# ============================================================
@router.callback_query(F.data == "reflink")
async def cb_reflink(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start={call.from_user.id}"
    u = DATA["users"].get(str(call.from_user.id), {})
    text = (
        f"{pe('🎁')} <b>Davet Linkin</b>\n"
        f"<i>Bu linki paylaş, her katılan için puan kazan.</i>\n\n"
        f"{pe('🔗')} <code>{link}</code>\n\n"
        f"{pe('💎')} <b>Şu ana kadar kazandığın puan:</b> <code>{u.get('points', 0)}</code>\n"
        f"{pe('👥')} <b>Davet ettiğin kişi:</b> <code>{u.get('refs', 0)}</code>\n\n"
        f"{pe('💡')} <i>Her davet = 1 puan. Ne kadar çok davet, o kadar çok hediye!</i>\n"
        f"{pe('📌')} <i>Not: Puan, davet ettiğin kişi tüm zorunlu kanallara katıldıktan sonra eklenir.</i>"
    )
    b = InlineKeyboardBuilder()
    b.row(InlineKeyboardButton(
        text="Paylaş",
        url=f"https://t.me/share/url?url={link}&text=Markete%20kat%C4%B1l%2C%20puan%20kazan!",
        icon_custom_emoji_id=PE.get("📤")
    ))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# MARKET
# ============================================================
@router.callback_query(F.data == "market")
async def cb_market(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    if not DATA["products"]:
        await call.message.edit_text(
            f"{pe('📦')} <b>Şu an raflar boş görünüyor.</b>\n\n"
            f"{pe('⏳')} <i>Yakında yeni ürünler eklenecek — takipte kal!</i>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("Geri", "main_menu", style="primary", icon="🔙")
            ]])
        )
        return
    u = DATA["users"].get(str(call.from_user.id), {})
    balance = u.get("points", 0)
    b = InlineKeyboardBuilder()
    for p in DATA["products"]:
        if p["stock"] > 0:
            b.row(rbtn(
                f"{p['name']} — {p['price']} 💎 (Stok: {p['stock']})",
                f"buy_{p['id']}", style="success", icon="✅"
            ))
        else:
            b.row(rbtn(
                f"{p['name']} — {p['price']} 💎 (Tükendi)",
                f"buy_{p['id']}", style="danger", icon="❌"
            ))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text(
        f"{pe('🛒')} <b>Market</b>\n"
        f"<i>Puanlarını değere dönüştür.</i>\n\n"
        f"{pe('💎')} <b>Mevcut bakiyen:</b> <code>{balance}</code>\n\n"
        f"{pe('👇')} <i>Bir ürün seç:</i>",
        reply_markup=b.as_markup()
    )

@router.callback_query(F.data.startswith("buy_"))
async def cb_buy(call: CallbackQuery):
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    try:
        pid = int(call.data.split("_")[1])
    except (ValueError, IndexError):
        await call.answer("Ürün bilgisi okunamadı, tekrar dene 😕", show_alert=True)
        return
    product = next((p for p in DATA["products"] if p["id"] == pid), None)
    if not product:
        await call.answer("Bu ürünü bulamadım, sanırım kaldırılmış 😕", show_alert=True)
        return
    u = DATA["users"].get(str(call.from_user.id))
    if not u:
        await call.answer("Seni tanıyamadım, /start yazar mısın?", show_alert=True)
        return
    if product["stock"] <= 0:
        await call.answer("Maalesef bu ürün tükendi 😔", show_alert=True)
        return
    if u["points"] < product["price"]:
        eksik = product["price"] - u["points"]
        await call.answer(
            f"Puanın yetmiyor kanka 😅\n{eksik} puan daha lazım.",
            show_alert=True
        )
        return

    product["stock"] -= 1
    u["points"] -= product["price"]
    order = {
        "id": int(time.time() * 1000),
        "user_id": call.from_user.id,
        "user_name": call.from_user.full_name,
        "username": call.from_user.username or "",
        "product": product["name"],
        "price": product["price"],
        "date": datetime.now().isoformat(),
        "status": "beklemede",
    }
    DATA["orders"].append(order)
    save_data()

    await call.message.edit_text(
        f"{pe('✅')} <b>Siparişin alındı!</b>\n"
        f"<i>{pick_thanks()}</i>\n\n"
        f"{pe('📦')} <b>Ürün:</b> {product['name']}\n"
        f"{pe('💎')} <b>Ödenen:</b> {product['price']} puan\n"
        f"{pe('💰')} <b>Kalan bakiye:</b> {u['points']}\n"
        f"{pe('🆔')} <b>Sipariş No:</b> <code>#{order['id']}</code>\n\n"
        f"{pe('📢')} <i>Admin en kısa sürede seninle iletişime geçecek.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("Ana Menü", "main_menu", style="primary", icon="🔙")
        ]])
    )

    try:
        b = InlineKeyboardBuilder()
        b.row(
            rbtn("Onayla", f"order_ok_{order['id']}", style="success", icon="✅"),
            rbtn("Reddet", f"order_no_{order['id']}", style="danger", icon="❌"),
        )
        await bot.send_message(
            OWNER_ID,
            f"{pe('🔔')} <b>Yeni Sipariş!</b>\n\n"
            f"{pe('👤')} <b>Kullanıcı:</b> {order['user_name']}\n"
            f"{pe('🆔')} <b>ID:</b> <code>{order['user_id']}</code>\n"
            f"{pe('📦')} <b>Ürün:</b> {order['product']}\n"
            f"{pe('💎')} <b>Fiyat:</b> {order['price']} puan\n"
            f"{pe('🆔')} <b>Sipariş No:</b> <code>#{order['id']}</code>\n"
            f"{pe('📅')} <b>Tarih:</b> {fmt_time(order['date'])}",
            reply_markup=b.as_markup()
        )
    except Exception:
        pass
    await call.answer("✅ Sipariş alındı!")

@router.callback_query(F.data == "my_orders")
async def cb_my_orders(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    uid = call.from_user.id
    orders = [o for o in DATA["orders"] if o["user_id"] == uid]
    if not orders:
        await call.message.edit_text(
            f"{pe('📦')} <b>Henüz sipariş vermemişsin.</b>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("Geri", "main_menu", style="primary", icon="🔙")
            ]])
        )
        return
    status_icon = {"beklemede": "⏳", "onaylandi": "✅", "reddedildi": "❌"}
    status_text = {"beklemede": "Beklemede", "onaylandi": "Onaylandı", "reddedildi": "Reddedildi"}
    lines = [f"{pe('📦')} <b>Siparişlerin</b> ({len(orders)} adet)\n"]
    for o in orders[-15:]:
        st = o.get("status", "beklemede")
        lines.append(
            f"\n{pe(status_icon.get(st, '⏳'))} <b>{o['product']}</b>\n"
            f"   {pe('💎')} {o['price']} puan • {pe('📅')} {fmt_time(o['date'])}\n"
            f"   {pe('🔘')} <i>{status_text.get(st, 'Beklemede')}</i>"
        )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text("\n".join(lines), reply_markup=b.as_markup())

# ============================================================
# LİDERLİK TABLOSU
# ============================================================
@router.callback_query(F.data == "leaderboard")
async def cb_leaderboard(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    users = list(DATA["users"].values())
    if not users:
        await call.message.edit_text(
            f"{pe('📊')} <b>Henüz kimse yok.</b>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("Geri", "main_menu", style="primary", icon="🔙")
            ]])
        )
        return
    top = sorted(users, key=lambda x: x.get("points", 0), reverse=True)[:10]
    medals = ["🥇", "🥈", "🥉"]
    lines = [f"{pe('📊')} <b>En İyi 10 Kullanıcı</b>\n<i>Puan sıralaması</i>\n"]
    for i, u in enumerate(top, 1):
        prefix = medals[i-1] if i <= 3 else f"{i}."
        name = u["name"][:20]
        lines.append(f"{prefix} <b>{name}</b> — {pe('💎')} <code>{u['points']}</code> • {pe('👥')} {u['refs']}")
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text("\n".join(lines), reply_markup=b.as_markup())

# ============================================================
# SİPARİŞ ONAY / RED
# ============================================================
@router.callback_query(F.data.startswith("order_ok_"))
async def cb_order_ok(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        await call.answer("Yetkin yok", show_alert=True)
        return
    try:
        oid = int(call.data.split("_")[2])
    except (ValueError, IndexError):
        await call.answer("Geçersiz sipariş", show_alert=True)
        return
    order = next((o for o in DATA["orders"] if o.get("id") == oid), None)
    if not order:
        await call.answer("Sipariş bulunamadı", show_alert=True)
        return
    order["status"] = "onaylandi"
    save_data()
    await call.answer("✅ Onaylandı", show_alert=True)
    try:
        await bot.send_message(
            order["user_id"],
            f"{pe('🎉')} <b>Siparişin onaylandı!</b>\n\n"
            f"{pe('📦')} <b>Ürün:</b> {order['product']}\n"
            f"{pe('🆔')} <b>Sipariş No:</b> <code>#{order['id']}</code>\n\n"
            f"{pe('📢')} <i>En kısa sürede teslim edilecek.</i>"
        )
    except Exception:
        pass
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

@router.callback_query(F.data.startswith("order_no_"))
async def cb_order_no(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        await call.answer("Yetkin yok", show_alert=True)
        return
    try:
        oid = int(call.data.split("_")[2])
    except (ValueError, IndexError):
        await call.answer("Geçersiz sipariş", show_alert=True)
        return
    order = next((o for o in DATA["orders"] if o.get("id") == oid), None)
    if not order:
        await call.answer("Sipariş bulunamadı", show_alert=True)
        return
    if order.get("status") == "reddedildi":
        await call.answer("Bu sipariş zaten reddedilmiş", show_alert=True)
        return
    order["status"] = "reddedildi"
    u = DATA["users"].get(str(order["user_id"]))
    if u:
        u["points"] += order["price"]
    prod = next((p for p in DATA["products"] if p["name"] == order["product"]), None)
    if prod:
        prod["stock"] += 1
    save_data()
    await call.answer("❌ Reddedildi ve iade yapıldı", show_alert=True)
    try:
        await bot.send_message(
            order["user_id"],
            f"{pe('❌')} <b>Siparişin reddedildi.</b>\n\n"
            f"{pe('📦')} <b>Ürün:</b> {order['product']}\n"
            f"{pe('💎')} <b>İade edilen puan:</b> {order['price']}"
        )
    except Exception:
        pass
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

# ============================================================
# PROMO KOD KULLANMA
# ============================================================
@router.callback_query(F.data == "promo_code")
async def cb_promo_code(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await state.set_state(UserStates.promo_code)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "main_menu", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🎟')} <b>Promo Kodunu Gir</b>\n\n"
        f"{pe('📝')} <i>Elindeki kodu buraya yaz, puanlar hesabına anında gelsin:</i>",
        reply_markup=b.as_markup()
    )

@router.message(UserStates.promo_code)
async def msg_promo_code(msg: Message, state: FSMContext):
    await state.clear()
    uid = str(msg.from_user.id)
    if uid not in DATA["users"]:
        ensure_user(msg)
    code = (msg.text or "").strip().upper()

    if code not in DATA["promo_codes"]:
        await msg.answer(
            f"{pe('❌')} <b>Bu kod geçerli değil kanka.</b>",
            reply_markup=main_menu_kb(msg.from_user.id)
        )
        return

    promo = DATA["promo_codes"][code]
    if promo.get("used"):
        await msg.answer(
            f"{pe('❌')} <b>Bu kod maalesef daha önce kullanılmış.</b>",
            reply_markup=main_menu_kb(msg.from_user.id)
        )
        return

    promo["used"] = True
    promo["used_by"] = int(uid)
    promo["used_at"] = datetime.now().isoformat()
    DATA["users"][uid]["points"] += promo["amount"]
    save_data()

    await msg.answer(
        f"{pe('🎉')} <b>Harika! Kod işe yaradı.</b>\n\n"
        f"{pe('🎟')} <b>Kod:</b> <code>{code}</code>\n"
        f"{pe('💎')} <b>Kazanılan puan:</b> <code>+{promo['amount']}</code>\n"
        f"{pe('💰')} <b>Yeni bakiyen:</b> <code>{DATA['users'][uid]['points']}</code>",
        reply_markup=main_menu_kb(msg.from_user.id)
    )

# ============================================================
# DESTEK
# ============================================================
@router.callback_query(F.data == "support")
async def cb_support(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if is_maintenance() and not is_owner(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await state.set_state(UserStates.support)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "main_menu", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('💬')} <b>Destek Hattı</b>\n\n"
        f"{pe('📝')} <i>Yaşadığın sorunu buraya yaz, admin en kısa sürede dönüş yapar.</i>",
        reply_markup=b.as_markup()
    )

@router.message(UserStates.support)
async def msg_support(msg: Message, state: FSMContext):
    await state.clear()
    if str(msg.from_user.id) not in DATA["users"]:
        ensure_user(msg)
    text = msg.text or msg.caption or "(boş)"
    ticket = {
        "user_id": msg.from_user.id,
        "user_name": msg.from_user.full_name,
        "username": msg.from_user.username or "",
        "message": text,
        "date": datetime.now().isoformat(),
    }
    DATA["support_tickets"].append(ticket)
    save_data()
    try:
        b = InlineKeyboardBuilder()
        b.row(InlineKeyboardButton(
            text="Yanıtla",
            url=f"tg://user?id={msg.from_user.id}",
            icon_custom_emoji_id=PE.get("💬")
        ))
        await bot.send_message(
            OWNER_ID,
            f"{pe('💬')} <b>Yeni Destek Mesajı</b>\n\n"
            f"{pe('👤')} <b>Gönderen:</b> {ticket['user_name']}\n"
            f"{pe('🆔')} <b>ID:</b> <code>{ticket['user_id']}</code>\n\n"
            f"{pe('📝')} <b>Mesaj:</b>\n<blockquote>{text}</blockquote>",
            reply_markup=b.as_markup()
        )
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} <b>Mesajın ulaştı!</b>\n\n"
        f"{pe('⏳')} <i>Admin en kısa sürede dönüş yapacak.</i>",
        reply_markup=main_menu_kb(msg.from_user.id)
    )

# ============================================================
# ADMIN PANEL
# ============================================================
def admin_panel_kb() -> InlineKeyboardMarkup:
    b = InlineKeyboardBuilder()
    b.row(
        rbtn("Ürün Ekle", "adm_add_product", style="success", icon="📦"),
        rbtn("Ürün Çıkar", "adm_remove_product", style="danger", icon="🗑"),
    )
    b.row(
        rbtn("Stok Güncelle", "adm_update_stock", style="primary", icon="🔄"),
        rbtn("Promo Listele", "adm_list_promos", style="primary", icon="🎟"),
    )
    b.row(
        rbtn("Kullanıcı Listesi", "adm_users", style="primary", icon="👥"),
        rbtn("Zorunlu Kanal Ekle", "adm_add_channel", style="success", icon="📢"),
    )
    b.row(
        rbtn("Banla", "adm_ban", style="danger", icon="🚫"),
        rbtn("Ban Kaldır", "adm_unban", style="success", icon="✅"),
    )
    b.row(
        rbtn("Puan Ver", "adm_add_points", style="success", icon="➕"),
        rbtn("Puan Eksilt", "adm_remove_points", style="danger", icon="➖"),
    )
    b.row(
        rbtn("Promo Kod Oluştur", "adm_create_promo", style="success", icon="🎟"),
        rbtn("Kanalları Gör", "adm_view_channels", style="primary", icon="📋"),
    )
    # Yeni: Bakım Modu + Duyuru
    maint_style = "danger" if not is_maintenance() else "success"
    maint_text = "Bakıma Al" if not is_maintenance() else "Bakımdan Çıkar"
    maint_icon = "🔧" if not is_maintenance() else "🚀"
    b.row(
        rbtn(maint_text, "adm_toggle_maintenance", style=maint_style, icon=maint_icon),
        rbtn("Duyuru Gönder", "adm_broadcast", style="success", icon="📢"),
    )
    b.row(rbtn("İstatistikler", "adm_stats", style="primary", icon="📊"))
    b.row(rbtn("Ana Menü", "main_menu", style="primary", icon="🔙"))
    return b.as_markup()

@router.callback_query(F.data == "admin_panel")
async def cb_admin(call: CallbackQuery):
    await call.answer()
    if not is_owner(call.from_user.id):
        await call.answer("❌ Yetkin yok!", show_alert=True)
        return
    maint = "🟢 Açık" if not is_maintenance() else "🔴 Bakımda"
    text = (
        f"{pe('👑')} <b>Admin Paneli</b>\n\n"
        f"{pe('🔧')} <b>Bakım Durumu:</b> {maint}\n\n"
        f"{pe('📦')} <i>Ürünleri yönet</i>\n"
        f"{pe('👥')} <i>Kullanıcıları görüntüle</i>\n"
        f"{pe('📢')} <i>Duyuru gönder</i>\n"
        f"{pe('🔧')} <i>Bakım modunu aç/kapat</i>\n"
        f"{pe('💎')} <i>Puan ver / eksilt</i>\n"
        f"{pe('📊')} <i>İstatistikleri gör</i>\n\n"
        f"{pe('👇')} <b>Bir işlem seç:</b>"
    )
    await call.message.edit_text(text, reply_markup=admin_panel_kb())

# ============================================================
# BAKIM MODU AÇ/KAPAT
# ============================================================
@router.callback_query(F.data == "adm_toggle_maintenance")
async def cb_toggle_maintenance(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        await call.answer("Yetkin yok", show_alert=True)
        return
    DATA["maintenance"] = not is_maintenance()
    save_data()
    state_txt = "🔴 Bakım modu AÇILDI" if DATA["maintenance"] else "🟢 Bakım modu KAPATILDI"
    await call.answer(f"{state_txt}", show_alert=True)
    # Paneli yenile
    await cb_admin(call)

# ============================================================
# DUYURU GÖNDER
# ============================================================
@router.callback_query(F.data == "adm_broadcast")
async def adm_broadcast(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.broadcast)
    await call.message.edit_text(
        f"{pe('📢')} <b>Duyuru Gönder</b>\n\n"
        f"{pe('📝')} <i>Göndermek istediğin mesajı yaz.</i>\n\n"
        f"{pe('💡')} <b>Desteklenen:</b> Tüm karakterler (boşluk, #, +, -, _, (, ), enter...)\n"
        f"{pe('⚠️')} <i>Mesaj HTML olarak gönderilecek. &lt;b&gt;, &lt;i&gt; gibi etiketler çalışır.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.broadcast)
async def msg_broadcast(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    text = msg.html_text if msg.text else (msg.html_caption or "")
    if not text:
        await msg.answer(f"{pe('❌')} Boş mesaj gönderilemez!")
        return
    await state.clear()

    user_ids = [int(k) for k in DATA["users"].keys()]
    total = len(user_ids)
    success = 0
    failed = 0

    status_msg = await msg.answer(
        f"{pe('📢')} <b>Duyuru gönderiliyor...</b>\n\n"
        f"{pe('⏳')} <i>0 / {total}</i>"
    )

    for i, uid in enumerate(user_ids, 1):
        try:
            await bot.send_message(
                uid,
                f"{pe('📢')} <b>Duyuru</b>\n\n{text}",
                disable_web_page_preview=True
            )
            success += 1
        except TelegramForbiddenError:
            failed += 1
        except Exception:
            failed += 1

        # Her 25 kullanıcıda bir ilerlemeyi güncelle
        if i % 25 == 0 or i == total:
            try:
                await status_msg.edit_text(
                    f"{pe('📢')} <b>Duyuru gönderiliyor...</b>\n\n"
                    f"{pe('⏳')} <i>{i} / {total}</i>\n"
                    f"{pe('✅')} Başarılı: {success}\n"
                    f"{pe('❌')} Başarısız: {failed}"
                )
            except Exception:
                pass
        await asyncio.sleep(0.05)

    await status_msg.edit_text(
        f"{pe('✅')} <b>Duyuru tamamlandı!</b>\n\n"
        f"{pe('👥')} <b>Toplam:</b> {total}\n"
        f"{pe('✅')} <b>Başarılı:</b> {success}\n"
        f"{pe('❌')} <b>Başarısız:</b> {failed}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# İSTATİSTİKLER
# ============================================================
@router.callback_query(F.data == "adm_stats")
async def adm_stats(call: CallbackQuery):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    total_users = len(DATA["users"])
    banned_users = sum(1 for u in DATA["users"].values() if u.get("banned"))
    total_products = len(DATA["products"])
    total_orders = len(DATA["orders"])
    pending_orders = sum(1 for o in DATA["orders"] if o.get("status", "beklemede") == "beklemede")
    approved_orders = sum(1 for o in DATA["orders"] if o.get("status") == "onaylandi")
    rejected_orders = sum(1 for o in DATA["orders"] if o.get("status") == "reddedildi")
    total_points = sum(u.get("points", 0) for u in DATA["users"].values())
    total_promos = len(DATA["promo_codes"])
    used_promos = sum(1 for p in DATA["promo_codes"].values() if p.get("used"))
    total_support = len(DATA["support_tickets"])
    pending_refs = len(DATA["pending_refs"])
    maint = "🔴 Evet" if is_maintenance() else "🟢 Hayır"

    text = (
        f"{pe('📊')} <b>İstatistikler</b>\n\n"
        f"{pe('🔧')} <b>Bakım Modu:</b> {maint}\n\n"
        f"{pe('👥')} <b>Kullanıcılar:</b> <code>{total_users}</code> (Banlı: {banned_users})\n"
        f"{pe('💎')} <b>Toplam Puan:</b> <code>{total_points}</code>\n"
        f"{pe('📦')} <b>Ürünler:</b> <code>{total_products}</code>\n"
        f"{pe('⏳')} <b>Bekleyen Davet:</b> <code>{pending_refs}</code>\n\n"
        f"{pe('🛒')} <b>Siparişler:</b> <code>{total_orders}</code>\n"
        f"   ⏳ Beklemede: <code>{pending_orders}</code>\n"
        f"   ✅ Onaylandı: <code>{approved_orders}</code>\n"
        f"   ❌ Reddedildi: <code>{rejected_orders}</code>\n\n"
        f"{pe('🎟')} <b>Promo Kodlar:</b> <code>{total_promos}</code> (Kullanılan: {used_promos})\n"
        f"{pe('💬')} <b>Destek Mesajları:</b> <code>{total_support}</code>"
    )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# STOK GÜNCELLE
# ============================================================
@router.callback_query(F.data == "adm_update_stock")
async def adm_update_stock(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    if not DATA["products"]:
        await call.answer("❌ Hiç ürün yok!", show_alert=True)
        return
    await state.set_state(AdminStates.update_stock)
    await call.message.edit_text(
        f"{pe('🔄')} <b>Stok Güncelle</b>\n\n"
        f"{pe('📝')} <i>Şu formatta gönder:</i>\n"
        f"<code>ürün_id|yeni_stok</code>\n\n"
        f"{pe('💡')} <b>Mevcut Ürünler:</b>\n" +
        "\n".join([f"<code>{p['id']}</code> - {p['name']} (Stok: {p['stock']})" for p in DATA["products"]]),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.update_stock)
async def msg_update_stock(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        if len(parts) != 2:
            raise ValueError
        pid, new_stock = int(parts[0]), int(parts[1])
        if new_stock < 0:
            raise ValueError
    except Exception:
        await msg.answer(f"{pe('❌')} Hatalı format! Örnek: <code>1|50</code>")
        return
    await state.clear()
    product = next((p for p in DATA["products"] if p["id"] == pid), None)
    if not product:
        await msg.answer(f"{pe('❌')} Ürün bulunamadı!", reply_markup=admin_panel_kb())
        return
    product["stock"] = new_stock
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Stok güncellendi!</b>\n\n"
        f"{pe('📦')} <b>Ürün:</b> {product['name']}\n"
        f"{pe('📊')} <b>Yeni Stok:</b> {new_stock}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# PROMO LİSTELE
# ============================================================
@router.callback_query(F.data == "adm_list_promos")
async def adm_list_promos(call: CallbackQuery):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    if not DATA["promo_codes"]:
        await call.answer("Hiç promo kod yok!", show_alert=True)
        return
    lines = [f"{pe('🎟')} <b>Promo Kodlar ({len(DATA['promo_codes'])})</b>\n"]
    for code, p in DATA["promo_codes"].items():
        status = "✅ Kullanıldı" if p.get("used") else "🟢 Aktif"
        lines.append(f"\n{pe('🔹')} <code>{code}</code> — {pe('💎')} {p['amount']} puan\n   {status}")
    b = InlineKeyboardBuilder()
    for code in list(DATA["promo_codes"].keys())[:15]:
        b.row(rbtn(f"{code} Sil", f"delpromo_{code}", style="danger", icon="🗑"))
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await call.message.edit_text(text, reply_markup=b.as_markup())

@router.callback_query(F.data.startswith("delpromo_"))
async def cb_del_promo(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        return
    code = call.data[len("delpromo_"):]
    if code in DATA["promo_codes"]:
        del DATA["promo_codes"][code]
        save_data()
        await call.answer(f"✅ {code} silindi!", show_alert=True)
    await adm_list_promos(call)

# ============================================================
# ÜRÜN EKLE
# ============================================================
@router.callback_query(F.data == "adm_add_product")
async def adm_add_product(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.add_product)
    await call.message.edit_text(
        f"{pe('📦')} <b>Ürün Ekle</b>\n\n"
        f"{pe('📝')} <i>Şu formatta gönder:</i>\n"
        f"<code>ürün adı|stok|fiyat</code>\n\n"
        f"{pe('💡')} <b>Örnek:</b>\n"
        f"<code>Steam Kart 50TL|10|500</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.add_product)
async def msg_add_product(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        if len(parts) != 3:
            raise ValueError
        name, stock, price = parts[0], int(parts[1]), int(parts[2])
        if not name or stock < 0 or price <= 0:
            raise ValueError
    except Exception:
        await msg.answer(
            f"{pe('❌')} <b>Hatalı format!</b>\n\n"
            f"{pe('📝')} Şu formatta gönder:\n"
            f"<code>ürün adı|stok|fiyat</code>"
        )
        return
    await state.clear()
    pid = max([p["id"] for p in DATA["products"]], default=0) + 1
    DATA["products"].append({"id": pid, "name": name, "stock": stock, "price": price})
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Ürün Eklendi!</b>\n\n"
        f"{pe('📦')} <b>Ürün:</b> {name}\n"
        f"{pe('📊')} <b>Stok:</b> {stock}\n"
        f"{pe('💎')} <b>Fiyat:</b> {price} puan",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# ÜRÜN ÇIKAR
# ============================================================
@router.callback_query(F.data == "adm_remove_product")
async def adm_remove_product(call: CallbackQuery):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    if not DATA["products"]:
        await call.answer("❌ Hiç ürün yok!", show_alert=True)
        return
    b = InlineKeyboardBuilder()
    for p in DATA["products"]:
        b.row(rbtn(f"{p['name']} (Stok: {p['stock']})", f"delprod_{p['id']}", style="danger", icon="🗑"))
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    await call.message.edit_text(
        f"{pe('🗑')} <b>Ürün Çıkar</b>\n\n"
        f"{pe('👇')} <i>Silmek istediğin ürünü seç:</i>",
        reply_markup=b.as_markup()
    )

@router.callback_query(F.data.startswith("delprod_"))
async def cb_del_product(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        return
    try:
        pid = int(call.data.split("_")[1])
    except (ValueError, IndexError):
        await call.answer("Geçersiz ürün", show_alert=True)
        return
    DATA["products"] = [p for p in DATA["products"] if p["id"] != pid]
    save_data()
    await call.answer("✅ Ürün silindi!", show_alert=True)
    await call.message.edit_text(
        f"{pe('✅')} <b>Ürün silindi!</b>",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# KULLANICI LİSTESİ
# ============================================================
@router.callback_query(F.data == "adm_users")
async def adm_users(call: CallbackQuery):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    users = DATA["users"]
    if not users:
        await call.answer("Hiç kullanıcı yok!", show_alert=True)
        return
    user_list = list(users.values())[:20]
    lines = [f"{pe('👥')} <b>Kullanıcı Listesi ({len(users)} toplam)</b>\n"]
    for u in user_list:
        banned = " 🚫" if u.get("banned") else ""
        lines.append(
            f"{pe('👤')} <b>{u['name']}</b>{banned}\n"
            f"   {pe('🆔')} <code>{u['id']}</code> | {pe('💎')} {u['points']} puan | {pe('👥')} {u['refs']} ref"
        )
    if len(users) > 20:
        lines.append(f"\n{pe('💡')} <i>İlk 20 kullanıcı gösteriliyor. Toplam {len(users)} kullanıcı var.</i>")
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# BANLA
# ============================================================
@router.callback_query(F.data == "adm_ban")
async def adm_ban(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.ban_user)
    await call.message.edit_text(
        f"{pe('🚫')} <b>Kullanıcı Banla</b>\n\n"
        f"{pe('📝')} <i>Kullanıcının ID'sini veya @kullanıcıadını gönder:</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.ban_user)
async def msg_ban(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    target = msg.text.strip()
    await state.clear()
    uid = None
    if target.startswith("@"):
        uname = target[1:].lower()
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == uname:
                uid = k
                break
    else:
        if target.isdigit():
            uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} <b>Kullanıcı bulunamadı!</b>", reply_markup=admin_panel_kb())
        return
    DATA["users"][uid]["banned"] = True
    save_data()
    try:
        await bot.send_message(
            int(uid),
            f"{pe('🚫')} <b>Hesabın Banlandı!</b>\n\n"
            f"{pe('💬')} <i>Sebep: Kurallara aykırı davranış.</i>"
        )
    except Exception:
        pass
    u = DATA["users"][uid]
    await msg.answer(
        f"{pe('✅')} <b>Kullanıcı Banlandı!</b>\n\n"
        f"{pe('👤')} <b>{u['name']}</b>\n"
        f"{pe('🆔')} <code>{u['id']}</code>",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# BAN KALDIR
# ============================================================
@router.callback_query(F.data == "adm_unban")
async def adm_unban(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.unban_user)
    await call.message.edit_text(
        f"{pe('✅')} <b>Ban Kaldır</b>\n\n"
        f"{pe('📝')} <i>Kullanıcının ID'sini veya @kullanıcıadını gönder:</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.unban_user)
async def msg_unban(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    target = msg.text.strip()
    await state.clear()
    uid = None
    if target.startswith("@"):
        uname = target[1:].lower()
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == uname:
                uid = k
                break
    else:
        if target.isdigit():
            uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} <b>Kullanıcı bulunamadı!</b>", reply_markup=admin_panel_kb())
        return
    DATA["users"][uid]["banned"] = False
    save_data()
    try:
        await bot.send_message(
            int(uid),
            f"{pe('✅')} <b>Banın Kaldırıldı!</b>\n\n"
            f"{pe('🎉')} <i>Tekrar aramıza hoş geldin!</i>"
        )
    except Exception:
        pass
    u = DATA["users"][uid]
    await msg.answer(
        f"{pe('✅')} <b>Ban Kaldırıldı!</b>\n\n"
        f"{pe('👤')} <b>{u['name']}</b>\n"
        f"{pe('🆔')} <code>{u['id']}</code>",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# ZORUNLU KANAL EKLE
# ============================================================
@router.callback_query(F.data == "adm_add_channel")
async def adm_add_channel(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.add_channel)
    await call.message.edit_text(
        f"{pe('📢')} <b>Zorunlu Kanal/Grup Ekle</b>\n\n"
        f"{pe('📝')} <i>Şu formatta gönder:</i>\n"
        f"<code>link|isim|id|tür</code>\n\n"
        f"{pe('🔹')} <b>Tür:</b> <code>kanal</code> veya <code>grup</code>\n\n"
        f"{pe('💡')} <b>Örnek:</b>\n"
        f"<code>https://t.me/kanaladi|Kanal Adı|-1001234567890|kanal</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.add_channel)
async def msg_add_channel(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        if len(parts) != 4:
            raise ValueError
        link, name, chat_id, ctype = parts
        ctype = ctype.lower()
        if ctype not in ("kanal", "grup"):
            ctype = "kanal"
        int(chat_id)
    except Exception:
        await msg.answer(
            f"{pe('❌')} <b>Hatalı format!</b>\n\n"
            f"{pe('📝')} Şu formatta gönder:\n"
            f"<code>link|isim|id|tür</code>"
        )
        return
    await state.clear()
    DATA["channels"].append({
        "link": link, "name": name,
        "chat_id": chat_id, "type": ctype
    })
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Kanal Eklendi!</b>\n\n"
        f"{pe('📢')} <b>Ad:</b> {name}\n"
        f"{pe('🔗')} <b>Link:</b> {link}\n"
        f"{pe('🆔')} <b>ID:</b> <code>{chat_id}</code>",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# KANALLARI GÖR
# ============================================================
@router.callback_query(F.data == "adm_view_channels")
async def adm_view_channels(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        return
    if not DATA["channels"]:
        await call.answer("Hiç kanal ekli değil!", show_alert=True)
        return
    lines = [f"{pe('📢')} <b>Zorunlu Kanallar ({len(DATA['channels'])})</b>\n"]
    for ch in DATA["channels"]:
        lines.append(
            f"{pe('🔹')} <b>{ch['name']}</b> ({ch['type']})\n"
            f"   {pe('🔗')} {ch['link']}\n"
            f"   {pe('🆔')} <code>{ch['chat_id']}</code>"
        )
    b = InlineKeyboardBuilder()
    for i, ch in enumerate(DATA["channels"]):
        b.row(rbtn(f"{ch['name']} Sil", f"delch_{i}", style="danger", icon="🗑"))
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    await call.message.edit_text("\n".join(lines), reply_markup=b.as_markup())

@router.callback_query(F.data.startswith("delch_"))
async def cb_del_channel(call: CallbackQuery):
    if not is_owner(call.from_user.id):
        return
    try:
        idx = int(call.data.split("_")[1])
    except (ValueError, IndexError):
        await call.answer("Geçersiz", show_alert=True)
        return
    if 0 <= idx < len(DATA["channels"]):
        removed = DATA["channels"].pop(idx)
        save_data()
        await call.answer(f"✅ {removed['name']} silindi!", show_alert=True)
    await adm_view_channels(call)

# ============================================================
# PUAN VER
# ============================================================
@router.callback_query(F.data == "adm_add_points")
async def adm_add_points(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.add_points)
    await call.message.edit_text(
        f"{pe('➕')} <b>Puan Ver</b>\n\n"
        f"{pe('📝')} <i>Şu formatta gönder:</i>\n"
        f"<code>kullanıcı_id veya @kullanıcıadı|miktar</code>\n\n"
        f"{pe('💡')} Örnek: <code>123456789|100</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.add_points)
async def msg_add_points(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        if len(parts) != 2:
            raise ValueError
        target, amount = parts[0], int(parts[1])
    except Exception:
        await msg.answer(f"{pe('❌')} Hatalı format!")
        return
    await state.clear()
    uid = None
    if target.startswith("@"):
        uname = target[1:].lower()
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == uname:
                uid = k
                break
    elif target.isdigit():
        uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} Kullanıcı bulunamadı!", reply_markup=admin_panel_kb())
        return
    DATA["users"][uid]["points"] += amount
    save_data()
    u = DATA["users"][uid]
    try:
        await bot.send_message(
            int(uid),
            f"{pe('🎉')} <b>Puan Eklendi!</b>\n\n"
            f"{pe('💎')} <b>+{amount} puan</b> hesabına eklendi.\n"
            f"{pe('💰')} <b>Yeni Bakiye:</b> {u['points']}"
        )
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} <b>Puan eklendi!</b>\n\n"
        f"{pe('👤')} {u['name']}\n"
        f"{pe('💎')} Yeni: {u['points']}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# PUAN EKSİLT
# ============================================================
@router.callback_query(F.data == "adm_remove_points")
async def adm_remove_points(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.remove_points)
    await call.message.edit_text(
        f"{pe('➖')} <b>Puan Eksilt</b>\n\n"
        f"{pe('📝')} <i>Şu formatta gönder:</i>\n"
        f"<code>kullanıcı_id veya @kullanıcıadı|miktar</code>\n\n"
        f"{pe('💡')} Örnek: <code>123456789|50</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.remove_points)
async def msg_remove_points(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        if len(parts) != 2:
            raise ValueError
        target, amount = parts[0], int(parts[1])
    except Exception:
        await msg.answer(f"{pe('❌')} Hatalı format!")
        return
    await state.clear()
    uid = None
    if target.startswith("@"):
        uname = target[1:].lower()
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == uname:
                uid = k
                break
    elif target.isdigit():
        uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} Kullanıcı bulunamadı!", reply_markup=admin_panel_kb())
        return
    if DATA["users"][uid]["points"] < amount:
        DATA["users"][uid]["points"] = 0
    else:
        DATA["users"][uid]["points"] -= amount
    save_data()
    u = DATA["users"][uid]
    try:
        await bot.send_message(
            int(uid),
            f"{pe('➖')} <b>Puan Eksiltildi!</b>\n\n"
            f"{pe('💎')} <b>-{amount} puan</b> hesabından düşüldü.\n"
            f"{pe('💰')} <b>Yeni Bakiye:</b> {u['points']}"
        )
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} <b>Puan eksiltildi!</b>\n\n"
        f"{pe('👤')} {u['name']}\n"
        f"{pe('💎')} Yeni: {u['points']}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# PROMO KOD OLUŞTUR
# ============================================================
@router.callback_query(F.data == "adm_create_promo")
async def adm_create_promo(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_owner(call.from_user.id):
        return
    await state.set_state(AdminStates.create_promo_name)
    await call.message.edit_text(
        f"{pe('🎟')} <b>Promo Kod Oluştur - Adım 1/2</b>\n\n"
        f"{pe('📝')} <i>Lütfen promo kodun adını yaz:</i>\n\n"
        f"{pe('💡')} <b>Örnek:</b> <code>YENIYIL2024</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.create_promo_name)
async def msg_promo_name(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    code = (msg.text or "").strip().upper()
    if not code or len(code) < 3:
        await msg.answer(
            f"{pe('❌')} Kod en az 3 karakter olmalı!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("İptal", "admin_panel", style="danger", icon="❌")
            ]])
        )
        return
    if code in DATA["promo_codes"]:
        await msg.answer(
            f"{pe('❌')} Bu kod zaten mevcut!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("İptal", "admin_panel", style="danger", icon="❌")
            ]])
        )
        return
    await state.update_data(promo_name=code)
    await state.set_state(AdminStates.create_promo_amount)
    await msg.answer(
        f"{pe('🎟')} <b>Promo Kod Oluştur - Adım 2/2</b>\n\n"
        f"{pe('✅')} <b>Kod:</b> <code>{code}</code>\n\n"
        f"{pe('💎')} <i>Kaç puan vereceğini yaz:</i>\n\n"
        f"{pe('💡')} <b>Örnek:</b> <code>100</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.create_promo_amount)
async def msg_promo_amount(msg: Message, state: FSMContext):
    if not is_owner(msg.from_user.id):
        return
    try:
        amount = int((msg.text or "").strip())
        if amount <= 0:
            raise ValueError
    except Exception:
        await msg.answer(
            f"{pe('❌')} Geçerli bir puan miktarı yaz!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("İptal", "admin_panel", style="danger", icon="❌")
            ]])
        )
        return
    data = await state.get_data()
    code = data.get("promo_name")
    if not code:
        await state.clear()
        await msg.answer(f"{pe('❌')} Hata oluştu.", reply_markup=admin_panel_kb())
        return
    await state.clear()
    DATA["promo_codes"][code] = {
        "amount": amount, "used": False,
        "created_at": datetime.now().isoformat(),
        "created_by": msg.from_user.id,
    }
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Promo Kod Oluşturuldu!</b>\n\n"
        f"{pe('🎟')} <b>Kod:</b> <code>{code}</code>\n"
        f"{pe('💎')} <b>Puan:</b> {amount}\n"
        f"{pe('📅')} <b>Oluşturulma:</b> {fmt_time(datetime.now().isoformat())}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# ANTI FLOOD GUARD (ve bakım kontrolü)
# ============================================================
@router.message(F.text | F.photo | F.video | F.document | F.sticker)
async def anti_flood_guard(msg: Message):
    uid = msg.from_user.id

    # Bakım modu — admin değilse bakım mesajı gönder ve dur
    if is_maintenance() and not is_owner(uid):
        # /start yakalandıysa zaten yukarıda; ama başka mesajlar buraya düşer
        ensure_user(msg)
        await send_maintenance(msg)
        return

    if is_owner(uid):
        return

    u = DATA["users"].get(str(uid))
    if not u:
        return
    if u.get("banned"):
        await msg.answer(f"{pe('🚫')} <b>Banlısın, mesaj gönderemezsin.</b>")
        return
    if not u.get("anti_flood", True):
        return
    if check_flood(uid):
        await msg.answer(
            f"{pe('⛔')} <b>Çok hızlısın!</b>\n"
            f"{pe('⏳')} <i>Lütfen yavaşla.</i>"
        )

# ============================================================
# HELP
# ============================================================
@router.message(Command("help"))
async def cmd_help(msg: Message):
    if is_maintenance() and not is_owner(msg.from_user.id):
        await send_maintenance(msg)
        return
    await msg.answer(
        f"{pe('ℹ')} <b>Yardım</b>\n\n"
        f"{pe('🔹')} /start — Ana menü\n"
        f"{pe('🔹')} /help — Bu mesaj"
    )

# ============================================================
# ÇALIŞTIR — DÜZELTME: asyncio.run(main())
# ============================================================
async def main():
    print("🚀 Bot başlatılıyor...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        print("🧹 Webhook temizlendi, polling moduna geçildi.")
    except Exception as e:
        print(f"⚠️ Webhook silinirken hata (önemsiz): {e}")
    try:
        await bot.set_my_commands([
            BotCommand(command="start", description="Ana menü"),
            BotCommand(command="help", description="Yardım"),
        ])
    except Exception:
        pass
    print(f"✅ Bot hazır. Owner: {OWNER_ID}")
    print(f"📁 Veri dosyası: {DATA_FILE}")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

if __name__ == "__main__":
    asyncio.run(main())   # <-- DÜZELTİLDİ
