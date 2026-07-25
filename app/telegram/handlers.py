import os
from telegram import Update
from telegram.ext import ContextTypes
from sqlalchemy.orm import Session
from app.database.connection import SessionLocal
from app.services.memory_service import MemoryService
from app.services.research_service import ResearchService
from app.telegram.keyboards import get_report_actions_keyboard
from app.exporters.markdown_exporter import generate_markdown_report
from app.exporters.html_exporter import generate_html_report
from app.exporters.pdf_exporter import generate_pdf_report
from app.exporters.docx_exporter import generate_docx_report

# Cache last research result per user for quick exporter downloading
USER_CACHE = {}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_info = update.effective_user
    db: Session = SessionLocal()
    try:
        MemoryService.get_or_create_user(
            db,
            telegram_id=user_info.id,
            username=user_info.username,
            first_name=user_info.first_name,
            last_name=user_info.last_name
        )
    finally:
        db.close()

    welcome_msg = (
        f"👋 Welcome {user_info.first_name} to **ResearchX AI**!\n\n"
        "I am an Intelligent Multi-Agent Research Assistant powered by LangChain and CrewAI.\n\n"
        "🔹 **Commands & Usage**:\n"
        "• `/research <topic>` - Perform autonomous research or general knowledge lookups.\n"
        "• Or send any message directly to get started!\n\n"
        "Examples:\n"
        "👉 `/research Explain CrewAI Memory`\n"
        "👉 `/research Latest RAG techniques`\n"
        "👉 `What is Machine Learning?`"
    )
    await update.message.reply_text(welcome_msg, parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_msg = (
        "💡 **ResearchX AI Help**:\n\n"
        "Simply type a research query or use `/research <query>`.\n"
        "The system will automatically:\n"
        "1. Classify your request using LLM intent routing.\n"
        "2. Answer directly if it's general knowledge.\n"
        "3. Trigger multi-agent research across docs, arXiv, DDG & web scrapers if needed.\n"
        "4. Provide interactive buttons to download reports as PDF, DOCX, Markdown, or HTML."
    )
    await update.message.reply_text(help_msg, parse_mode="Markdown")

async def research_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text.strip()
    if query.startswith("/research"):
        query = query.replace("/research", "", 1).strip()

    if not query:
        await update.message.reply_text("Please provide a topic! Example: `/research Explain CrewAI Memory`", parse_mode="Markdown")
        return

    status_msg = await update.message.reply_text("🔎 *Classifying intent and initiating research crew...*", parse_mode="Markdown")

    db: Session = SessionLocal()
    try:
        tg_user = update.effective_user
        user = MemoryService.get_or_create_user(db, telegram_id=tg_user.id)
        
        # Execute research
        result = ResearchService.process_research_request(db, user, query)
        USER_CACHE[tg_user.id] = result

        # Truncate content for Telegram preview (max 4000 chars)
        preview = result.content_markdown
        if len(preview) > 3500:
            preview = preview[:3500] + "\n\n*(Report truncated for Telegram. Use buttons below to download full report as PDF/DOCX!)*"

        await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=status_msg.message_id)
        await update.message.reply_text(
            f"📊 **{result.title}**\n\n{preview}",
            reply_markup=get_report_actions_keyboard(),
            parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Research handler error: {e}")
        await status_msg.edit_text(f"❌ An error occurred during research: {e}")
    finally:
        db.close()

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    result = USER_CACHE.get(user_id)

    if not result:
        await query.message.reply_text("Session expired. Please run a new query with `/research`!")
        return

    action = query.data
    citations_data = [c.model_dump() for c in result.citations]

    os.makedirs("temp_reports", exist_ok=True)

    if action == "fmt_pdf":
        file_path = f"temp_reports/report_{user_id}.pdf"
        generate_pdf_report(result.title, result.content_markdown, file_path, citations_data)
        await query.message.reply_document(document=open(file_path, "rb"), filename=f"{result.title}.pdf")

    elif action == "fmt_docx":
        file_path = f"temp_reports/report_{user_id}.docx"
        generate_docx_report(result.title, result.content_markdown, file_path, citations_data)
        await query.message.reply_document(document=open(file_path, "rb"), filename=f"{result.title}.docx")

    elif action == "fmt_md":
        file_path = f"temp_reports/report_{user_id}.md"
        content = generate_markdown_report(result.title, result.content_markdown, citations_data)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        await query.message.reply_document(document=open(file_path, "rb"), filename=f"{result.title}.md")

    elif action == "fmt_html":
        file_path = f"temp_reports/report_{user_id}.html"
        content = generate_html_report(result.title, result.content_markdown, citations_data)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        await query.message.reply_document(document=open(file_path, "rb"), filename=f"{result.title}.html")

    elif action == "view_sources":
        sources_text = "\n".join([f"• {s}" for s in result.sources]) if result.sources else "No external sources used."
        await query.message.reply_text(f"🌐 **Sources Used**:\n{sources_text}", parse_mode="Markdown")

    elif action == "view_citations":
        cites_text = "\n\n".join([f"• [{c.title}]({c.url})\n  {c.snippet}" for c in result.citations]) if result.citations else "No citations available."
        await query.message.reply_text(f"📚 **Citations**:\n{cites_text}", parse_mode="Markdown")

    elif action == "ask_followup":
        await query.message.reply_text("Reply to this message with your follow-up question!")

    elif action == "regenerate":
        await query.message.reply_text("Re-running research pipeline...")
