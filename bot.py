
import time
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "YOUR_BOT_TOKEN"
ALLOWED_USER_ID = 0

API = "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json"

LINK_1 = "https://t.me/+MueKoe9-4fs5ODI1"
LINK_2 = "https://t.me/+aK5hvZvdiNJlOTI1"

BUTTON_TEXT_1 = "Join Channel 1"
BUTTON_TEXT_2 = "Join Channel 2"
BOT_USERNAME = "@Money_bhai9_auto_bot"

WIN_STICKER = ""
LOSS_STICKER = ""
JACKPOT_STICKER = ""

LEVEL_MULT = {1: "1x", 2: "2x", 3: "3x", 4: "4x"}

state = {
    "last_p": None,
    "next_p": None,
    "target_nums": [],
    "level": 1,
    "subscribers": set(),
}

def is_owner(update: Update) -> bool:
    if ALLOWED_USER_ID == 0:
        return True
    return update.effective_user.id == ALLOWED_USER_ID

def compute_next(data_list):
    last5 = ["BIG" if int(x["number"]) >= 5 else "SMALL" for x in data_list[:5]]
    last_nums = [int(x["number"]) for x in data_list[:5]]

    if last5[0] == last5[1] == last5[2]:
        next_p = last5[0]
        mode = "𝗦𝗘𝗤𝗨𝗘𝗡𝗖𝗘 𝗟𝗢𝗖𝗞"
    else:
        next_p = "SMALL" if last5[0] == "BIG" else "BIG"
        mode = "𝗢𝗙𝗙𝗦𝗘𝗧 𝗧𝗥𝗔𝗖𝗞"

    total = sum(last_nums)
    if next_p == "BIG":
        target_nums = [0, 2] if total > 20 else [1, 3]
    else:
        target_nums = [7, 9] if total < 25 else [6, 8]

    return next_p, mode, target_nums

def get_buttons():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(BUTTON_TEXT_1, url=LINK_1),
            InlineKeyboardButton(BUTTON_TEXT_2, url=LINK_2),
        ]
    ])

async def send_all(context: ContextTypes.DEFAULT_TYPE, text: str, with_buttons: bool = True):
    reply_markup = get_buttons() if with_buttons else None
    for chat_id in list(state["subscribers"]):
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="HTML",
                reply_markup=reply_markup,
            )
        except Exception:
            pass

async def send_sticker_all(context: ContextTypes.DEFAULT_TYPE, sticker_id: str):
    if not sticker_id:
        return
    for chat_id in list(state["subscribers"]):
        try:
            await context.bot.send_sticker(chat_id=chat_id, sticker=sticker_id)
        except Exception:
            pass

async def check_api(context: ContextTypes.DEFAULT_TYPE):
    if not state["subscribers"]:
        return
    try:
        r = requests.get(f"{API}?t={int(time.time() * 1000)}", timeout=8)
        data_list = r.json()["data"]["list"]
        top = data_list[0]
        p = str(top["issueNumber"])
        num = int(top["number"])
    except Exception:
        return

    if state["last_p"] == p:
        return

    actual = "BIG" if num >= 5 else "SMALL"

    if state["next_p"] and state["last_p"]:
        if num in state["target_nums"]:
            title = "👑 <b>𝗝𝗔𝗖𝗞𝗣𝗢𝗧 𝗦𝗜𝗚𝗡𝗔𝗟!</b> 🔥"
            sticker_to_send = JACKPOT_STICKER
            state["level"] = 1
        elif state["next_p"] == actual:
            title = "✅ <b>𝗪𝗜𝗡 𝗦𝗜𝗚𝗡𝗔𝗟!</b> ✨"
            sticker_to_send = WIN_STICKER
            state["level"] = 1
        else:
            title = "❌ <b>𝗟𝗢𝗦𝗦</b>"
            sticker_to_send = LOSS_STICKER
            state["level"] = state["level"] + 1 if state["level"] < 4 else 1

        res_text = (
            f"{title}\n"
            f"🆔 <code>{p}</code>\n"
            f"🔢 Actual: <b>{num} ({actual})</b>"
        )
        await send_sticker_all(context, sticker_to_send)
        await send_all(context, res_text, with_buttons=False)

    state["last_p"] = p
    next_p, mode, target_nums = compute_next(data_list)
    state["next_p"] = next_p
    state["target_nums"] = target_nums
    next_period = int(p) + 1
    size_text = "🟢 𝗕𝗜𝗚" if next_p == "BIG" else "🔴 𝗦𝗠𝗔𝗟𝗟"
    mult = LEVEL_MULT.get(state["level"], "1x")

    sig_text = (
        "━━━━━━━━━━━━━━━━━━━━━━━\n"
        "   🎯 𝗠𝗢𝗡𝗘𝗬 𝗕𝗛𝗔𝗜 𝟵 𝗣𝗥𝗢 🎯\n"
        "     🔥 𝗟𝗜𝗩𝗘 𝗦𝗜𝗚𝗡𝗔𝗟 🔥\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎮 𝗚𝗔𝗠𝗘       ->  𝗪𝗜𝗡𝗚𝗢 𝟯𝟬 𝗦𝗘𝗖\n"
        f"🆔 𝗣𝗘𝗥𝗜𝗢𝗗     ->  <code>{next_period}</code>\n\n"
        f"🔢 𝗡𝗨𝗠𝗕𝗘𝗥    ->  [{target_nums[0]}] , [{target_nums[1]}]\n"
        f"📏 𝗦𝗜𝗭𝗘      ->  {size_text}\n\n"
        f"⚙️ 𝗠𝗢𝗗𝗘      ->  {mode}\n"
        f"⚡ 𝗦𝗧𝗔𝗞𝗘 𝗠𝗨𝗟𝗧 ->  {mult}\n"
        f"BOT. {BOT_USERNAME}\n"
        "━━━━━━━━━━━━━━━━━━━━━━━"
    )
    await send_all(context, sig_text, with_buttons=True)

