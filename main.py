import os
import smtplib
import openai
import gspread
from email.mime.text import MIMEText
from oauth2client.service_account import ServiceAccountCredentials

# --- Config ---
SHEET_NAME = "submit"  
OPENAI_API_KEY = os.getenv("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") # open ai api key
EMAIL_USER = os.getenv("thesheetmusicdirectory.bot.forms@gmail.com")
EMAIL_PASS = os.getenv("MM2014Pm@")
TO_EMAIL = os.getenv("mattialobrano@gmail.com")

# --- Auth Google Sheets ---
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)

sheet = client.open_by_url("<YOUR_GOOGLE_SHEET_URL>").worksheet(SHEET_NAME)
rows = sheet.get_all_records()

if not rows:
    print("No rows found.")
    exit()

last = rows[-1]  # Take latest submission

song_title = last.get("Song Title", "Unknown Title")
artist = last.get("Artist", "Unknown Artist")
source_link = last.get("Source Link", "")
tab_text = last.get("TabText", "")

# --- OpenAI Call ---
openai.api_key = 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

prompt = f"""
Generate a complete HTML page for my site thesheetmusicdirectory.github.io.
Title: {song_title}
Artist: {artist}
Source: {source_link}
Tab text:
{tab_text}

Only output valid HTML <html>...</html>
"""

resp = openai.ChatCompletion.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a web page generator that outputs HTML only."},
        {"role": "user", "content": prompt}
    ],
    temperature=0.1,
    max_tokens=1600
)

html_output = resp["choices"][0]["message"]["content"]

# --- Send Email ---
msg = MIMEText(html_output, "html")
msg["Subject"] = f"New Song Page: {song_title}"
msg["From"] = EMAIL_USER
msg["To"] = TO_EMAIL

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(EMAIL_USER, EMAIL_PASS)
    server.sendmail(EMAIL_USER, TO_EMAIL, msg.as_string())

print(f"✅ Sent song page '{song_title}' to {TO_EMAIL}")
