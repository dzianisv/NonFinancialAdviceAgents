#!/usr/bin/env python3
"""Send one Telegram message: telegram_send.py <chat_id> <text>. Token from env TELEGRAM_BOT_TOKEN (never printed)."""
import json, os, sys, urllib.request, urllib.parse
tok = os.environ.get("TELEGRAM_BOT_TOKEN")
if not tok:
    sys.exit("TELEGRAM PENDING: TELEGRAM_BOT_TOKEN not set")
chat, text = sys.argv[1], sys.argv[2]
data = urllib.parse.urlencode({"chat_id": chat, "text": text, "disable_web_page_preview": "true"}).encode()
r = json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data, timeout=30))
print("telegram sent" if r.get("ok") else f"telegram error: {r.get('description')}")
