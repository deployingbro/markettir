import asyncio
import json
import os
import time
from datetime import datetime
from typing import Dict, List, Any, Callable, Awaitable

from aiogram import Bot, Dispatcher, F, Router, BaseMiddleware
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode, ChatMemberStatus
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    BotCommand, BufferedInputFile, TelegramObject, User
)
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

# ============================================================
# AYARLAR
# ============================================================
BOT_TOKEN = os.getenv("BOT_TOKEN", "8964768129:AAEn7UQ0wjZNNB-Ja6zbC1O1ppaWhZ8g030")
OWNER_ID = int(os.getenv("OWNER_ID", "8913966694"))
DATA_FILE = os.getenv("DATA_FILE", "market_data.json")

# ESKİ DB DOSYASININ ADI (Railway'e yüklediğin dosya ile aynı olmalı)
OLD_DB_FILE = os.getenv("OLD_DB_FILE", "karanlikmarket.db")

EXTRA_ADMINS = [int(x) for x in os.getenv("EXTRA_ADMINS", "").split(",") if x.strip().isdigit()]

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

def pe(e: str) -> str:
    eid = PE.get(e)
    return f'<tg-emoji emoji-id="{eid}">{e}</tg-emoji>' if eid else e

def rbtn(text: str, data: str = None, style: str = None,
         url: str = None, icon: str = None) -> InlineKeyboardButton:
    kw = {"text": text}
    if style:
        kw["style"] = style
    if icon and PE.get(icon):
        kw["icon_custom_emoji_id"] = PE[icon]
    if url:
        kw["url"] = url
    else:
        kw["callback_data"] = data
    return InlineKeyboardButton(**kw)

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
        "logs": [],
        "auto_replies": {},
        "coupons": {},
        "categories": [],
        "seen_users": [],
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

def add_log(action: str, user_id: int = None, detail: str = ""):
    DATA["logs"].append({
        "date": datetime.now().isoformat(),
        "action": action,
        "user_id": user_id,
        "detail": detail,
    })
    DATA["logs"] = DATA["logs"][-500:]
    save_data()

DATA = load_data()

# Kalıcı etkileşim seti
SEEN_USERS: set = set()
for _uid in DATA.get("seen_users", []):
    try:
        SEEN_USERS.add(int(_uid))
    except Exception:
        pass

# ============================================================
# ESKİ .DB DOSYASINI OTOMATİK İÇE AKTAR (STARTUP)
# ============================================================
def auto_import_old_db():
    """Bot başlarken eski .db dosyasını otomatik olarak okur ve kullanıcıları içe aktarır."""
    if not os.path.exists(OLD_DB_FILE):
        print(f"⚠️ Eski DB dosyası ({OLD_DB_FILE}) bulunamadı. İçe aktarma atlandı.")
        return
    
    print(f"🔄 Eski DB ({OLD_DB_FILE}) okunuyor, içe aktarılıyor...")
    try:
        with open(OLD_DB_FILE, "r", encoding="utf-8") as f:
            old_data = json.loads(f.read().strip())
            
        if "users" not in old_data:
            print("❌ Eski DB'de 'users' anahtarı yok.")
            return
            
        imported = 0
        updated = 0
        
        for uid_str, u_data in old_data["users"].items():
            try:
                uid_int = int(uid_str)
            except ValueError:
                continue
                
            uid_s = str(uid_int)
            SEEN_USERS.add(uid_int)  # Duyuru listesine ekle
            
            new_user = {
                "id": uid_int,
                "name": u_data.get("name", "") or f"User {uid_int}",
                "username": u_data.get("username", ""),
                "points": u_data.get("balance", 0),
                "refs": u_data.get("refs", 0),
                "joined": u_data.get("reg_date", datetime.now().isoformat()),
                "banned": u_data.get("is_banned", False),
                "anti_flood": True,
                "favorites": [],
                "history": [],
                "badges": [],
            }
            
            if uid_s in DATA["users"]:
                updated += 1
            else:
                DATA["users"][uid_s] = new_user
                imported += 1
                
            # Kalıcı seen_users listesine de ekle
            if uid_int not in DATA.setdefault("seen_users", []):
                DATA["seen_users"].append(uid_int)
                
        save_data()
        print(f"✅ Eski DB İçe Aktarıldı: {imported} yeni kişi, {updated} zaten var olan.")
        print(f"👀 Toplam etkileşim listesi: {len(SEEN_USERS)} kişi.")
        
        # Dosyayı yedekle ki bir daha okumasın (opsiyonel)
        os.rename(OLD_DB_FILE, OLD_DB_FILE + ".imported")
        print(f"📦 Dosya '{OLD_DB_FILE}.imported' olarak yeniden adlandırıldı (tekrar okunmasın diye).")
        
    except Exception as e:
        print(f"❌ İçe aktarma hatası: {e}")

# ============================================================
# BOT
# ============================================================
bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher(storage=MemoryStorage())
router = Router()
dp.include_router(router)

# ============================================================
# ETKİLEŞİM TAKİBİ (MIDDLEWARE)
# ============================================================
class InteractionTracker(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user: User = data.get("event_from_user")
        if user and not user.is_bot:
            SEEN_USERS.add(user.id)
            uid_s = str(user.id)
            is_new = uid_s not in DATA["users"]
            if is_new:
                DATA["users"][uid_s] = {
                    "id": user.id,
                    "name": user.full_name,
                    "username": user.username or "",
                    "points": 0,
                    "refs": 0,
                    "joined": datetime.now().isoformat(),
                    "banned": False,
                    "anti_flood": True,
                    "favorites": [],
                    "history": [],
                    "badges": [],
                }
                if user.id not in DATA.get("seen_users", []):
                    DATA.setdefault("seen_users", []).append(user.id)
                save_data()
                add_log("yeni_kullanıcı", user.id, user.full_name)
                try:
                    await bot.send_message(
                        OWNER_ID,
                        f"{pe('🆕')} <b>Yeni kullanıcı botla etkileşime girdi!</b>\n\n"
                        f"{pe('👤')} {user.full_name}\n"
                        f"{pe('🆔')} <code>{user.id}</code>\n"
                        f"{pe('🔗')} @{user.username or 'yok'}"
                    )
                except Exception:
                    pass
            else:
                DATA["users"][uid_s]["name"] = user.full_name
                DATA["users"][uid_s]["username"] = user.username or ""
                if user.id not in DATA.get("seen_users", []):
                    DATA.setdefault("seen_users", []).append(user.id)
                save_data()
        return await handler(event, data)

dp.message.middleware(InteractionTracker())
dp.callback_query.middleware(InteractionTracker())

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
    add_category = State()
    add_auto_reply_word = State()
    add_auto_reply_answer = State()
    create_coupon_code = State()
    create_coupon_percent = State()
    find_user = State()

class UserStates(StatesGroup):
    support = State()
    promo_code = State()
    coupon_code = State()
    search_product = State()

# ============================================================
# YARDIMCILAR
# ============================================================
def is_admin(uid: int) -> bool:
    return uid == OWNER_ID or uid in EXTRA_ADMINS

def is_owner(uid: int) -> bool:
    return uid == OWNER_ID

def is_banned(uid: int) -> bool:
    u = DATA["users"].get(str(uid))
    return bool(u and u.get("banned"))

def is_maintenance() -> bool:
    return bool(DATA.get("maintenance", False))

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
            "favorites": [],
            "history": [],
            "badges": [],
        }
        save_data()
    else:
        DATA["users"][uid]["name"] = msg.from_user.full_name
        DATA["users"][uid]["username"] = msg.from_user.username or ""
        save_data()

