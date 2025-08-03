#!/usr/bin/env python3
"""
Telegram Follower Boosting Bot
A powerful Telegram bot for follower boosting with ethical considerations
"""

import logging
import sqlite3
import os
from datetime import datetime
from typing import Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot configuration
BOT_TOKEN = os.getenv('BOT_TOKEN', '8264295353:AAE8pgo4p7rcZuyOa6WQKu_reVvtHxNWRNY')
DATABASE_FILE = 'bot_database.db'

# Language support
LANGUAGES = {
    'ar': {
        'welcome': 'مرحباً! أنا بوت تعزيز المتابعين القوي. اختر لغتك المفضلة:',
        'language_selected': 'تم اختيار اللغة العربية ✅',
        'main_menu': 'القائمة الرئيسية:',
        'boost_followers': '🚀 تعزيز المتابعين',
        'my_campaigns': '📊 حملاتي',
        'analytics': '📈 الإحصائيات',
        'settings': '⚙️ الإعدادات',
        'help': '❓ المساعدة',
        'enter_channel': 'أدخل رابط القناة أو المجموعة:',
        'enter_followers_count': 'كم عدد المتابعين المطلوب؟',
        'campaign_created': 'تم إنشاء الحملة بنجاح! ✅',
        'no_campaigns': 'لا توجد حملات حالياً',
        'help_text': '''
🤖 مرحباً بك في بوت تعزيز المتابعين!

هذا البوت يساعدك في:
• تعزيز متابعي قناتك أو مجموعتك بطرق أخلاقية
• متابعة إحصائيات النمو
• إدارة حملات التسويق

⚠️ ملاحظة مهمة:
نحن نلتزم بشروط خدمة تليجرام ونستخدم طرق أخلاقية فقط لتعزيز المتابعين.

للبدء، اختر "تعزيز المتابعين" من القائمة الرئيسية.
        ''',
        'back': '🔙 رجوع'
    },
    'en': {
        'welcome': 'Welcome! I am a powerful follower boosting bot. Choose your preferred language:',
        'language_selected': 'English language selected ✅',
        'main_menu': 'Main Menu:',
        'boost_followers': '🚀 Boost Followers',
        'my_campaigns': '📊 My Campaigns',
        'analytics': '📈 Analytics',
        'settings': '⚙️ Settings',
        'help': '❓ Help',
        'enter_channel': 'Enter your channel or group link:',
        'enter_followers_count': 'How many followers do you want?',
        'campaign_created': 'Campaign created successfully! ✅',
        'no_campaigns': 'No campaigns found',
        'help_text': '''
🤖 Welcome to the Follower Boosting Bot!

This bot helps you with:
• Boosting your channel or group followers ethically
• Tracking growth analytics
• Managing marketing campaigns

⚠️ Important Note:
We comply with Telegram's Terms of Service and use only ethical methods for follower boosting.

To get started, select "Boost Followers" from the main menu.
        ''',
        'back': '🔙 Back'
    }
}