async def get_sticker_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    sticker_id = update.message.sticker.file_id
    await update.message.reply_text(
        f"Aa sticker nu ID:\n<code>{sticker_id}</code>",
        parse_mode="HTML",
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Tamaro User ID:\n<code>{update.effective_user.id}</code>",
        parse_mode="HTML",
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        await update.message.reply_text("⛔ Yeh private bot hai. Aap ise use nahi kar sakte.")
        return
    state["subscribers"].add(update.effective_chat.id)
    await update.message.reply_text("Auto updates ON ho gaye! Band karva mate /stop moklo.")

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    state["subscribers"].discard(update.effective_chat.id)
    await update.message.reply_text("Auto updates band karva ma aavya.")

app = Application Builder().token(TOKEN).job_qu eue(JobQueue()).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("stop", stop))
app.add_handler(CommandHandler("myid", myid))
app.add_handler(MessageHandler(filters.Sticker.ALL, get_sticker_id))
app.job_queue.run_repeating(check_api, interval=3, first=1)
app.run_polling()
import time
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "YOUR_BOT_TOKEN"
ALLOWED_USER_ID = 0

API = "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json"

LINK_1 = "https://t.me/+MueKoe9-4fs5ODI1"
LINK_2 = "https://t.me/+aK5hvZvdiNJlOTI1"

BUTTON_TEXT_1 = "Join Channel 1"
BUTTON_TEXT_2 = "Join Channel 2"
BOT_USERNAME = "@Money_bhai9_auto_bot"

WIN_STICKER = ""
LOSS_STICKER = ""
JACKPOT_STICKER = ""

LEVEL_MULT = {1: "1x", 2: "2x", 3: "3x", 4: "4x"}

state = {
    "last_p": None,
    "next_p": None,
    "target_nums": [],
    "level": 1,
    "subscribers": set(),
}

def is_owner(update: Update) -> bool:
    if ALLOWED_USER_ID == 0:
        return True
    return update.effective_user.id == ALLOWED_USER_ID

def compute_next(data_list):
    last5 = ["BIG" if int(x["number"]) >= 5 else "SMALL" for x in data_list[:5]]
    last_nums = [int(x["number"]) for x in data_list[:5]]

    if last5[0] == last5[1] == last5[2]:
        next_p = last5[0]
        mode = "𝗦𝗘𝗤𝗨𝗘𝗡𝗖𝗘 𝗟𝗢𝗖𝗞"
    else:
        next_p = "SMALL" if last5[0] == "BIG" else "BIG"
        mode = "𝗢𝗙𝗙𝗦𝗘𝗧 𝗧𝗥𝗔𝗖𝗞"

    total = sum(last_nums)
    if next_p == "BIG":
        target_nums = [0, 2] if total > 20 else [1, 3]
    else:
        target_nums = [7, 9] if total < 25 else [6, 8]

    return next_p, mode, target_nums

def get_buttons():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(BUTTON_TEXT_1, url=LINK_1),
            InlineKeyboardButton(BUTTON_TEXT_2, url=LINK_2),
        ]
    ])

async def send_all(context: ContextTypes.DEFAULT_TYPE, text: str, with_buttons: bool = True):
    reply_markup = get_buttons() if with_buttons else None
    for chat_id in list(state["subscribers"]):
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode="HTML",
                reply_markup=reply_markup,
            )
        except Exception:
            pass

