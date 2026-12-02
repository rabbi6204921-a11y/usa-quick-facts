
import os
import json
import random
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)

FACTS = [
    ("DID YOU KNOW?", "Alaska is the largest state in the USA."),
    ("AMAZING USA!", "The United States has 50 states."),
    ("USA FACT!", "The Statue of Liberty was a gift from France."),
    ("DID YOU KNOW?", "The Grand Canyon is in Arizona."),
    ("USA HISTORY!", "Washington, D.C. is the capital of the USA.")
]

def make_video():
    fact = random.choice(FACTS)

    title, detail = fact
    narration = f"{title} {detail} Follow USA Quick Facts for more amazing facts!"

    print("Creating English voice...")
    gTTS(text=narration, lang="en").save(str(OUTPUT / "voice.mp3"))

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    title_font = ImageFont.truetype(font_path, 85)
    text_font = ImageFont.truetype(font_path, 58)

    print("Creating video scenes...")

    for i in range(5):
        img = Image.new("RGB", (1080, 1920), (15, 30 + i * 10, 75))
        draw = ImageDraw.Draw(img)

        draw.text((540, 430), "USA QUICK FACTS",
                  font=title_font, fill="yellow", anchor="mm")

        draw.text((540, 850), title,
                  font=title_font, fill="white", anchor="mm")

        draw.multiline_text((540, 1050), detail,
                            font=text_font, fill="white",
                            anchor="mm", align="center",
                            spacing=25)

        draw.text((540, 1550), "FOLLOW FOR MORE!",
                  font=text_font, fill="yellow", anchor="mm")

        img.save(OUTPUT / f"scene{i}.png")

    with open(OUTPUT / "scenes.txt", "w") as f:
        for i in range(5):
            f.write(f"file 'scene{i}.png'\n")
            f.write("duration 6\n")
        f.write("file 'scene4.png'\n")

    print("Making final video...")

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(OUTPUT / "scenes.txt"),
        "-i", str(OUTPUT / "voice.mp3"),
        "-vf", "fps=30,format=yuv420p",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        "-movflags", "+faststart",
        str(OUTPUT / "usa_quick_facts.mp4")
    ], check=True)

    print("Video created successfully!")

def upload_video():
    token = os.environ.get("YOUTUBE_TOKEN_JSON")

    if not token:
        print("YouTube upload is not configured yet.")
        return

    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    credentials = Credentials.from_authorized_user_info(
        json.loads(token),
        scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )

    if credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    youtube = build("youtube", "v3", credentials=credentials)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": "Amazing USA Facts! 🇺🇸 #Shorts",
                "description": "Discover amazing facts about the United States!",
                "tags": ["USA", "Facts", "Shorts"],
                "categoryId": "27"
            },
            "status": {
                "privacyStatus": "private",
                "selfDeclaredMadeForKids": False
            }
        },
        media_body=MediaFileUpload(
            str(OUTPUT / "usa_quick_facts.mp4"),
            mimetype="video/mp4",
            resumable=True
        )
    )

    result = request.execute()
    print("YouTube video uploaded:", result["id"])

if __name__ == "__main__":
    make_video()
    upload_video()