class TelegramBot:
    def __init__(self):
        self.init_database()
        
    def init_database(self):
        """Initialize the SQLite database"""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                language TEXT DEFAULT 'en',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Campaigns table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS campaigns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                channel_link TEXT,
                target_followers INTEGER,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_user_language(self, user_id: int) -> str:
        """Get user's preferred language"""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('SELECT language FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 'en'
    
    def set_user_language(self, user_id: int, language: str):
        """Set user's preferred language"""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, language) 
            VALUES (?, ?)
        ''', (user_id, language))
        conn.commit()
        conn.close()
    
    def add_user(self, user_id: int, username: str, first_name: str):
        """Add or update user in database"""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, username, first_name) 
            VALUES (?, ?, ?)
        ''', (user_id, username, first_name))
        conn.commit()
        conn.close()
    
    def create_campaign(self, user_id: int, channel_link: str, target_followers: int):
        """Create a new campaign"""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO campaigns (user_id, channel_link, target_followers)
            VALUES (?, ?, ?)
        ''', (user_id, channel_link, target_followers))
        conn.commit()
        conn.close()
    
    def get_user_campaigns(self, user_id: int):
        """Get user's campaigns"""
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, channel_link, target_followers, status, created_at
            FROM campaigns WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        campaigns = cursor.fetchall()
        conn.close()
        return campaigns

# Initialize bot instance
bot_instance = TelegramBot()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command handler"""
    user = update.effective_user
    bot_instance.add_user(user.id, user.username, user.first_name)
    
    # Language selection keyboard
    keyboard = [
        [InlineKeyboardButton("العربية 🇸🇦", callback_data="lang_ar")],
        [InlineKeyboardButton("English 🇺🇸", callback_data="lang_en")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "مرحباً! أنا بوت تعزيز المتابعين القوي. اختر لغتك المفضلة:\n\n"
        "Welcome! I am a powerful follower boosting bot. Choose your preferred language:",
        reply_markup=reply_markup
    )

async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle language selection"""
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    language = query.data.split('_')[1]  # Extract language code
    
    bot_instance.set_user_language(user_id, language)
    
    lang_dict = LANGUAGES[language]
    await query.edit_message_text(lang_dict['language_selected'])
    
    # Show main menu
    await show_main_menu(query, language)

async def show_main_menu(update_or_query, language: str):
    """Show the main menu"""
    lang_dict = LANGUAGES[language]
    
    keyboard = [
        [KeyboardButton(lang_dict['boost_followers'])],
        [KeyboardButton(lang_dict['my_campaigns']), KeyboardButton(lang_dict['analytics'])],
        [KeyboardButton(lang_dict['settings']), KeyboardButton(lang_dict['help'])]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    if hasattr(update_or_query, 'message'):
        # It's an Update object
        await update_or_query.message.reply_text(
            lang_dict['main_menu'],
            reply_markup=reply_markup
        )
    else:
        # It's a CallbackQuery object
        await update_or_query.message.reply_text(
            lang_dict['main_menu'],
            reply_markup=reply_markup
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle text messages"""
    user_id = update.effective_user.id
    text = update.message.text
    language = bot_instance.get_user_language(user_id)
    lang_dict = LANGUAGES[language]
    
    # Handle menu selections
    if text == lang_dict['boost_followers']:
        context.user_data['state'] = 'waiting_for_channel'
        await update.message.reply_text(lang_dict['enter_channel'])
    
    elif text == lang_dict['my_campaigns']:
        campaigns = bot_instance.get_user_campaigns(user_id)
        if campaigns:
            campaign_text = "📊 " + ("حملاتك:" if language == 'ar' else "Your Campaigns:") + "\n\n"
            for campaign in campaigns:
                campaign_text += f"🔗 {campaign[1]}\n"
                campaign_text += f"👥 {campaign[2]} " + ("متابع" if language == 'ar' else "followers") + "\n"
                campaign_text += f"📅 {campaign[4]}\n"
                campaign_text += f"📊 {campaign[3]}\n\n"
        else:
            campaign_text = lang_dict['no_campaigns']
        
        await update.message.reply_text(campaign_text)
    
    elif text == lang_dict['analytics']:
        # Simple analytics placeholder
        analytics_text = "📈 " + ("الإحصائيات:" if language == 'ar' else "Analytics:") + "\n\n"
        analytics_text += "📊 " + ("إجمالي الحملات: 0" if language == 'ar' else "Total Campaigns: 0") + "\n"
        analytics_text += "👥 " + ("إجمالي المتابعين المضافين: 0" if language == 'ar' else "Total Followers Added: 0")
        
        await update.message.reply_text(analytics_text)
    
    elif text == lang_dict['help']:
        await update.message.reply_text(lang_dict['help_text'])
    
    elif text == lang_dict['settings']:
        # Language selection for settings
        keyboard = [
            [InlineKeyboardButton("العربية 🇸🇦", callback_data="lang_ar")],
            [InlineKeyboardButton("English 🇺🇸", callback_data="lang_en")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        settings_text = "⚙️ " + ("الإعدادات - اختر اللغة:" if language == 'ar' else "Settings - Choose Language:")
        await update.message.reply_text(settings_text, reply_markup=reply_markup)
    
    # Handle campaign creation flow
    elif context.user_data.get('state') == 'waiting_for_channel':
        context.user_data['channel_link'] = text
        context.user_data['state'] = 'waiting_for_followers'
        await update.message.reply_text(lang_dict['enter_followers_count'])
    
    elif context.user_data.get('state') == 'waiting_for_followers':
        try:
            target_followers = int(text)
            channel_link = context.user_data.get('channel_link')
            
            # Create campaign
            bot_instance.create_campaign(user_id, channel_link, target_followers)
            
            # Clear state
            context.user_data.clear()
            
            await update.message.reply_text(lang_dict['campaign_created'])
            await show_main_menu(update, language)
            
        except ValueError:
            error_text = "يرجى إدخال رقم صحيح" if language == 'ar' else "Please enter a valid number"
            await update.message.reply_text(error_text)

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.warning(f'Update {update} caused error {context.error}')

def main():
    """Main function to run the bot"""
    if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE':
        print("Please set your BOT_TOKEN environment variable or update the token in the code.")
        return
    
    # Create application
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(language_callback, pattern="^lang_"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_error_handler(error_handler)
    
    # Start the bot
    print("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()

