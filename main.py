from telegram.ext import Application, MessageHandler, filters
from deep_translator import GoogleTranslator

TOKEN = "8465275834:AAFiafiU-ynmEZp6j5Wg1yZmtlc3J47anbg"

# 我们只明确输出这三种
LANGS = {
    "zh-CN": "中文",
    "en": "English",
    "si": "Sinhala"
}

def is_sinhala(text: str) -> bool:
    # Sinhala Unicode 大致范围：0D80–0DFF
    return any('\u0D80' <= ch <= '\u0DFF' for ch in text)

async def handle_message(update, context):
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    if not text:
        return

    results = []

    # 如果原文是 Sinhala：只翻译成 中 + 英
    if is_sinhala(text):
        targets = ["zh-CN", "en"]
    else:
        # 否则：翻译成 Sinhala + English/中文（你也可以只选两个）
        targets = ["si", "en", "zh-CN"]

    seen = set()
    for lang in targets:
        try:
            translated = GoogleTranslator(source="auto", target=lang).translate(text).strip()

            # 去重：如果和原文一样，或和已输出的一样，就跳过
            if not translated or translated == text or translated in seen:
                continue

            seen.add(translated)
            results.append(f"[{LANGS[lang]}] {translated}")
        except Exception:
            results.append(f"[{LANGS[lang]}] 翻译失败")

    if results:
        await update.message.reply_text("\n".join(results))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
