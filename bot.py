# bot.py
import os
import threading
import time
from typing import Dict, Set

from flask import Flask
from telegram import Update
from telegram.ext import Updater, CommandHandler, CallbackContext

import engine
import panel

# ------------ CONFIG ------------ #
BOT_TOKEN = "8517864730:AAE0pi1_dOvVoemH4quozfFb5CkuzN0UDgY"  # yahan apna real token daalna


# ------------ GLOBAL STATE ------------ #
active_chats: Set[int] = set()
period_counter: int = 1

auto_mode: str = "random"          # "random" or "fixed_next"
auto_overrides: Dict[str, str] = {}    # next AUTO round
single_overrides: Dict[str, str] = {}  # next SINGLE commands

state_lock = threading.Lock()


# ------------ PANEL CALLBACK ------------ #
def set_fixed_from_panel(target: str, overrides: Dict[str, str]) -> None:
    """
    panel.py se call hota hai.

    target:
      "auto"   -> next 60-sec combined result
      "single" -> next manual commands
    """
    global auto_mode, auto_overrides, single_overrides
    with state_lock:
        if target == "auto":
            if overrides:
                auto_mode = "fixed_next"
                auto_overrides = dict(overrides)
            else:
                auto_mode = "random"
                auto_overrides = {}
        else:
            single_overrides = dict(overrides)
    print(
        f"[PANEL] target={target}, auto_mode={auto_mode}, "
        f"auto_overrides={auto_overrides}, single_overrides={single_overrides}"
    )


# ------------ FLASK + PANEL ------------ #
flask_app = Flask(__name__)
flask_app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-this-secret")
panel.init_panel(set_fixed_from_panel)
flask_app.register_blueprint(panel.admin_bp)


@flask_app.route("/")
def home():
    # Panel URL ko yaha show nahi karte
    return "Fun Result Bot is running."


def run_flask():
    port = int(os.getenv("PORT", "5000"))
    print(f"[FLASK] Panel running on port {port}")
    flask_app.run(host="0.0.0.0", port=port)


# ------------ TELEGRAM TEXTS ------------ #

START_TEXT = (
    "🎰 PREDICTION KING – Auto 60 Sec Fun Result System\n\n"
    "🕹 Available Game Commands:\n"
    "🎨 /wingo\n"
    "🎲 /k3\n"
    "🐉 /dragontiger\n"
    "🏴‍☠️ /brawlpirates\n"
    "🔢 /5d\n"
    "🎨 /colorgame\n"
    "⚽ /footballfiesta\n"
    "🎲 /dice\n"
    "🪙 /coinflip\n"
    "🏀 /basketball\n\n"
    "🔧 Controls:\n"
    "📌 /join → Auto fun results ON (group + personal dono me)\n"
    "📌 /unjoin → Auto fun results OFF\n\n"
    "⏳ Timing:\n"
    "Har 60 second – Countdown: 5 → 1 (text) → phir full 10-game result message 🏁\n\n"
    "⚠ Note:\n"
    "Ye bot sirf random fun simulator hai (no real money / prediction)."
)


def start_cmd(update: Update, context: CallbackContext):
    update.message.reply_text(START_TEXT)


def join_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        active_chats.add(chat_id)
    update.message.reply_text(
        "✅ Auto fun mode ON.\nHar 60 second me countdown + combined fun results aayenge."
    )


def unjoin_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        if chat_id in active_chats:
            active_chats.remove(chat_id)
            update.message.reply_text("🛑 Auto fun mode OFF kar diya gaya.")
        else:
            update.message.reply_text("ℹ️ Is chat me auto mode already OFF hai.")


# ------------ SINGLE COMMAND HANDLERS ------------ #

def _single_result(game_key: str) -> str:
    """Helper: ek game ka random result (without override)."""
    res = engine.generate_results_for_games()
    return res[game_key]


def wingo_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("WINGO", None)
    result = override if override else _single_result("WINGO")
    context.bot.send_message(chat_id=chat_id, text=f"🎨 Wingo → {result}")


def k3_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("K3", None)
    result = override if override else _single_result("K3")
    context.bot.send_message(chat_id=chat_id, text=f"K3 🎲 RESULT = {result}")


def dragontiger_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("DRAGONTIGER", None)
    result = override if override else _single_result("DRAGONTIGER")
    context.bot.send_message(chat_id=chat_id, text=f"🐉 Dragon vs Tiger → {result}")