async def send_sticker_all(context: ContextTypes.DEFAULT_TYPE, sticker_id: str):
    if not sticker_id:
        return
    for chat_id in list(state["subscribers"]):
        try:
            await context.bot.send_sticker(chat_id=chat_id, sticker=sticker_id)
        except Exception:
            pass

async def check_api(context: ContextTypes.DEFAULT_TYPE):
    if not state["subscribers"]:
        return
    try:
        r = requests.get(f"{API}?t={int(time.time() * 1000)}", timeout=8)
        data_list = r.json()["data"]["list"]
        top = data_list[0]
        p = str(top["issueNumber"])
        num = int(top["number"])
    except Exception:
        return

    if state["last_p"] == p:
        return

    actual = "BIG" if num >= 5 else "SMALL"

    if state["next_p"] and state["last_p"]:
        if num in state["target_nums"]:
            title = "👑 <b>𝗝𝗔𝗖𝗞𝗣𝗢𝗧 𝗦𝗜𝗚𝗡𝗔𝗟!</b> 🔥"
            sticker_to_send = JACKPOT_STICKER
            state["level"] = 1
        elif state["next_p"] == actual:
            title = "✅ <b>𝗪𝗜𝗡 𝗦𝗜𝗚𝗡𝗔𝗟!</b> ✨"
            sticker_to_send = WIN_STICKER
            state["level"] = 1
        else:
            title = "❌ <b>𝗟𝗢𝗦𝗦</b>"
            sticker_to_send = LOSS_STICKER
            state["level"] = state["level"] + 1 if state["level"] < 4 else 1

        res_text = (
            f"{title}\n"
            f"🆔 <code>{p}</code>\n"
            f"🔢 Actual: <b>{num} ({actual})</b>"
        )
        await send_sticker_all(context, sticker_to_send)
        await send_all(context, res_text, with_buttons=False)

    state["last_p"] = p
    next_p, mode, target_nums = compute_next(data_list)
    state["next_p"] = next_p
    state["target_nums"] = target_nums
    next_period = int(p) + 1
    size_text = "🟢 𝗕𝗜𝗚" if next_p == "BIG" else "🔴 𝗦𝗠𝗔𝗟𝗟"
    mult = LEVEL_MULT.get(state["level"], "1x")

    sig_text = (
        "━━━━━━━━━━━━━━━━━━━━━━━\n"
        "   🎯 𝗠𝗢𝗡𝗘𝗬 𝗕𝗛𝗔𝗜 𝟵 𝗣𝗥𝗢 🎯\n"
        "     🔥 𝗟𝗜𝗩𝗘 𝗦𝗜𝗚𝗡𝗔𝗟 🔥\n"
        "━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🎮 𝗚𝗔𝗠𝗘       ->  𝗪𝗜𝗡𝗚𝗢 𝟯𝟬 𝗦𝗘𝗖\n"
        f"🆔 𝗣𝗘𝗥𝗜𝗢𝗗     ->  <code>{next_period}</code>\n\n"
        f"🔢 𝗡𝗨𝗠𝗕𝗘𝗥    ->  [{target_nums[0]}] , [{target_nums[1]}]\n"
        f"📏 𝗦𝗜𝗭𝗘      ->  {size_text}\n\n"
        f"⚙️ 𝗠𝗢𝗗𝗘      ->  {mode}\n"
        f"⚡ 𝗦𝗧𝗔𝗞𝗘 𝗠𝗨𝗟𝗧 ->  {mult}\n"
        f"BOT. {BOT_USERNAME}\n"
        "━━━━━━━━━━━━━━━━━━━━━━━"
    )
    await send_all(context, sig_text, with_buttons=True)

async def get_sticker_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    sticker_id = update.message.sticker.file_id
    await update.message.reply_text(
        f"Aa sticker nu ID:\n<code>{sticker_id}</code>",
        parse_mode="HTML",
    )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Tamaro User ID:\n<code>{update.effective_user.id}</code>",
        parse_mode="HTML",
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        await update.message.reply_text("⛔ Yeh private bot hai. Aap ise use nahi kar sakte.")
        return
    state["subscribers"].add(update.effective_chat.id)
    await update.message.reply_text("Auto updates ON ho gaye! Band karva mate /stop moklo.")

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update):
        return
    state["subscribers"].discard(update.effective_chat.id)
    await update.message.reply_text("Auto updates band karva ma aavya.")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("stop", stop))
app.add_handler(CommandHandler("myid", myid))
app.add_handler(MessageHandler(filters.Sticker.ALL, get_sticker_id))
app.job_queue.run_repeating(check_api, interval=3, first=1)
app.run_polling()
