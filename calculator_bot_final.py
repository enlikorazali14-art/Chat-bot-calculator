from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import sqlite3
import math

TOKEN = "8307290811:AAFr2gb-9DwpaI4W1a4Pi0Jtzory-6alIDw"


# ─────────────────────────────────────────
#  DATABASE
# ─────────────────────────────────────────
def get_db():
    conn = sqlite3.connect("calculator.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            expression TEXT,
            result TEXT
        )
    """)
    conn.commit()
    return conn, cursor


# ─────────────────────────────────────────
#  KEYBOARDS
# ─────────────────────────────────────────
def calc_keyboard(expression=""):
    display = expression if expression else "0"
    return [
        [InlineKeyboardButton(f"🧾 {display}", callback_data="noop")],
        [
            InlineKeyboardButton("(", callback_data="btn_("),
            InlineKeyboardButton(")", callback_data="btn_)"),
            InlineKeyboardButton("🗑 Clear", callback_data="clear"),
            InlineKeyboardButton("⬅️", callback_data="back"),
        ],
        [
            InlineKeyboardButton("7", callback_data="btn_7"),
            InlineKeyboardButton("8", callback_data="btn_8"),
            InlineKeyboardButton("9", callback_data="btn_9"),
            InlineKeyboardButton("➗", callback_data="div"),
        ],
        [
            InlineKeyboardButton("4", callback_data="btn_4"),
            InlineKeyboardButton("5", callback_data="btn_5"),
            InlineKeyboardButton("6", callback_data="btn_6"),
            InlineKeyboardButton("✖️", callback_data="mul"),
        ],
        [
            InlineKeyboardButton("1", callback_data="btn_1"),
            InlineKeyboardButton("2", callback_data="btn_2"),
            InlineKeyboardButton("3", callback_data="btn_3"),
            InlineKeyboardButton("➖", callback_data="sub"),
        ],
        [
            InlineKeyboardButton("±", callback_data="toggle_sign"),
            InlineKeyboardButton("0", callback_data="btn_0"),
            InlineKeyboardButton(".", callback_data="btn_."),
            InlineKeyboardButton("➕", callback_data="add"),
        ],
        [
            InlineKeyboardButton("MR", callback_data="MR"),
            InlineKeyboardButton("M+", callback_data="M+"),
            InlineKeyboardButton("MC", callback_data="MC"),
            InlineKeyboardButton("✅ =", callback_data="result"),
        ],
        [
            InlineKeyboardButton("🔬 Scientific", callback_data="sci_mode"),
        ],
    ]


def sci_keyboard(expression=""):
    display = expression if expression else "0"
    return [
        [InlineKeyboardButton(f"🧾 {display}", callback_data="noop")],
        [
            InlineKeyboardButton("√", callback_data="sci_sqrt"),
            InlineKeyboardButton("x²", callback_data="sci_sq"),
            InlineKeyboardButton("x³", callback_data="sci_cube"),
            InlineKeyboardButton("%", callback_data="btn_%"),
        ],
        [
            InlineKeyboardButton("sin", callback_data="sci_sin"),
            InlineKeyboardButton("cos", callback_data="sci_cos"),
            InlineKeyboardButton("tan", callback_data="sci_tan"),
            InlineKeyboardButton("log", callback_data="sci_log"),
        ],
        [
            InlineKeyboardButton("π", callback_data="sci_pi"),
            InlineKeyboardButton("e", callback_data="sci_e"),
            InlineKeyboardButton("(", callback_data="btn_("),
            InlineKeyboardButton(")", callback_data="btn_)"),
        ],
        [
            InlineKeyboardButton("7", callback_data="btn_7"),
            InlineKeyboardButton("8", callback_data="btn_8"),
            InlineKeyboardButton("9", callback_data="btn_9"),
            InlineKeyboardButton("➗", callback_data="div"),
        ],
        [
            InlineKeyboardButton("4", callback_data="btn_4"),
            InlineKeyboardButton("5", callback_data="btn_5"),
            InlineKeyboardButton("6", callback_data="btn_6"),
            InlineKeyboardButton("✖️", callback_data="mul"),
        ],
        [
            InlineKeyboardButton("1", callback_data="btn_1"),
            InlineKeyboardButton("2", callback_data="btn_2"),
            InlineKeyboardButton("3", callback_data="btn_3"),
            InlineKeyboardButton("➖", callback_data="sub"),
        ],
        [
            InlineKeyboardButton("±", callback_data="toggle_sign"),
            InlineKeyboardButton("0", callback_data="btn_0"),
            InlineKeyboardButton(".", callback_data="btn_."),
            InlineKeyboardButton("➕", callback_data="add"),
        ],
        [
            InlineKeyboardButton("🗑 Clear", callback_data="clear"),
            InlineKeyboardButton("⬅️", callback_data="back"),
            InlineKeyboardButton("✅ =", callback_data="result"),
        ],
        [
            InlineKeyboardButton("🧮 Basic mode", callback_data="basic_mode"),
        ],
    ]


def converter_keyboard():
    return [
        [InlineKeyboardButton("🌡 Temperature", callback_data="conv_temp")],
        [InlineKeyboardButton("📏 Length (km ↔ miles)", callback_data="conv_len")],
        [InlineKeyboardButton("⚖️ Weight (kg ↔ lbs)", callback_data="conv_weight")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")],
    ]


def main_keyboard():
    return [
        [InlineKeyboardButton("🧮 Calculator", callback_data="calc")],
        [
            InlineKeyboardButton("ℹ️ Help", callback_data="help"),
            InlineKeyboardButton("🤖 About", callback_data="about_info"),
        ],
        [
            InlineKeyboardButton("🧠 Memory", callback_data="memory"),
            InlineKeyboardButton("📜 History", callback_data="history_button"),
        ],
        [
            InlineKeyboardButton("🔄 Converter", callback_data="converter"),
            InlineKeyboardButton("📊 My Stats", callback_data="stats"),
        ],
    ]


# ─────────────────────────────────────────
#  SAFE EVAL
# ─────────────────────────────────────────
def safe_eval(expression: str):
    allowed = set("0123456789+-*/(). ")
    # allow % for percentage
    allowed.add("%")
    if any(c not in allowed for c in expression):
        raise ValueError("Invalid characters")
    if "/0" in expression.replace(" ", ""):
        raise ZeroDivisionError("Division by zero")
    result = eval(expression, {"__builtins__": None}, {})
    return result


def sci_eval(expression: str):
    """Eval with math functions allowed."""
    if "/0" in expression.replace(" ", ""):
        raise ZeroDivisionError("Division by zero")
    safe_names = {
        "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos,
        "tan": math.tan, "log": math.log10, "pi": math.pi,
        "e": math.e, "abs": abs,
    }
    result = eval(expression, {"__builtins__": None}, safe_names)
    return result


# ─────────────────────────────────────────
#  /start
# ─────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.setdefault("expression", "")
    context.user_data.setdefault("memory", 0)
    context.user_data.setdefault("mode", "basic")

    text = "✨ *Welcome to Smart Calculator Bot*\n\nChoose an action below 👇"
    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(main_keyboard()),
        parse_mode="Markdown"
    )


# ─────────────────────────────────────────
#  MAIN BUTTON HANDLER
# ─────────────────────────────────────────
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.setdefault("expression", "")
    context.user_data.setdefault("memory", 0)
    context.user_data.setdefault("mode", "basic")

    query = update.callback_query
    await query.answer()

    expr = context.user_data["expression"]
    mode = context.user_data["mode"]

    operations = {"add": "+", "sub": "-", "mul": "*", "div": "/"}

    def render_calc(ex=""):
        kb = sci_keyboard(ex) if mode == "sci" else calc_keyboard(ex)
        return InlineKeyboardMarkup(kb)

    # ── ignore display row ──
    if query.data == "noop":
        return

    # ── main menu ──
    elif query.data == "back_main":
        context.user_data["expression"] = ""
        await query.edit_message_text(
            "✨ *Welcome to Smart Calculator Bot*\n\nChoose an action below 👇",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(main_keyboard())
        )

    # ── open basic calculator ──
    elif query.data == "calc":
        context.user_data["expression"] = ""
        context.user_data["mode"] = "basic"
        await query.edit_message_text(
            "🧮 *Calculator*\nPress the buttons 👇",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(calc_keyboard(""))
        )

    # ── switch modes ──
    elif query.data == "sci_mode":
        context.user_data["mode"] = "sci"
        await query.edit_message_text(
            "🔬 *Scientific Calculator*\nPress the buttons 👇",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(sci_keyboard(expr))
        )

    elif query.data == "basic_mode":
        context.user_data["mode"] = "basic"
        await query.edit_message_text(
            "🧮 *Calculator*\nPress the buttons 👇",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(calc_keyboard(expr))
        )

    # ── digit / dot / bracket / % buttons ──
    elif query.data.startswith("btn_"):
        char = query.data[4:]
        context.user_data["expression"] += char
        await query.edit_message_text(
            "🔬 *Scientific Calculator*" if mode == "sci" else "🧮 *Calculator*",
            parse_mode="Markdown",
            reply_markup=render_calc(context.user_data["expression"])
        )

    # ── arithmetic operations ──
    elif query.data in operations:
        context.user_data["expression"] += operations[query.data]
        await query.edit_message_text(
            "🔬 *Scientific Calculator*" if mode == "sci" else "🧮 *Calculator*",
            parse_mode="Markdown",
            reply_markup=render_calc(context.user_data["expression"])
        )

    # ── scientific functions ──
    elif query.data == "sci_sqrt":
        context.user_data["expression"] = f"sqrt({expr})" if expr else "sqrt("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_sq":
        context.user_data["expression"] = f"({expr})**2" if expr else "("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_cube":
        context.user_data["expression"] = f"({expr})**3" if expr else "("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_sin":
        context.user_data["expression"] = f"sin({expr})" if expr else "sin("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_cos":
        context.user_data["expression"] = f"cos({expr})" if expr else "cos("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_tan":
        context.user_data["expression"] = f"tan({expr})" if expr else "tan("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_log":
        context.user_data["expression"] = f"log({expr})" if expr else "log("
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_pi":
        context.user_data["expression"] += str(round(math.pi, 6))
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    elif query.data == "sci_e":
        context.user_data["expression"] += str(round(math.e, 6))
        await query.edit_message_text("🔬 *Scientific Calculator*", parse_mode="Markdown",
                                      reply_markup=render_calc(context.user_data["expression"]))

    # ── clear ──
    elif query.data == "clear":
        context.user_data["expression"] = ""
        await query.edit_message_text(
            "🔬 *Scientific Calculator*" if mode == "sci" else "🧮 *Calculator*",
            parse_mode="Markdown",
            reply_markup=render_calc("")
        )

    # ── backspace ──
    elif query.data == "back":
        context.user_data["expression"] = expr[:-1] if expr else ""
        await query.edit_message_text(
            "🔬 *Scientific Calculator*" if mode == "sci" else "🧮 *Calculator*",
            parse_mode="Markdown",
            reply_markup=render_calc(context.user_data["expression"])
        )

    # ── toggle sign ──
    elif query.data == "toggle_sign":
        if expr and not expr.startswith("-"):
            context.user_data["expression"] = "-" + expr
        elif expr.startswith("-"):
            context.user_data["expression"] = expr[1:]
        await query.edit_message_text(
            "🔬 *Scientific Calculator*" if mode == "sci" else "🧮 *Calculator*",
            parse_mode="Markdown",
            reply_markup=render_calc(context.user_data["expression"])
        )

    # ── memory ──
    elif query.data == "MR":
        mem = context.user_data.get("memory", 0)
        context.user_data["expression"] += str(mem)
        await query.edit_message_text(
            f"🧠 *Recalled from memory:* `{mem}`",
            parse_mode="Markdown",
            reply_markup=render_calc(context.user_data["expression"])
        )

    elif query.data == "M+":
        try:
            if not expr:
                await query.answer("❌ Nothing to save", show_alert=True)
                return
            result = sci_eval(expr) if mode == "sci" else safe_eval(expr)
            context.user_data["memory"] = result
            await query.answer(f"🧠 Saved: {result}", show_alert=True)
        except Exception as e:
            await query.answer(f"❌ Error: {e}", show_alert=True)

    elif query.data == "MC":
        context.user_data["memory"] = 0
        await query.answer("🧹 Memory cleared", show_alert=True)

    elif query.data == "memory":
        mem = context.user_data.get("memory", 0)
        await query.edit_message_text(f"🧠 *Memory:* `{mem}`", parse_mode="Markdown")

    # ── calculate result ──
    elif query.data == "result":
        try:
            if not expr:
                await query.answer("❌ Enter an expression", show_alert=True)
                return

            result = sci_eval(expr) if mode == "sci" else safe_eval(expr)

            # round floats nicely
            if isinstance(result, float):
                result = round(result, 10)

            conn, cursor = get_db()
            cursor.execute(
                "INSERT INTO history (username, expression, result) VALUES (?, ?, ?)",
                (query.from_user.username or str(query.from_user.id), expr, str(result))
            )
            conn.commit()
            conn.close()

            keyboard = [
                [InlineKeyboardButton("🔄 New calculation", callback_data="calc")],
                [InlineKeyboardButton("📜 History", callback_data="history_button")]
            ]
            await query.edit_message_text(
                f"📊 *Result*\n\n`{expr} = {result}`",
                parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            context.user_data["expression"] = ""

        except ZeroDivisionError:
            await query.edit_message_text("❌ Division by zero is not allowed")
        except Exception as e:
            await query.edit_message_text(f"❌ Calculation error: {e}")

    # ── history ──
    elif query.data == "history_button":
        conn, cursor = get_db()
        cursor.execute(
            "SELECT expression, result FROM history WHERE username=? ORDER BY id DESC LIMIT 10",
            (query.from_user.username or str(query.from_user.id),)
        )
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            await query.edit_message_text("📭 History is empty")
            return

        text = "📜 *Calculation History:*\n\n"
        for e, r in rows:
            text += f"`{e} = {r}`\n"

        keyboard = [
            [InlineKeyboardButton("🔄 New calculation", callback_data="calc")],
            [InlineKeyboardButton("🔙 Main menu", callback_data="back_main")],
        ]
        await query.edit_message_text(text, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup(keyboard))

    # ── stats ──
    elif query.data == "stats":
        conn, cursor = get_db()
        username = query.from_user.username or str(query.from_user.id)
        cursor.execute("SELECT COUNT(*) FROM history WHERE username=?", (username,))
        total = cursor.fetchone()[0]

        cursor.execute("SELECT expression FROM history WHERE username=?", (username,))
        rows = cursor.fetchall()
        conn.close()

        ops = {"+": 0, "-": 0, "*": 0, "/": 0}
        for (e,) in rows:
            for op in ops:
                ops[op] += e.count(op)

        fav = max(ops, key=ops.get) if total > 0 else "—"
        fav_emoji = {"+": "➕", "-": "➖", "*": "✖️", "/": "➗"}.get(fav, "—")

        text = (
            f"📊 *Your Statistics*\n\n"
            f"🔢 Total calculations: *{total}*\n"
            f"❤️ Favourite operation: {fav_emoji} `{fav}`\n\n"
            f"➕ Addition: {ops['+']}\n"
            f"➖ Subtraction: {ops['-']}\n"
            f"✖️ Multiplication: {ops['*']}\n"
            f"➗ Division: {ops['/']}\n"
        )
        keyboard = [[InlineKeyboardButton("🔙 Main menu", callback_data="back_main")]]
        await query.edit_message_text(text, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup(keyboard))

    # ── converter menu ──
    elif query.data == "converter":
        await query.edit_message_text(
            "🔄 *Unit Converter*\n\nChoose a category:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(converter_keyboard())
        )

    elif query.data == "conv_temp":
        context.user_data["conv_type"] = "temp"
        await query.edit_message_text(
            "🌡 *Temperature Converter*\n\n"
            "Send a value like:\n"
            "`100c` → Celsius to Fahrenheit\n"
            "`212f` → Fahrenheit to Celsius",
            parse_mode="Markdown"
        )

    elif query.data == "conv_len":
        context.user_data["conv_type"] = "len"
        await query.edit_message_text(
            "📏 *Length Converter*\n\n"
            "Send a value like:\n"
            "`10km` → km to miles\n"
            "`10mi` → miles to km",
            parse_mode="Markdown"
        )

    elif query.data == "conv_weight":
        context.user_data["conv_type"] = "weight"
        await query.edit_message_text(
            "⚖️ *Weight Converter*\n\n"
            "Send a value like:\n"
            "`70kg` → kg to lbs\n"
            "`154lb` → lbs to kg",
            parse_mode="Markdown"
        )

    # ── help ──
    elif query.data == "help":
        await query.edit_message_text(
            "📖 *Help*\n\n"
            "1️⃣ Press *Calculator*\n"
            "2️⃣ Enter digits using the buttons\n"
            "3️⃣ Choose an operation\n"
            "4️⃣ Press ✅ *=* to get the result\n\n"
            "🔬 *Scientific mode* — √, x², sin, cos, log, π\n"
            "🔄 *Converter* — temperature, length, weight\n"
            "📊 *Stats* — your calculation statistics\n"
            "🧠 *M+* — save to memory\n"
            "📥 *MR* — recall from memory\n"
            "🧹 *MC* — clear memory\n\n"
            "Commands:\n"
            "/start — main menu\n"
            "/history — last 10 calculations\n"
            "/stats — your statistics\n"
            "/clear\\_history — delete your history",
            parse_mode="Markdown"
        )

    elif query.data == "about_info":
        await query.edit_message_text(
            "🤖 *Smart Calculator Bot*\n\n"
            "📌 Final Python project\n\n"
            "⚡ Features:\n"
            "• Full calculator keypad (basic + scientific)\n"
            "• Unit converter (temp, length, weight)\n"
            "• Memory (M+, MR, MC)\n"
            "• Calculation history & statistics\n"
            "• Error handling",
            parse_mode="Markdown"
        )


# ─────────────────────────────────────────
#  TEXT MESSAGE HANDLER (converter input)
# ─────────────────────────────────────────
async def text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conv_type = context.user_data.get("conv_type")

    if conv_type:
        text = update.message.text.strip().lower()
        try:
            if conv_type == "temp":
                if text.endswith("c"):
                    val = float(text[:-1])
                    res = val * 9 / 5 + 32
                    await update.message.reply_text(f"🌡 {val}°C = *{round(res, 2)}°F*",
                                                    parse_mode="Markdown")
                elif text.endswith("f"):
                    val = float(text[:-1])
                    res = (val - 32) * 5 / 9
                    await update.message.reply_text(f"🌡 {val}°F = *{round(res, 2)}°C*",
                                                    parse_mode="Markdown")
                else:
                    await update.message.reply_text("❌ Use format: `100c` or `212f`",
                                                    parse_mode="Markdown")

            elif conv_type == "len":
                if text.endswith("km"):
                    val = float(text[:-2])
                    res = val * 0.621371
                    await update.message.reply_text(f"📏 {val} km = *{round(res, 4)} miles*",
                                                    parse_mode="Markdown")
                elif text.endswith("mi"):
                    val = float(text[:-2])
                    res = val / 0.621371
                    await update.message.reply_text(f"📏 {val} miles = *{round(res, 4)} km*",
                                                    parse_mode="Markdown")
                else:
                    await update.message.reply_text("❌ Use format: `10km` or `10mi`",
                                                    parse_mode="Markdown")

            elif conv_type == "weight":
                if text.endswith("kg"):
                    val = float(text[:-2])
                    res = val * 2.20462
                    await update.message.reply_text(f"⚖️ {val} kg = *{round(res, 4)} lbs*",
                                                    parse_mode="Markdown")
                elif text.endswith("lb"):
                    val = float(text[:-2])
                    res = val / 2.20462
                    await update.message.reply_text(f"⚖️ {val} lbs = *{round(res, 4)} kg*",
                                                    parse_mode="Markdown")
                else:
                    await update.message.reply_text("❌ Use format: `70kg` or `154lb`",
                                                    parse_mode="Markdown")

        except ValueError:
            await update.message.reply_text("❌ Invalid number. Try again.")

        context.user_data["conv_type"] = None
        return

    await update.message.reply_text("Use /start to open the menu.")


# ─────────────────────────────────────────
#  COMMANDS
# ─────────────────────────────────────────
async def history_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn, cursor = get_db()
    cursor.execute(
        "SELECT expression, result FROM history WHERE username=? ORDER BY id DESC LIMIT 10",
        (update.effective_user.username or str(update.effective_user.id),)
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        await update.message.reply_text("📭 History is empty")
        return

    text = "📜 Calculation History:\n\n"
    for expr, res in rows:
        text += f"{expr} = {res}\n"
    await update.message.reply_text(text)


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn, cursor = get_db()
    username = update.effective_user.username or str(update.effective_user.id)
    cursor.execute("SELECT COUNT(*) FROM history WHERE username=?", (username,))
    total = cursor.fetchone()[0]

    cursor.execute("SELECT expression FROM history WHERE username=?", (username,))
    rows = cursor.fetchall()
    conn.close()

    ops = {"+": 0, "-": 0, "*": 0, "/": 0}
    for (e,) in rows:
        for op in ops:
            ops[op] += e.count(op)

    fav = max(ops, key=ops.get) if total > 0 else "—"
    fav_emoji = {"+": "➕", "-": "➖", "*": "✖️", "/": "➗"}.get(fav, "—")

    await update.message.reply_text(
        f"📊 Your Statistics\n\n"
        f"🔢 Total calculations: {total}\n"
        f"❤️ Favourite operation: {fav_emoji} {fav}\n\n"
        f"➕ Addition: {ops['+']}\n"
        f"➖ Subtraction: {ops['-']}\n"
        f"✖️ Multiplication: {ops['*']}\n"
        f"➗ Division: {ops['/']}\n"
    )


async def clear_history_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn, cursor = get_db()
    username = update.effective_user.username or str(update.effective_user.id)
    cursor.execute("DELETE FROM history WHERE username=?", (username,))
    conn.commit()
    conn.close()
    await update.message.reply_text("🧹 Your history has been cleared.")


async def about_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Smart Calculator Bot\n\n"
        "📌 Final Python project\n\n"
        "⚡ Features:\n"
        "• Full calculator keypad (basic + scientific)\n"
        "• Unit converter (temp, length, weight)\n"
        "• Memory M+/MR/MC\n"
        "• Calculation history & statistics\n"
        "• Error handling"
    )


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Unknown command. Use /start")


# ─────────────────────────────────────────
#  APP
# ─────────────────────────────────────────
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("history", history_cmd))
app.add_handler(CommandHandler("stats", stats_cmd))
app.add_handler(CommandHandler("clear_history", clear_history_cmd))
app.add_handler(CommandHandler("about", about_cmd))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_message))
app.add_handler(MessageHandler(filters.COMMAND, unknown))

app.run_polling()
