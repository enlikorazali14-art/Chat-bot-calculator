# 🤖 Smart Calculator Bot

A feature-rich Telegram calculator bot built with Python.

---

## 📌 Features

| Feature | Description |
|---|---|
| 🧮 Basic Calculator | Full keypad with digits, operations, brackets |
| 🔬 Scientific Mode | √, x², x³, sin, cos, tan, log, π, e |
| 🔄 Unit Converter | Temperature, length, weight |
| 🧠 Memory | M+, MR, MC |
| 📜 History | Last 10 calculations per user |
| 📊 Statistics | Total calculations, favourite operation |
| ⚠️ Error Handling | Division by zero, invalid input, empty expression |

---

## 🚀 Installation

### 1. Clone the project
```bash
git clone https://github.com/yourname/calculator-bot.git
cd calculator-bot
```

### 2. Install dependencies
```bash
pip install python-telegram-bot
```

### 3. Set your token
Open `calculator_bot_final.py` and replace the token:
```python
TOKEN = "your_telegram_bot_token_here"
```

### 4. Run the bot
```bash
python calculator_bot_final.py
```

---

## 📁 Project Structure

```
calculator-bot/
│
├── calculator_bot_final.py   # Main bot file
├── calculator.db             # SQLite database (auto-created)
└── README.md                 # This file
```

---

## 💬 Commands

| Command | Description |
|---|---|
| `/start` | Open main menu |
| `/history` | Show last 10 calculations |
| `/stats` | Show your statistics |
| `/clear_history` | Delete your history |
| `/about` | About the bot |

---

## 🔄 Unit Converter Usage

After pressing **Converter**, send a message in this format:

| Input | Result |
|---|---|
| `100c` | 100°C → °F |
| `212f` | 212°F → °C |
| `10km` | 10 km → miles |
| `10mi` | 10 miles → km |
| `70kg` | 70 kg → lbs |
| `154lb` | 154 lbs → kg |

---

## 🗄 Database

The bot uses **SQLite** (`calculator.db`) to store calculation history per user.

Table: `history`

| Column | Type | Description |
|---|---|---|
| id | INTEGER | Auto-increment primary key |
| username | TEXT | Telegram username or user ID |
| expression | TEXT | The expression entered |
| result | TEXT | The calculated result |

---

## ⚙️ Tech Stack

- **Python 3.10+**
- **python-telegram-bot 20+**
- **SQLite3** (built-in)
- **math** module (built-in)

---

## 👨‍💻 Author

Made as a final Python project.