def add_history(uid: str, action: str, amount: int, detail: str = ""):
    if uid not in DATA["users"]:
        return
    DATA["users"][uid].setdefault("history", []).append({
        "date": datetime.now().isoformat(),
        "action": action,
        "amount": amount,
        "detail": detail,
    })
    DATA["users"][uid]["history"] = DATA["users"][uid]["history"][-100:]
    save_data()

def fmt_time(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).strftime("%d.%m.%Y %H:%M")
    except Exception:
        return "-"

def fmt_short(iso: str) -> str:
    try:
        return datetime.fromisoformat(iso).strftime("%d.%m %H:%M")
    except Exception:
        return "-"

def pick_greeting() -> str:
    h = datetime.now().hour
    if 5 <= h < 12: return "Günaydın"
    if 12 <= h < 18: return "İyi günler"
    if 18 <= h < 23: return "İyi akşamlar"
    return "İyi geceler"

def user_badges(u: dict) -> List[str]:
    badges = []
    pts = u.get("points", 0)
    refs = u.get("refs", 0)
    if pts >= 1000: badges.append("💎 Elmas")
    elif pts >= 500: badges.append("🥇 Altın")
    elif pts >= 100: badges.append("🥈 Gümüş")
    elif pts >= 10: badges.append("🥉 Bronz")
    if refs >= 10: badges.append("👑 Davetçi")
    if u.get("banned"): badges.append("🚫 Banlı")
    if not badges: badges.append("⭐ Yeni")
    return badges

# ============================================================
# DAVET
# ============================================================
async def process_pending_ref(uid: int, name: str):
    uid_s = str(uid)
    inviter = DATA["pending_refs"].pop(uid_s, None)
    if not inviter or uid_s in DATA["ref_map"]:
        return False
    inviter_s = str(inviter)
    if inviter_s not in DATA["users"] or inviter_s == uid_s:
        return False
    DATA["ref_map"][uid_s] = inviter
    DATA["users"][inviter_s]["points"] += 1
    DATA["users"][inviter_s]["refs"] += 1
    add_history(inviter_s, "referans", 1, f"{name} davet edildi")
    save_data()
    try:
        await bot.send_message(
            inviter,
            f"{pe('🎉')} <b>Davetin onaylandı!</b>\n\n"
            f"{pe('👤')} <b>{name}</b> senin linkinle geldi.\n"
            f"{pe('💎')} Hesabına <b>+1 puan</b> eklendi."
        )
    except Exception:
        pass
    return True

# ============================================================
# ANTI FLOOD
# ============================================================
FLOOD_WINDOW = 2.0
FLOOD_MAX = 5
_flood: Dict[int, List[float]] = {}

def check_flood(uid: int) -> bool:
    now = time.time()
    arr = _flood.setdefault(uid, [])
    arr[:] = [t for t in arr if now - t < FLOOD_WINDOW]
    arr.append(now)
    return len(arr) > FLOOD_MAX

# ============================================================
# KANAL KONTROL
# ============================================================
async def check_channels(uid: int) -> bool:
    if not DATA["channels"]:
        return True
    for ch in DATA["channels"]:
        try:
            chat_id_int = int(ch["chat_id"])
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
    b.row(
        rbtn("Liderlik", "leaderboard", style="primary", icon="📊"),
        rbtn("Favorilerim", "favorites", style="primary", icon="⭐"),
    )
    b.row(
        rbtn("Ürün Ara", "search", style="primary", icon="🔍"),
        rbtn("Kupon Kullan", "coupon", style="success", icon="🎫"),
    )
    b.row(rbtn("Puan Geçmişi", "history", style="primary", icon="📈"))
    if is_admin(uid):
        b.row(rbtn("Admin Paneli", "admin_panel", style="danger", icon="👑"))
    return b.as_markup()

async def send_main_menu(x, edit: bool = False):
    u = x.from_user
    text = (
        f"{pe('👋')} <b>{pick_greeting()}, {u.first_name or u.full_name}!</b>\n\n"
        f"{pe('🛒')} <i>Markete hoş geldin — puanların gerçek değere dönüşüyor.</i>\n"
        f"{pe('💎')} <i>Arkadaşlarını davet et, her davet için <b>+1 puan</b> kazan.</i>\n"
        f"{pe('🎁')} <i>Puanlarınla dilediğin ürünü al.</i>"
    )
    kb = main_menu_kb(u.id)
    if edit and isinstance(x, CallbackQuery):
        try:
            await x.message.edit_text(text, reply_markup=kb)
        except TelegramBadRequest:
            await x.message.answer(text, reply_markup=kb)
    else:
        await x.answer(text, reply_markup=kb)

MAINTENANCE_TEXT = (
    f"{pe('🔧')} <b>Bot Bakımda!</b>\n\n"
    f"{pe('⏳')} <i>Kısa süre içinde tekrar hizmetinizde olacağız.</i>\n"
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
            f"{pe('🚫')} <b>Hesabın kapatılmış.</b>\n\n"
            f"{pe('💬')} <i>Destek üzerinden admine ulaşabilirsin.</i>"
        )
        return

    if is_maintenance() and not is_admin(uid):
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

    if not is_admin(uid):
        if not await check_channels(uid):
            await msg.answer(
                f"{pe('🛑')} <b>Önce şu kanallara katıl!</b>\n\n"
                f"{pe('👇')} <i>Katıldıktan sonra devam et butonuna bas.</i>",
                reply_markup=await channels_kb()
            )
            return
        await process_pending_ref(uid, msg.from_user.full_name)

    await send_main_menu(msg)

@router.callback_query(F.data == "check_join")
async def cb_check_join(call: CallbackQuery):
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    if not is_admin(call.from_user.id):
        if not await check_channels(call.from_user.id):
            await call.answer("❌ Hâlâ eksik kanallar var!", show_alert=True)
            return
        await process_pending_ref(call.from_user.id, call.from_user.full_name)
    await call.answer("✅ Teşekkürler!")
    await send_main_menu(call, edit=True)

@router.callback_query(F.data == "main_menu")
async def cb_main(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await send_main_menu(call, edit=True)

# ============================================================
# PROFİL
# ============================================================
@router.callback_query(F.data == "profile")
async def cb_profile(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    u = DATA["users"].get(str(call.from_user.id))
    if not u:
        await call.answer("Seni bulamadım, /start yaz.", show_alert=True)
        return
    status = "Banlı 🚫" if u.get("banned") else "Aktif ✅"
    badges = " ".join(user_badges(u))
    text = (
        f"{pe('👤')} <b>Profilin</b>\n\n"
        f"{pe('🆔')} <b>ID:</b> <code>{u['id']}</code>\n"
        f"{pe('📝')} <b>Ad:</b> {u['name']}\n"
        f"{pe('🔗')} <b>Username:</b> @{u['username'] or 'yok'}\n"
        f"{pe('💎')} <b>Puan:</b> <code>{u['points']}</code>\n"
        f"{pe('👥')} <b>Davet:</b> <code>{u['refs']}</code>\n"
        f"{pe('📅')} <b>Katılım:</b> {fmt_time(u['joined'])}\n"
        f"{pe('🛡')} <b>Durum:</b> {status}\n"
        f"{pe('🏆')} <b>Rozetler:</b> {badges}"
    )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Puan Geçmişi", "history", style="primary", icon="📈"))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text(text, reply_markup=b.as_markup())

@router.callback_query(F.data == "history")
async def cb_history(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    uid = str(call.from_user.id)
    hist = DATA["users"].get(uid, {}).get("history", [])
    if not hist:
        await call.message.edit_text(
            f"{pe('📈')} <b>Henüz puan geçmişin yok.</b>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("Geri", "profile", style="primary", icon="🔙")
            ]])
        )
        return
    lines = [f"{pe('📈')} <b>Son 20 İşlem</b>\n"]
    for h in hist[-20:][::-1]:
        sign = "+" if h["amount"] > 0 else ""
        emoji = "🟢" if h["amount"] > 0 else "🔴"
        lines.append(
            f"{emoji} <b>{sign}{h['amount']}</b> — {h['action']}\n"
            f"   <i>{h.get('detail', '')}</i> • {fmt_short(h['date'])}"
        )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "profile", style="primary", icon="🔙"))
    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# REFERANS
