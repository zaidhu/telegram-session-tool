import os
import asyncio
from dotenv import load_dotenv
from pyrogram import Client, filters
from pyromod import listen
from telethon import TelegramClient
from telethon.sessions import StringSession

load_dotenv()

API_ID = int(os.getenv("API_ID", 14688437))
API_HASH = os.getenv("API_HASH", "5310285db722d1dceb128b88772d53a6")
BOT_TOKEN = os.getenv("BOT_TOKEN")

app = Client("session_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

@app.on_message(filters.command("start"))
async def start(client, message):
    await message.reply_text(
        "Welcome! I can help you generate Telegram Session Strings.\n\n"
        "Use /generate to start the process."
    )

@app.on_message(filters.command("generate"))
async def generate_session(client, message):
    chat = message.chat
    
    # Ask for library choice
    choice_msg = await chat.ask(
        "Which library do you want to generate a session for?\n"
        "1. Telethon\n"
        "2. Pyrogram (V2)"
    )
    choice = choice_msg.text
    
    phone_msg = await chat.ask("Please enter your phone number (with country code):")
    phone = phone_msg.text
    
    await message.reply_text("Attempting to send OTP...")
    
    if choice == "1":
        # Telethon logic
        t_client = TelegramClient(StringSession(), API_ID, API_HASH)
        await t_client.connect()
        try:
            await t_client.send_code_request(phone)
            otp_msg = await chat.ask("Enter the OTP sent to your Telegram:")
            await t_client.sign_in(phone, otp_msg.text)
            session = t_client.session.save()
            await message.reply_text(f"Your Telethon Session:\n`{session}`")
        except Exception as e:
            await message.reply_text(f"Error: {e}")
        finally:
            await t_client.disconnect()
            
    elif choice == "2":
        # Pyrogram logic
        p_client = Client(":memory:", api_id=API_ID, api_hash=API_HASH)
        await p_client.connect()
        try:
            code_obj = await p_client.send_code(phone)
            otp_msg = await chat.ask("Enter the OTP sent to your Telegram:")
            await p_client.sign_in(phone, code_obj.phone_code_hash, otp_msg.text)
            session = await p_client.export_session_string()
            await message.reply_text(f"Your Pyrogram Session:\n`{session}`")
        except Exception as e:
            await message.reply_text(f"Error: {e}")
        finally:
            await p_client.stop()
    else:
        await message.reply_text("Invalid choice. Start over with /generate")

if __name__ == "__main__":
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN not found in environment.")
    else:
        print("Bot is starting...")
        app.run()
