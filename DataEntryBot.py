import pandas as pd 
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import gspread

# ----Configuration----

TELEGRAM_TOKEN = '7628791107:AAGyknmv_XesyM1D9pIGB4c2fe0GniudMZU'
CREDENTIALS_FILE ="credentials.json"
GOOGLE_SHEET_NAME='PartTimeWorksDataSheet'

# --- Google Sheets Authentication (runs once at startup) ---
try:
    # Authenticate using the service account
    gc = gspread.service_account(filename=CREDENTIALS_FILE)
    # Open the spreadsheet by its name
    sh = gc.open(GOOGLE_SHEET_NAME)
    # Select the first worksheet
    wks = sh.sheet1
    print("Successfully connected to Google Sheet.")
except Exception as e:
    print(f"Error connecting to Google Sheets: {e}")
    # Exit if we can't connect, as the bot is useless without it
    exit()

# --- Core Function to Handle Messages ---
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Appends a new row to the Google Sheet with message data."""
    
    user = update.message.from_user
    
    # 1. Prepare the data row as a list
    # The order MUST match the header order in your Google Sheet
    new_row = [
        user.id,
        user.username,
        user.first_name,
        user.last_name,
        update.message.text,
        update.message.date.replace(tzinfo=None).isoformat() # TZ-naive ISO format string
    ]

    try:
        # 2. Append the new row to the worksheet
        wks.append_row(new_row)
        
        # 3. Send confirmation to the user
        await update.message.reply_text('Data saved to Google Sheet! ✅')
        
    except Exception as e:
        print(f"Error appending row to Google Sheet: {e}")
        await update.message.reply_text('Sorry, there was an error saving your data.')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Sends a welcome message."""
    await update.message.reply_text('Hi! Send me any message and I will save it to our Google Sheet.')

# --- Main Bot Setup ---
def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()