# ============================================================
@router.callback_query(F.data == "reflink")
async def cb_reflink(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start={call.from_user.id}"
    u = DATA["users"].get(str(call.from_user.id), {})
    text = (
        f"{pe('🎁')} <b>Davet Linkin</b>\n\n"
        f"{pe('🔗')} <code>{link}</code>\n\n"
        f"{pe('💎')} <b>Puan:</b> {u.get('points', 0)}\n"
        f"{pe('👥')} <b>Davet:</b> {u.get('refs', 0)}\n\n"
        f"{pe('💡')} <i>Her davet = 1 puan.</i>"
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
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    if not DATA["products"]:
        await call.message.edit_text(
            f"{pe('📦')} <b>Raflar boş.</b>\n\n"
            f"{pe('⏳')} <i>Yakında yeni ürünler!</i>",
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
                f"{p['name']} — {p['price']} 💎 ({p['stock']})",
                f"buy_{p['id']}", style="success", icon="✅"
            ))
        else:
            b.row(rbtn(
                f"{p['name']} — {p['price']} 💎 (Tükendi)",
                f"buy_{p['id']}", style="danger", icon="❌"
            ))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text(
        f"{pe('🛒')} <b>Market</b>\n\n"
        f"{pe('💎')} <b>Bakiyen:</b> <code>{balance}</code>\n\n"
        f"{pe('👇')} <i>Ürün seç:</i>",
        reply_markup=b.as_markup()
    )

@router.callback_query(F.data.startswith("buy_"))
async def cb_buy(call: CallbackQuery):
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    try:
        pid = int(call.data.split("_")[1])
    except (ValueError, IndexError):
        await call.answer("Hata!", show_alert=True)
        return
    product = next((p for p in DATA["products"] if p["id"] == pid), None)
    if not product:
        await call.answer("Ürün yok.", show_alert=True)
        return
    u = DATA["users"].get(str(call.from_user.id))
    if not u:
        await call.answer("Tanımadım, /start yaz.", show_alert=True)
        return
    if product["stock"] <= 0:
        await call.answer("Tükendi!", show_alert=True)
        return
    if u["points"] < product["price"]:
        await call.answer(f"{product['price'] - u['points']} puan daha lazım!", show_alert=True)
        return

    product["stock"] -= 1
    u["points"] -= product["price"]
    add_history(str(u["id"]), "sipariş", -product["price"], product["name"])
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
    add_log("sipariş", u["id"], product["name"])

    await call.message.edit_text(
        f"{pe('✅')} <b>Sipariş alındı!</b>\n\n"
        f"{pe('📦')} <b>Ürün:</b> {product['name']}\n"
        f"{pe('💎')} <b>Ödenen:</b> {product['price']} puan\n"
        f"{pe('💰')} <b>Kalan:</b> {u['points']}\n"
        f"{pe('🆔')} <b>Sipariş No:</b> <code>#{order['id']}</code>\n\n"
        f"{pe('📢')} <i>Admin en kısa sürede iletişime geçecek.</i>",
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
            f"{pe('👤')} {order['user_name']}\n"
            f"{pe('🆔')} <code>{order['user_id']}</code>\n"
            f"{pe('📦')} {order['product']}\n"
            f"{pe('💎')} {order['price']} puan\n"
            f"{pe('🆔')} <code>#{order['id']}</code>",
            reply_markup=b.as_markup()
        )
    except Exception:
        pass
    await call.answer("✅ Sipariş alındı!")

@router.callback_query(F.data == "my_orders")
async def cb_my_orders(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    orders = [o for o in DATA["orders"] if o["user_id"] == call.from_user.id]
    if not orders:
        await call.message.edit_text(
            f"{pe('📦')} <b>Sipariş yok.</b>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("Geri", "main_menu", style="primary", icon="🔙")
            ]])
        )
        return
    st_map = {"beklemede": "⏳", "onaylandi": "✅", "reddedildi": "❌"}
    st_txt = {"beklemede": "Beklemede", "onaylandi": "Onaylandı", "reddedildi": "Reddedildi"}
    lines = [f"{pe('📦')} <b>Siparişlerin</b> ({len(orders)})\n"]
    for o in orders[-15:]:
        s = o.get("status", "beklemede")
        lines.append(
            f"\n{pe(st_map.get(s, '⏳'))} <b>{o['product']}</b>\n"
            f"   {pe('💎')} {o['price']} • {fmt_short(o['date'])}\n"
            f"   <i>{st_txt.get(s, '?')}</i>"
        )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text("\n".join(lines), reply_markup=b.as_markup())

# ============================================================
# FAVORİLER
# ============================================================
@router.callback_query(F.data == "favorites")
async def cb_favorites(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    u = DATA["users"].get(str(call.from_user.id), {})
    favs = u.get("favorites", [])
    if not favs:
        await call.message.edit_text(
            f"{pe('⭐')} <b>Favorin yok.</b>\n\n"
            f"{pe('💡')} <i>Markette ürün seçerken favorileyebilirsin.</i>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                rbtn("Geri", "main_menu", style="primary", icon="🔙")
            ]])
        )
        return
    b = InlineKeyboardBuilder()
    for pid in favs:
        p = next((x for x in DATA["products"] if x["id"] == pid), None)
        if p:
            b.row(rbtn(f"{p['name']} — {p['price']} 💎", f"buy_{pid}", style="success", icon="⭐"))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text(
        f"{pe('⭐')} <b>Favorilerim</b>\n",
        reply_markup=b.as_markup()
    )

# ============================================================
# ÜRÜN ARA
# ============================================================
@router.callback_query(F.data == "search")
async def cb_search(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await state.set_state(UserStates.search_product)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "main_menu", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🔍')} <b>Ürün Ara</b>\n\n"
        f"{pe('📝')} <i>Aramak istediğin kelimeyi yaz:</i>",
        reply_markup=b.as_markup()
    )

@router.message(UserStates.search_product)
async def msg_search(msg: Message, state: FSMContext):
    await state.clear()
    q = (msg.text or "").strip().lower()
    results = [p for p in DATA["products"] if q in p["name"].lower()]
    if not results:
        await msg.answer(
            f"{pe('❌')} <b>Sonuç bulunamadı.</b>",
            reply_markup=main_menu_kb(msg.from_user.id)
        )
        return
    b = InlineKeyboardBuilder()
    for p in results[:15]:
        icon = "✅" if p["stock"] > 0 else "❌"
        style = "success" if p["stock"] > 0 else "danger"
        b.row(rbtn(f"{p['name']} — {p['price']} 💎", f"buy_{p['id']}", style=style, icon=icon))
    b.row(rbtn("Ana Menü", "main_menu", style="primary", icon="🔙"))
    await msg.answer(
        f"{pe('🔍')} <b>{len(results)} sonuç bulundu</b>\n",
        reply_markup=b.as_markup()
    )

