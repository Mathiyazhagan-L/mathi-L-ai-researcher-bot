from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_report_actions_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("📄 PDF", callback_data="fmt_pdf"),
            InlineKeyboardButton("📝 DOCX", callback_data="fmt_docx"),
            InlineKeyboardButton("📌 Markdown", callback_data="fmt_md"),
            InlineKeyboardButton("🌐 HTML", callback_data="fmt_html"),
        ],
        [
            InlineKeyboardButton("🔗 View Sources", callback_data="view_sources"),
            InlineKeyboardButton("📚 View Citations", callback_data="view_citations"),
        ],
        [
            InlineKeyboardButton("❓ Ask Follow-up", callback_data="ask_followup"),
            InlineKeyboardButton("🔄 Regenerate", callback_data="regenerate"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)