def brawlpirates_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("BRAWLPIRATES", None)
    result = override if override else _single_result("BRAWLPIRATES")
    context.bot.send_message(chat_id=chat_id, text=f"🏴‍☠️ Brawl Pirates → {result}")


def fived_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("FIVED", None)
    result = override if override else _single_result("FIVED")
    context.bot.send_message(chat_id=chat_id, text=f"🔢 5D → {result}")


def colorgame_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("COLORGAME", None)
    result = override if override else _single_result("COLORGAME")
    context.bot.send_message(chat_id=chat_id, text=f"🎨 Color Game → {result}")


def footballfiesta_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("FOOTBALL", None)
    result = override if override else _single_result("FOOTBALL")
    context.bot.send_message(chat_id=chat_id, text=result)


def dice_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("DICE", None)
    result = override if override else _single_result("DICE")
    context.bot.send_message(chat_id=chat_id, text=f"DICE 🎲 RESULT = {result}")


def coinflip_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("COINFLIP", None)
    result = override if override else _single_result("COINFLIP")
    context.bot.send_message(chat_id=chat_id, text=f"🪙 Coin Flip → {result}")


def basketball_cmd(update: Update, context: CallbackContext):
    chat_id = update.effective_chat.id
    with state_lock:
        override = single_overrides.pop("BASKETBALL", None)
    result = override if override else _single_result("BASKETBALL")
    context.bot.send_message(chat_id=chat_id, text=result)


# ------------ AUTO 60-SEC LOOP ------------ #

def prediction_loop(updater: Updater):
    """Har 60 sec pe sab active chats me countdown + combined results."""
    global period_counter, auto_mode, auto_overrides
    bot = updater.bot

    while True:
        time.sleep(3)
        with state_lock:
            chats = list(active_chats)

        if not chats:
            time.sleep(5)
            continue

        # Countdown: 5 → 1 (style 2)
        for n in [5, 4, 3, 2, 1]:
            text = f"Countdown: {n}"
            for chat_id in chats:
                try:
                    bot.send_message(chat_id=chat_id, text=text)
                except Exception as e:
                    print(f"[ERROR] countdown send fail chat {chat_id}: {e}")
            time.sleep(1)

        # Overrides + period number
        with state_lock:
            if auto_mode == "fixed_next":
                overrides_to_use = dict(auto_overrides)
                auto_overrides = {}
                auto_mode = "random"
            else:
                overrides_to_use = {}
            period = period_counter
            period_counter += 1

        try:
            results = engine.generate_results_for_games(overrides_to_use)
            msg = engine.format_results_message(period, results)
        except Exception as e:
            msg = f"❌ Error generating fun results: {e}"
            print("[ERROR] while generating fun results:", e)

        for chat_id in chats:
            try:
                bot.send_message(chat_id=chat_id, text=msg)
            except Exception as e:
                print(f"[ERROR] send fun result chat {chat_id}: {e}")

        time.sleep(60)


# ------------ MAIN ------------ #

def main():
    global BOT_TOKEN
    env_token = os.getenv("BOT_TOKEN")
    if env_token:
        BOT_TOKEN = env_token

    if not BOT_TOKEN or "********" in BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN set nahi hai. bot.py me BOT_TOKEN ko apne real Telegram bot token se replace karo "
            "ya environment variable BOT_TOKEN set karo."
        )

    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    # Basic commands
    dp.add_handler(CommandHandler("start", start_cmd))
    dp.add_handler(CommandHandler("join", join_cmd))
    dp.add_handler(CommandHandler("unjoin", unjoin_cmd))

    # Game commands
    dp.add_handler(CommandHandler("wingo", wingo_cmd))
    dp.add_handler(CommandHandler("k3", k3_cmd))
    dp.add_handler(CommandHandler("dragontiger", dragontiger_cmd))
    dp.add_handler(CommandHandler("brawlpirates", brawlpirates_cmd))
    dp.add_handler(CommandHandler("5d", fived_cmd))
    dp.add_handler(CommandHandler("colorgame", colorgame_cmd))
    dp.add_handler(CommandHandler("footballfiesta", footballfiesta_cmd))
    dp.add_handler(CommandHandler("dice", dice_cmd))
    dp.add_handler(CommandHandler("coinflip", coinflip_cmd))
    dp.add_handler(CommandHandler("basketball", basketball_cmd))

    # Flask (panel) thread
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()

    # Auto prediction loop thread
    loop_thread = threading.Thread(target=prediction_loop, args=(updater,), daemon=True)
    loop_thread.start()

    print("[BOT] Started. Polling Telegram updates...")
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
