
import os
import subprocess
import textwrap
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1080
HEIGHT = 1920
OUTPUT = "kisah_hikmah.mp4"

CERITA = [
    "Pernahkah kamu merasa lelah dengan kehidupan?",
    "Kamu sudah berusaha, berdoa, dan bersabar. Namun, terkadang keadaan tidak berjalan sesuai harapan.",
    "Ada air mata yang tidak diketahui siapa pun. Ada doa yang hanya kamu dan Allah yang tahu.",
    "Tapi jangan pernah menyerah. Allah berfirman dalam Surah Al-Baqarah ayat 286 bahwa Allah tidak membebani seseorang melainkan sesuai dengan kesanggupannya.",
    "Mungkin hari ini kamu belum mendapatkan apa yang kamu inginkan. Namun, jangan berhenti percaya kepada Allah.",
    "Teruslah berusaha. Perbaiki shalatmu. Perbanyak doamu. Dan serahkan hasilnya kepada Allah.",
    "Ingatlah, tidak semua yang tertunda berarti ditolak. Tetaplah berprasangka baik kepada Allah.",
    "Semoga Allah menguatkan hati kita, melapangkan rezeki kita, dan memberikan ketenangan dalam setiap langkah kehidupan. Aamiin."
]

os.makedirs("segments", exist_ok=True)

def get_font(size):
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(font_path, size)

def create_image(text, index):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#101827")
    draw = ImageDraw.Draw(img)

    # Background gradient
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(12 + ratio * 18)
        g = int(22 + ratio * 24)
        b = int(38 + ratio * 35)
        draw.line((0, y, WIDTH, y), fill=(r, g, b))

    title_font = get_font(42)
    body_font = get_font(52)
    footer_font = get_font(30)

    draw.text(
        (WIDTH // 2, 300),
        "KISAH HIKMAH",
        font=title_font,
        fill="#D8BD83",
        anchor="mm"
    )

    lines = textwrap.wrap(text, width=28)
    line_height = 90
    total_height = len(lines) * line_height
    start_y = (HEIGHT - total_height) // 2

    for i, line in enumerate(lines):
        draw.text(
            (WIDTH // 2, start_y + i * line_height),
            line,
            font=body_font,
            fill="white",
            anchor="mm",
            align="center"
        )

    draw.text(
        (WIDTH // 2, HEIGHT - 150),
        "Semoga menjadi pengingat",
        font=footer_font,
        fill="#D8BD83",
        anchor="mm"
    )

    img.save(f"segments/image_{index}.png")

def generate_video():
    video_parts = []

    for i, sentence in enumerate(CERITA):
        audio_path = f"segments/audio_{i}.mp3"
        image_path = f"segments/image_{i}.png"
        part_path = f"segments/part_{i}.mp4"

        print(f"Membuat scene {i + 1}...")

        # Generate voice narration
        tts = gTTS(text=sentence, lang="id")
        tts.save(audio_path)

        # Generate visual
        create_image(sentence, i)

        # Render video segment
        subprocess.run([
            "ffmpeg", "-y",
            "-loop", "1",
            "-i", image_path,
            "-i", audio_path,
            "-c:v", "libx264",
            "-tune", "stillimage",
            "-c:a", "aac",
            "-b:a", "192k",
            "-pix_fmt", "yuv420p",
            "-shortest",
            "-vf", "scale=1080:1920",
            part_path
        ], check=True)

        video_parts.append(part_path)

    # Join all scenes
    
with open("segments/list.txt", "w", encoding="utf-8") as f:
    for part in video_parts:
        f.write(f"file '{os.path.abspath(part)}'\n")


    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", "segments/list.txt",
        "-c", "copy",
        OUTPUT
    ], check=True)

    print("VIDEO BERHASIL DIBUAT:", OUTPUT)

if __name__ == "__main__":
    generate_video()