# ============================================================
# KUPON KULLAN
# ============================================================
@router.callback_query(F.data == "coupon")
async def cb_coupon(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await state.set_state(UserStates.coupon_code)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "main_menu", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🎫')} <b>Kupon Kodu</b>\n\n"
        f"{pe('📝')} <i>Kupon kodunu yaz:</i>",
        reply_markup=b.as_markup()
    )

@router.message(UserStates.coupon_code)
async def msg_coupon(msg: Message, state: FSMContext):
    await state.clear()
    code = (msg.text or "").strip().upper()
    uid = str(msg.from_user.id)
    if code not in DATA["coupons"]:
        await msg.answer(
            f"{pe('❌')} <b>Geçersiz kupon.</b>",
            reply_markup=main_menu_kb(msg.from_user.id)
        )
        return
    c = DATA["coupons"][code]
    if c.get("used"):
        await msg.answer(
            f"{pe('❌')} <b>Kupon kullanılmış.</b>",
            reply_markup=main_menu_kb(msg.from_user.id)
        )
        return
    c["used"] = True
    c["used_by"] = int(uid)
    bonus = c.get("bonus", 0)
    if bonus > 0:
        DATA["users"][uid]["points"] += bonus
        add_history(uid, "kupon", bonus, code)
    save_data()
    await msg.answer(
        f"{pe('🎉')} <b>Kupon kullanıldı!</b>\n\n"
        f"{pe('🎫')} {code}\n"
        f"{pe('💎')} +{bonus} puan",
        reply_markup=main_menu_kb(msg.from_user.id)
    )

# ============================================================
# LİDERLİK
# ============================================================
@router.callback_query(F.data == "leaderboard")
async def cb_leaderboard(call: CallbackQuery):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    users = list(DATA["users"].values())
    if not users:
        await call.answer("Kimse yok.", show_alert=True)
        return
    top = sorted(users, key=lambda x: x.get("points", 0), reverse=True)[:10]
    medals = ["🥇", "🥈", "🥉"]
    lines = [f"{pe('📊')} <b>Top 10 (Puan)</b>\n"]
    for i, u in enumerate(top, 1):
        p = medals[i-1] if i <= 3 else f"{i}."
        lines.append(f"{p} <b>{u['name'][:20]}</b> — {pe('💎')} {u['points']}")
    b = InlineKeyboardBuilder()
    b.row(rbtn("Davet Sıralaması", "leaderboard_refs", style="primary", icon="👥"))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text("\n".join(lines), reply_markup=b.as_markup())

@router.callback_query(F.data == "leaderboard_refs")
async def cb_leaderboard_refs(call: CallbackQuery):
    await call.answer()
    users = list(DATA["users"].values())
    top = sorted(users, key=lambda x: x.get("refs", 0), reverse=True)[:10]
    medals = ["🥇", "🥈", "🥉"]
    lines = [f"{pe('👥')} <b>Top 10 (Davet)</b>\n"]
    for i, u in enumerate(top, 1):
        p = medals[i-1] if i <= 3 else f"{i}."
        lines.append(f"{p} <b>{u['name'][:20]}</b> — {pe('👥')} {u['refs']}")
    b = InlineKeyboardBuilder()
    b.row(rbtn("Puan Sıralaması", "leaderboard", style="primary", icon="💎"))
    b.row(rbtn("Geri", "main_menu", style="primary", icon="🔙"))
    await call.message.edit_text("\n".join(lines), reply_markup=b.as_markup())

# ============================================================
# SİPARİŞ ONAY/RED
# ============================================================
@router.callback_query(F.data.startswith("order_ok_"))
async def cb_order_ok(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Yetkin yok", show_alert=True)
        return
    try:
        oid = int(call.data.split("_")[2])
    except (ValueError, IndexError):
        await call.answer("Geçersiz", show_alert=True)
        return
    order = next((o for o in DATA["orders"] if o.get("id") == oid), None)
    if not order:
        await call.answer("Yok", show_alert=True)
        return
    order["status"] = "onaylandi"
    save_data()
    add_log("sipariş_onay", order["user_id"], str(oid))
    await call.answer("✅ Onaylandı", show_alert=True)
    try:
        await bot.send_message(
            order["user_id"],
            f"{pe('🎉')} <b>Sipariş onaylandı!</b>\n\n"
            f"{pe('📦')} {order['product']}\n"
            f"{pe('🆔')} <code>#{order['id']}</code>"
        )
    except Exception:
        pass
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

@router.callback_query(F.data.startswith("order_no_"))
async def cb_order_no(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Yetkin yok", show_alert=True)
        return
    try:
        oid = int(call.data.split("_")[2])
    except (ValueError, IndexError):
        await call.answer("Geçersiz", show_alert=True)
        return
    order = next((o for o in DATA["orders"] if o.get("id") == oid), None)
    if not order:
        await call.answer("Yok", show_alert=True)
        return
    if order.get("status") == "reddedildi":
        await call.answer("Zaten reddedilmiş", show_alert=True)
        return
    order["status"] = "reddedildi"
    u = DATA["users"].get(str(order["user_id"]))
    if u:
        u["points"] += order["price"]
        add_history(str(order["user_id"]), "iade", order["price"], order["product"])
    prod = next((p for p in DATA["products"] if p["name"] == order["product"]), None)
    if prod:
        prod["stock"] += 1
    save_data()
    add_log("sipariş_red", order["user_id"], str(oid))
    await call.answer("❌ Reddedildi", show_alert=True)
    try:
        await bot.send_message(
            order["user_id"],
            f"{pe('❌')} <b>Sipariş reddedildi.</b>\n\n"
            f"{pe('📦')} {order['product']}\n"
            f"{pe('💎')} İade: {order['price']}"
        )
    except Exception:
        pass
    try:
        await call.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

# ============================================================
# PROMO
# ============================================================
@router.callback_query(F.data == "promo_code")
async def cb_promo(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await state.set_state(UserStates.promo_code)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "main_menu", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🎟')} <b>Promo Kod</b>\n\n"
        f"{pe('📝')} <i>Kodu yaz:</i>",
        reply_markup=b.as_markup()
    )

@router.message(UserStates.promo_code)
async def msg_promo(msg: Message, state: FSMContext):
    await state.clear()
    uid = str(msg.from_user.id)
    if uid not in DATA["users"]:
        ensure_user(msg)
    code = (msg.text or "").strip().upper()
    if code not in DATA["promo_codes"]:
        await msg.answer(f"{pe('❌')} <b>Geçersiz kod.</b>", reply_markup=main_menu_kb(msg.from_user.id))
        return
    promo = DATA["promo_codes"][code]
    if promo.get("used"):
        await msg.answer(f"{pe('❌')} <b>Kod kullanılmış.</b>", reply_markup=main_menu_kb(msg.from_user.id))
        return
    promo["used"] = True
    promo["used_by"] = int(uid)
    promo["used_at"] = datetime.now().isoformat()
    DATA["users"][uid]["points"] += promo["amount"]
    add_history(uid, "promo", promo["amount"], code)
    save_data()
    await msg.answer(
        f"{pe('🎉')} <b>Kod kullanıldı!</b>\n\n"
        f"{pe('🎟')} {code}\n"
        f"{pe('💎')} +{promo['amount']}\n"
        f"{pe('💰')} Bakiye: {DATA['users'][uid]['points']}",
        reply_markup=main_menu_kb(msg.from_user.id)
    )

# ============================================================
# DESTEK
# ============================================================
@router.callback_query(F.data == "support")
async def cb_support(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if is_maintenance() and not is_admin(call.from_user.id):
        await call.answer("Bot bakımda.", show_alert=True)
        return
    await state.set_state(UserStates.support)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "main_menu", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('💬')} <b>Destek</b>\n\n"
        f"{pe('📝')} <i>Sorununu yaz:</i>",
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
            f"{pe('💬')} <b>Destek</b>\n\n"
            f"{pe('👤')} {ticket['user_name']}\n"
            f"{pe('🆔')} <code>{ticket['user_id']}</code>\n\n"
            f"{pe('📝')} <blockquote>{text}</blockquote>",
            reply_markup=b.as_markup()
        )
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} <b>Mesaj ulaştı!</b>",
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
        rbtn("Kullanıcı Ara", "adm_find_user", style="primary", icon="🔍"),
    )
    b.row(
        rbtn("Zorunlu Kanal Ekle", "adm_add_channel", style="success", icon="📢"),
        rbtn("Kanalları Gör", "adm_view_channels", style="primary", icon="📋"),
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
        rbtn("Promo Oluştur", "adm_create_promo", style="success", icon="🎟"),
        rbtn("Kupon Oluştur", "adm_create_coupon", style="success", icon="🎫"),
    )
    b.row(
        rbtn("Kategori Ekle", "adm_add_category", style="success", icon="📁"),
        rbtn("Oto Cevap Ekle", "adm_add_auto_reply", style="primary", icon="🤖"),
    )
    maint_style = "danger" if not is_maintenance() else "success"
    maint_text = "Bakıma Al" if not is_maintenance() else "Bakımdan Çıkar"
    maint_icon = "🔧" if not is_maintenance() else "🚀"
    b.row(
        rbtn(maint_text, "adm_toggle_maintenance", style=maint_style, icon=maint_icon),
        rbtn("Duyuru Gönder", "adm_broadcast", style="success", icon="📢"),
    )
    b.row(
        rbtn("İstatistikler", "adm_stats", style="primary", icon="📊"),
        rbtn("Yedek İndir", "adm_backup", style="primary", icon="💾"),
    )
    b.row(rbtn("Logları Gör", "adm_logs", style="primary", icon="📜"))
    b.row(rbtn("Ana Menü", "main_menu", style="primary", icon="🔙"))
    return b.as_markup()

