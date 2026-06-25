# 📊 Spread Calculator Bot

Telegram-бот для розрахунку відсотка спреду між цінами на двох біржах.

## 🚀 Швидкий старт

### 1. Отримай токен бота
1. Відкрий [@BotFather](https://t.me/BotFather) в Telegram
2. Напиши `/newbot` і слідуй інструкціям
3. Скопіюй отриманий токен

### 2. Встанови залежності

```bash
pip install -r requirements.txt
```

### 3. Запусти бота

**Linux / macOS:**
```bash
export BOT_TOKEN="ВАШ_ТОКЕН_ТУТ"
python bot.py
```

**Windows (CMD):**
```cmd
set BOT_TOKEN=ВАШ_ТОКЕН_ТУТ
python bot.py
```

**Windows (PowerShell):**
```powershell
$env:BOT_TOKEN="ВАШ_ТОКЕН_ТУТ"
python bot.py
```

---

## 📖 Як користуватись

1. Запусти бота командою `/start`
2. Натисни **🔢 Порахувати спред**
3. Введи ціну на **Біржі A**
4. Введи ціну на **Біржі B**
5. Отримай результат з відсотком спреду!

## 🧮 Формула

```
Спред (%) = (Ціна B − Ціна A) / Ціна A × 100
```

**Приклад:**
- Ціна A (Binance) = 42 000 USDT  
- Ціна B (Bybit) = 42 500 USDT  
- Спред = **+1.19%** ✅

---

## ☁️ Деплой на сервер (опційно)

### Використання .env файлу (рекомендовано)

Встанови `python-dotenv`:
```bash
pip install python-dotenv
```

Створи файл `.env`:
```
BOT_TOKEN=ВАШ_ТОКЕН_ТУТ
```

Додай на початок `bot.py`:
```python
from dotenv import load_dotenv
load_dotenv()
```

### Запуск через systemd (Linux)

Створи файл `/etc/systemd/system/spread-bot.service`:
```ini
[Unit]
Description=Spread Calculator Bot
After=network.target

[Service]
ExecStart=/usr/bin/python3 /шлях/до/bot.py
Environment=BOT_TOKEN=ВАШ_ТОКЕН
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
systemctl enable spread-bot
systemctl start spread-bot
```