@router.callback_query(F.data == "admin_panel")
async def cb_admin(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        await call.answer("❌ Yetkin yok!", show_alert=True)
        return
    maint = "🟢 Açık" if not is_maintenance() else "🔴 Bakımda"
    text = (
        f"{pe('👑')} <b>Admin Paneli</b>\n\n"
        f"{pe('🔧')} <b>Bakım:</b> {maint}\n"
        f"{pe('👥')} <b>Kullanıcı:</b> {len(DATA['users'])}\n"
        f"{pe('📦')} <b>Ürün:</b> {len(DATA['products'])}\n"
        f"{pe('🛒')} <b>Sipariş:</b> {len(DATA['orders'])}\n\n"
        f"{pe('👇')} <b>İşlem seç:</b>"
    )
    await call.message.edit_text(text, reply_markup=admin_panel_kb())

# ============================================================
# BAKIM
# ============================================================
@router.callback_query(F.data == "adm_toggle_maintenance")
async def cb_toggle_maint(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        await call.answer("Yetkin yok", show_alert=True)
        return
    DATA["maintenance"] = not is_maintenance()
    save_data()
    add_log("bakım", call.from_user.id, "aç" if DATA["maintenance"] else "kapat")
    txt = "🔴 Bakım açıldı" if DATA["maintenance"] else "🟢 Bakım kapatıldı"
    await call.answer(txt, show_alert=True)
    await cb_admin(call)

# ============================================================
# DUYURU (OTOMATİK YÜKLENENLERLE BİRLİKTE)
# ============================================================
@router.callback_query(F.data == "adm_broadcast")
async def adm_broadcast(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.broadcast)

    target_count = len(set(list(DATA["users"].keys()) + [str(x) for x in SEEN_USERS]))

    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('📢')} <b>Duyuru</b>\n\n"
        f"{pe('👥')} <b>Hedef kitle:</b> {target_count} kişi\n"
        f"<i>(kayıtlı + otomatik içe aktarılan + etkileşime girmiş)</i>\n\n"
        f"{pe('📝')} <i>Mesajı yaz (HTML destekli):</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.broadcast)
async def msg_broadcast(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    text = msg.html_text if msg.text else (msg.html_caption or "")
    if not text:
        await msg.answer(f"{pe('❌')} Boş mesaj!")
        return
    await state.clear()

    user_ids_set = set()
    for k in DATA["users"].keys():
        try:
            user_ids_set.add(int(k))
        except Exception:
            pass
    user_ids_set.update(SEEN_USERS)

    try:
        me = await bot.get_me()
        user_ids_set.discard(me.id)
    except Exception:
        pass
    user_ids_set.discard(OWNER_ID)
    for a in EXTRA_ADMINS:
        user_ids_set.discard(a)

    user_ids = list(user_ids_set)
    total = len(user_ids)
    success = failed = 0

    status_msg = await msg.answer(
        f"{pe('📢')} <b>Gönderiliyor...</b>\n\n0 / {total}"
    )

    for i, uid in enumerate(user_ids, 1):
        try:
            await bot.send_message(
                uid, f"{pe('📢')} <b>Duyuru</b>\n\n{text}",
                disable_web_page_preview=True
            )
            success += 1
        except (TelegramForbiddenError, TelegramBadRequest):
            failed += 1
        except Exception:
            failed += 1
        if i % 25 == 0 or i == total:
            try:
                await status_msg.edit_text(
                    f"{pe('📢')} <b>Gönderiliyor...</b>\n\n"
                    f"{pe('⏳')} {i}/{total}\n"
                    f"{pe('✅')} {success}\n"
                    f"{pe('❌')} {failed}"
                )
            except Exception:
                pass
        await asyncio.sleep(0.05)

    await status_msg.edit_text(
        f"{pe('✅')} <b>Tamamlandı!</b>\n\n"
        f"{pe('👥')} {total}\n"
        f"{pe('✅')} {success}\n"
        f"{pe('❌')} {failed}\n"
        f"{pe('💾')} Toplam kayıtlı: {len(DATA['users'])}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# YEDEK İNDİR
# ============================================================
@router.callback_query(F.data == "adm_backup")
async def adm_backup(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    try:
        with open(DATA_FILE, "rb") as f:
            content = f.read()
        await call.message.answer_document(
            BufferedInputFile(content, filename=f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"),
            caption=f"{pe('💾')} <b>Yedek</b>"
        )
    except Exception as e:
        await call.answer(f"Hata: {e}", show_alert=True)

# ============================================================
# LOGLAR
# ============================================================
@router.callback_query(F.data == "adm_logs")
async def adm_logs(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    logs = DATA.get("logs", [])
    if not logs:
        await call.answer("Log yok.", show_alert=True)
        return
    lines = [f"{pe('📜')} <b>Son 30 Log</b>\n"]
    for l in logs[-30:][::-1]:
        lines.append(
            f"• <b>{l['action']}</b> {fmt_short(l['date'])}\n"
            f"   <i>{l.get('detail', '')}</i>"
        )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# KULLANICI ARA
# ============================================================
@router.callback_query(F.data == "adm_find_user")
async def adm_find_user(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.find_user)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🔍')} <b>Kullanıcı Ara</b>\n\n"
        f"{pe('📝')} <i>ID, @username veya isim yaz:</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.find_user)
async def msg_find_user(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    await state.clear()
    q = (msg.text or "").strip().lower()
    results = []
    for k, u in DATA["users"].items():
        if (q == k or q in u.get("name", "").lower() or q == u.get("username", "").lower()):
            results.append(u)
    if not results:
        await msg.answer(f"{pe('❌')} Bulunamadı!", reply_markup=admin_panel_kb())
        return
    lines = [f"{pe('🔍')} <b>{len(results)} sonuç</b>\n"]
    for u in results[:10]:
        lines.append(
            f"\n{pe('👤')} <b>{u['name']}</b>\n"
            f"   {pe('🆔')} <code>{u['id']}</code>\n"
            f"   {pe('💎')} {u['points']} • {pe('👥')} {u['refs']}"
        )
    await msg.answer("\n".join(lines), reply_markup=admin_panel_kb())

# ============================================================
# KUPON OLUŞTUR
# ============================================================
@router.callback_query(F.data == "adm_create_coupon")
async def adm_create_coupon(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.create_coupon_code)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🎫')} <b>Kupon Oluştur 1/2</b>\n\n"
        f"{pe('📝')} <i>Kupon kodu yaz:</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.create_coupon_code)
async def msg_coupon_code(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    code = (msg.text or "").strip().upper()
    if not code or len(code) < 3:
        await msg.answer(f"{pe('❌')} En az 3 karakter!")
        return
    if code in DATA["coupons"]:
        await msg.answer(f"{pe('❌')} Zaten var!")
        return
    await state.update_data(coupon_code=code)
    await state.set_state(AdminStates.create_coupon_percent)
    await msg.answer(
        f"{pe('🎫')} <b>Kupon Oluştur 2/2</b>\n\n"
        f"{pe('💎')} <i>Kaç puan bonus versin?</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.create_coupon_percent)
async def msg_coupon_percent(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        amt = int((msg.text or "").strip())
        if amt <= 0:
            raise ValueError
    except Exception:
        await msg.answer(f"{pe('❌')} Geçerli sayı!")
        return
    data = await state.get_data()
    code = data.get("coupon_code")
    await state.clear()
    DATA["coupons"][code] = {
        "bonus": amt, "used": False,
        "created_at": datetime.now().isoformat()
    }
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Kupon oluşturuldu!</b>\n\n"
        f"{pe('🎫')} {code}\n"
        f"{pe('💎')} +{amt} puan",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# KATEGORİ EKLE
# ============================================================
@router.callback_query(F.data == "adm_add_category")
async def adm_add_category(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.add_category)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('📁')} <b>Kategori Ekle</b>\n\n"
        f"{pe('📝')} <i>Kategori adı yaz:</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.add_category)
async def msg_add_category(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    name = (msg.text or "").strip()
    await state.clear()
    if not name:
        await msg.answer(f"{pe('❌')} Boş olamaz!")
        return
    if "categories" not in DATA:
        DATA["categories"] = []
    DATA["categories"].append(name)
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Kategori eklendi!</b>\n\n"
        f"{pe('📁')} {name}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# OTOMATİK CEVAP
# ============================================================
@router.callback_query(F.data == "adm_add_auto_reply")
async def adm_add_auto_reply(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.add_auto_reply_word)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🤖')} <b>Oto Cevap 1/2</b>\n\n"
        f"{pe('📝')} <i>Anahtar kelime yaz (küçük harf):</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.add_auto_reply_word)
async def msg_auto_word(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    word = (msg.text or "").strip().lower()
    if not word:
        await msg.answer(f"{pe('❌')} Boş!")
        return
    await state.update_data(ar_word=word)
    await state.set_state(AdminStates.add_auto_reply_answer)
    await msg.answer(
        f"{pe('🤖')} <b>Oto Cevap 2/2</b>\n\n"
        f"{pe('🔑')} Kelime: <code>{word}</code>\n"
        f"{pe('📝')} <i>Cevap yaz:</i>"
    )

@router.message(AdminStates.add_auto_reply_answer)
async def msg_auto_answer(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    answer = msg.text or msg.caption or ""
    data = await state.get_data()
    word = data.get("ar_word")
    await state.clear()
    if not word or not answer:
        await msg.answer(f"{pe('❌')} Hatalı!", reply_markup=admin_panel_kb())
        return
    if "auto_replies" not in DATA:
        DATA["auto_replies"] = {}
    DATA["auto_replies"][word] = answer
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Oto cevap eklendi!</b>\n\n"
        f"{pe('🔑')} {word}\n"
        f"{pe('💬')} {answer}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# İSTATİSTİK
# ============================================================
@router.callback_query(F.data == "adm_stats")
async def adm_stats(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    tu = len(DATA["users"])
    bu = sum(1 for u in DATA["users"].values() if u.get("banned"))
    tp = len(DATA["products"])
    to = len(DATA["orders"])
    po = sum(1 for o in DATA["orders"] if o.get("status", "beklemede") == "beklemede")
    ao = sum(1 for o in DATA["orders"] if o.get("status") == "onaylandi")
    ro = sum(1 for o in DATA["orders"] if o.get("status") == "reddedildi")
    pts = sum(u.get("points", 0) for u in DATA["users"].values())
    tpr = len(DATA["promo_codes"])
    upr = sum(1 for p in DATA["promo_codes"].values() if p.get("used"))
    ts = len(DATA["support_tickets"])
    pr = len(DATA["pending_refs"])
    tc = len(DATA.get("coupons", {}))
    maint = "🔴 Evet" if is_maintenance() else "🟢 Hayır"
    seen = len(SEEN_USERS)

    text = (
        f"{pe('📊')} <b>İstatistikler</b>\n\n"
        f"{pe('🔧')} <b>Bakım:</b> {maint}\n\n"
        f"{pe('👥')} <b>Kullanıcı:</b> {tu} (Banlı: {bu})\n"
        f"{pe('👀')} <b>Etkileşim:</b> {seen} kişi\n"
        f"{pe('💎')} <b>Toplam Puan:</b> {pts}\n"
        f"{pe('📦')} <b>Ürün:</b> {tp}\n"
        f"{pe('⏳')} <b>Bekleyen Davet:</b> {pr}\n\n"
        f"{pe('🛒')} <b>Sipariş:</b> {to}\n"
        f"   ⏳ {po} • ✅ {ao} • ❌ {ro}\n\n"
        f"{pe('🎟')} <b>Promo:</b> {tpr} (Kullanılan: {upr})\n"
        f"{pe('🎫')} <b>Kupon:</b> {tc}\n"
        f"{pe('💬')} <b>Destek:</b> {ts}"
    )
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# STOK
# ============================================================
@router.callback_query(F.data == "adm_update_stock")
async def adm_update_stock(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    if not DATA["products"]:
        await call.answer("Ürün yok!", show_alert=True)
        return
    await state.set_state(AdminStates.update_stock)
    await call.message.edit_text(
        f"{pe('🔄')} <b>Stok Güncelle</b>\n\n"
        f"{pe('📝')} <code>id|yeni_stok</code>\n\n" +
        "\n".join([f"<code>{p['id']}</code> - {p['name']} ({p['stock']})" for p in DATA["products"]]),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.update_stock)
async def msg_update_stock(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        pid, ns = int(parts[0]), int(parts[1])
        if ns < 0: raise ValueError
    except Exception:
        await msg.answer(f"{pe('❌')} Format: <code>1|50</code>")
        return
    await state.clear()
    product = next((p for p in DATA["products"] if p["id"] == pid), None)
    if not product:
        await msg.answer(f"{pe('❌')} Bulunamadı!", reply_markup=admin_panel_kb())
        return
    product["stock"] = ns
    save_data()
    await msg.answer(
        f"{pe('✅')} Stok: {ns}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# PROMO LİSTE
# ============================================================
@router.callback_query(F.data == "adm_list_promos")
async def adm_list_promos(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    if not DATA["promo_codes"]:
        await call.answer("Promo yok.", show_alert=True)
        return
    lines = [f"{pe('🎟')} <b>Promolar ({len(DATA['promo_codes'])})</b>\n"]
    for code, p in DATA["promo_codes"].items():
        st = "✅" if p.get("used") else "🟢"
        lines.append(f"\n{st} <code>{code}</code> — {p['amount']} puan")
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
    if not is_admin(call.from_user.id):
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
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.add_product)
    await call.message.edit_text(
        f"{pe('📦')} <b>Ürün Ekle</b>\n\n"
        f"{pe('📝')} <code>ad|stok|fiyat</code>\n\n"
        f"{pe('💡')} <code>Steam Kart|10|500</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.add_product)
async def msg_add_product(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        name, stock, price = parts[0], int(parts[1]), int(parts[2])
        if not name or stock < 0 or price <= 0: raise ValueError
    except Exception:
        await msg.answer(f"{pe('❌')} Format: <code>ad|stok|fiyat</code>")
        return
    await state.clear()
    pid = max([p["id"] for p in DATA["products"]], default=0) + 1
    DATA["products"].append({"id": pid, "name": name, "stock": stock, "price": price})
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Eklendi!</b>\n\n"
        f"{pe('📦')} {name}\n"
        f"{pe('📊')} {stock} adet\n"
        f"{pe('💎')} {price} puan",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# ÜRÜN ÇIKAR
# ============================================================
@router.callback_query(F.data == "adm_remove_product")
async def adm_remove_product(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    if not DATA["products"]:
        await call.answer("Ürün yok!", show_alert=True)
        return
    b = InlineKeyboardBuilder()
    for p in DATA["products"]:
        b.row(rbtn(f"{p['name']} ({p['stock']})", f"delprod_{p['id']}", style="danger", icon="🗑"))
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    await call.message.edit_text(
        f"{pe('🗑')} <b>Ürün Sil</b>\n\n{pe('👇')} <i>Seç:</i>",
        reply_markup=b.as_markup()
    )

@router.callback_query(F.data.startswith("delprod_"))
async def cb_del_product(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    try:
        pid = int(call.data.split("_")[1])
    except (ValueError, IndexError):
        await call.answer("Geçersiz", show_alert=True)
        return
    DATA["products"] = [p for p in DATA["products"] if p["id"] != pid]
    save_data()
    await call.answer("✅ Silindi!", show_alert=True)
    await call.message.edit_text(
        f"{pe('✅')} Silindi!",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# KULLANICI LİSTE
# ============================================================
@router.callback_query(F.data == "adm_users")
async def adm_users(call: CallbackQuery):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    users = DATA["users"]
    if not users:
        await call.answer("Kimse yok.", show_alert=True)
        return
    user_list = list(users.values())[:20]
    lines = [f"{pe('👥')} <b>Kullanıcılar ({len(users)})</b>\n"]
    for u in user_list:
        banned = " 🚫" if u.get("banned") else ""
        lines.append(
            f"\n{pe('👤')} <b>{u['name']}</b>{banned}\n"
            f"   {pe('🆔')} <code>{u['id']}</code> • {pe('💎')} {u['points']} • {pe('👥')} {u['refs']}"
        )
    if len(users) > 20:
        lines.append(f"\n{pe('💡')} <i>İlk 20. Toplam {len(users)}</i>")
    b = InlineKeyboardBuilder()
    b.row(rbtn("Geri", "admin_panel", style="primary", icon="🔙"))
    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."
    await call.message.edit_text(text, reply_markup=b.as_markup())

# ============================================================
# BAN
# ============================================================
@router.callback_query(F.data == "adm_ban")
async def adm_ban(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.ban_user)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('🚫')} <b>Banla</b>\n\n"
        f"{pe('📝')} <i>ID veya @username:</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.ban_user)
async def msg_ban(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    target = (msg.text or "").strip()
    await state.clear()
    uid = None
    if target.startswith("@"):
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == target[1:].lower():
                uid = k; break
    elif target.isdigit():
        uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} Bulunamadı!", reply_markup=admin_panel_kb())
        return
    DATA["users"][uid]["banned"] = True
    save_data()
    try:
        await bot.send_message(int(uid), f"{pe('🚫')} <b>Banlandın!</b>")
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} Banlandı: <code>{uid}</code>",
        reply_markup=admin_panel_kb()
    )

@router.callback_query(F.data == "adm_unban")
async def adm_unban(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.unban_user)
    b = InlineKeyboardBuilder()
    b.row(rbtn("İptal", "admin_panel", style="danger", icon="❌"))
    await call.message.edit_text(
        f"{pe('✅')} <b>Ban Kaldır</b>\n\n"
        f"{pe('📝')} <i>ID veya @username:</i>",
        reply_markup=b.as_markup()
    )

@router.message(AdminStates.unban_user)
async def msg_unban(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    target = (msg.text or "").strip()
    await state.clear()
    uid = None
    if target.startswith("@"):
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == target[1:].lower():
                uid = k; break
    elif target.isdigit():
        uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} Bulunamadı!", reply_markup=admin_panel_kb())
        return
    DATA["users"][uid]["banned"] = False
    save_data()
    try:
        await bot.send_message(int(uid), f"{pe('✅')} <b>Ban kaldırıldı!</b>")
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} Açıldı: <code>{uid}</code>",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# KANAL
# ============================================================
@router.callback_query(F.data == "adm_add_channel")
async def adm_add_channel(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.add_channel)
    await call.message.edit_text(
        f"{pe('📢')} <b>Kanal Ekle</b>\n\n"
        f"{pe('📝')} <code>link|isim|id|tür</code>\n\n"
        f"{pe('💡')} <code>https://t.me/k|K|-100123|kanal</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.add_channel)
async def msg_add_channel(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        link, name, chat_id, ctype = parts
        ctype = ctype.lower()
        if ctype not in ("kanal", "grup"): ctype = "kanal"
        int(chat_id)
    except Exception:
        await msg.answer(f"{pe('❌')} Format: <code>link|isim|id|tür</code>")
        return
    await state.clear()
    DATA["channels"].append({"link": link, "name": name, "chat_id": chat_id, "type": ctype})
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Kanal eklendi!</b>\n\n"
        f"{pe('📢')} {name}\n"
        f"{pe('🔗')} {link}\n"
        f"{pe('🆔')} <code>{chat_id}</code>",
        reply_markup=admin_panel_kb()
    )

@router.callback_query(F.data == "adm_view_channels")
async def adm_view_channels(call: CallbackQuery):
    if not is_admin(call.from_user.id):
        return
    if not DATA["channels"]:
        await call.answer("Kanal yok!", show_alert=True)
        return
    lines = [f"{pe('📢')} <b>Kanallar ({len(DATA['channels'])})</b>\n"]
    for ch in DATA["channels"]:
        lines.append(
            f"\n{pe('🔹')} <b>{ch['name']}</b> ({ch['type']})\n"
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
    if not is_admin(call.from_user.id):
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
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.add_points)
    await call.message.edit_text(
        f"{pe('➕')} <b>Puan Ver</b>\n\n"
        f"{pe('📝')} <code>id|miktar</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.add_points)
async def msg_add_points(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        target, amt = parts[0], int(parts[1])
    except Exception:
        await msg.answer(f"{pe('❌')} Format!")
        return
    await state.clear()
    uid = None
    if target.startswith("@"):
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == target[1:].lower():
                uid = k; break
    elif target.isdigit():
        uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} Bulunamadı!", reply_markup=admin_panel_kb())
        return
    DATA["users"][uid]["points"] += amt
    add_history(uid, "admin_ekle", amt, "admin verdi")
    save_data()
    try:
        await bot.send_message(int(uid), f"{pe('🎉')} +{amt} puan eklendi!")
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} Eklendi: {amt}\n{pe('💰')} Yeni: {DATA['users'][uid]['points']}",
        reply_markup=admin_panel_kb()
    )

@router.callback_query(F.data == "adm_remove_points")
async def adm_remove_points(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.remove_points)
    await call.message.edit_text(
        f"{pe('➖')} <b>Puan Eksilt</b>\n\n"
        f"{pe('📝')} <code>id|miktar</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.remove_points)
async def msg_remove_points(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        parts = [p.strip() for p in msg.text.split("|")]
        target, amt = parts[0], int(parts[1])
    except Exception:
        await msg.answer(f"{pe('❌')} Format!")
        return
    await state.clear()
    uid = None
    if target.startswith("@"):
        for k, u in DATA["users"].items():
            if u.get("username", "").lower() == target[1:].lower():
                uid = k; break
    elif target.isdigit():
        uid = target
    if not uid or uid not in DATA["users"]:
        await msg.answer(f"{pe('❌')} Bulunamadı!", reply_markup=admin_panel_kb())
        return
    if DATA["users"][uid]["points"] < amt:
        DATA["users"][uid]["points"] = 0
    else:
        DATA["users"][uid]["points"] -= amt
    add_history(uid, "admin_eksilt", -amt, "admin eksiltti")
    save_data()
    try:
        await bot.send_message(int(uid), f"{pe('➖')} -{amt} puan eksiltildi!")
    except Exception:
        pass
    await msg.answer(
        f"{pe('✅')} Eksiltildi: {amt}\n{pe('💰')} Yeni: {DATA['users'][uid]['points']}",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# PROMO OLUŞTUR
# ============================================================
@router.callback_query(F.data == "adm_create_promo")
async def adm_create_promo(call: CallbackQuery, state: FSMContext):
    await call.answer()
    if not is_admin(call.from_user.id):
        return
    await state.set_state(AdminStates.create_promo_name)
    await call.message.edit_text(
        f"{pe('🎟')} <b>Promo 1/2</b>\n\n"
        f"{pe('📝')} <i>Kod adı:</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.create_promo_name)
async def msg_promo_name(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    code = (msg.text or "").strip().upper()
    if not code or len(code) < 3:
        await msg.answer(f"{pe('❌')} En az 3 karakter!")
        return
    if code in DATA["promo_codes"]:
        await msg.answer(f"{pe('❌')} Zaten var!")
        return
    await state.update_data(promo_name=code)
    await state.set_state(AdminStates.create_promo_amount)
    await msg.answer(
        f"{pe('🎟')} <b>Promo 2/2</b>\n\n"
        f"{pe('✅')} Kod: <code>{code}</code>\n"
        f"{pe('💎')} <i>Kaç puan?</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            rbtn("İptal", "admin_panel", style="danger", icon="❌")
        ]])
    )

@router.message(AdminStates.create_promo_amount)
async def msg_promo_amount(msg: Message, state: FSMContext):
    if not is_admin(msg.from_user.id):
        return
    try:
        amt = int((msg.text or "").strip())
        if amt <= 0: raise ValueError
    except Exception:
        await msg.answer(f"{pe('❌')} Geçerli sayı!")
        return
    data = await state.get_data()
    code = data.get("promo_name")
    await state.clear()
    if not code:
        await msg.answer(f"{pe('❌')} Hata", reply_markup=admin_panel_kb())
        return
    DATA["promo_codes"][code] = {
        "amount": amt, "used": False,
        "created_at": datetime.now().isoformat(),
        "created_by": msg.from_user.id,
    }
    save_data()
    await msg.answer(
        f"{pe('✅')} <b>Promo oluşturuldu!</b>\n\n"
        f"{pe('🎟')} {code}\n"
        f"{pe('💎')} {amt} puan",
        reply_markup=admin_panel_kb()
    )

# ============================================================
# OTOMATİK CEVAP KONTROLÜ (fallback)
# ============================================================
@router.message(F.text | F.photo | F.video | F.document | F.sticker)
async def fallback_handler(msg: Message):
    uid = msg.from_user.id

    if is_maintenance() and not is_admin(uid):
        ensure_user(msg)
        await send_maintenance(msg)
        return

    if is_banned(uid):
        await msg.answer(f"{pe('🚫')} <b>Banlısın.</b>")
        return

    if is_admin(uid):
        return

    u = DATA["users"].get(str(uid))
    if not u:
        ensure_user(msg)
        return

    if check_flood(uid):
        await msg.answer(f"{pe('⛔')} <b>Yavaşla!</b>")
        return

    text = (msg.text or "").lower()
    for word, answer in DATA.get("auto_replies", {}).items():
        if word in text:
            await msg.answer(answer)
            return

# ============================================================
# HELP
# ============================================================
@router.message(Command("help"))
async def cmd_help(msg: Message):
    if is_maintenance() and not is_admin(msg.from_user.id):
        await send_maintenance(msg)
        return
    await msg.answer(
        f"{pe('ℹ')} <b>Yardım</b>\n\n"
        f"{pe('🔹')} /start — Ana menü\n"
        f"{pe('🔹')} /help — Bu mesaj"
    )

# ============================================================
# ÇALIŞTIR
# ============================================================
async def main():
    print("🚀 Başlatılıyor...")
    
    # 1. ÖNCE ESKİ DB'Yİ OTOMATİK İÇE AKTAR
    auto_import_old_db()
    
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        print("🧹 Webhook temizlendi.")
    except Exception as e:
        print(f"⚠️ {e}")
    try:
        await bot.set_my_commands([
            BotCommand(command="start", description="Ana menü"),
            BotCommand(command="help", description="Yardım"),
        ])
    except Exception:
        pass
    print(f"✅ Hazır. Owner: {OWNER_ID}")
    print(f"👀 Toplam etkileşim/kayıtlı: {len(SEEN_USERS)} kişi")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

if __name__ == "__main__":
    asyncio.run(main())
