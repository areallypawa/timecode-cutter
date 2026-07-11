import os
import subprocess

# Путь к видео (должно лежать рядом со скриптом и называться input.mp4)
script_dir = os.path.dirname(os.path.abspath(__file__))
input_file = os.path.join(script_dir, "foo.mp4")

# Проверка наличия видео
if not os.path.exists(input_file):
    print(f"❌ НЕ НАЙДЕНО видео! Ищи по пути: {input_file}")
    print("Переименуй своё видео в input.mp4 и положи в ту же папку, где code.py")
    exit(1)

print("✅ Видео найдено:", input_file)
print("🔍 Проверяю доступность ffmpeg...")

# Проверяем, видит ли система ffmpeg
try:
    result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception("FFmpeg вернул ошибку при проверке версии")
    print("✅ FFmpeg найден и готов к работе!")
except FileNotFoundError:
    print("❌ ОШИБКА: Команда 'ffmpeg' не найдена!")
    print("⚠️ Ты установил ffmpeg, но НЕ ПЕРЕЗАПУСТИЛ редактор кода или терминал.")
    print("Пожалуйста, полностью закрой VS Code/PyCharm/терминал и открой заново.")
    exit(1)
except Exception as e:
    print(f"❌ Ошибка проверки FFmpeg: {e}")
    exit(1)

# Твои таймкоды
timecodes = [
  "00:00:00.000", "00:03:29.941", "00:07:01.561", "00:09:02.487", "00:11:33.645",
  "00:14:45.111", "00:19:37.349", "00:22:42.098", "00:26:32.193", "00:27:52.811",
  "00:30:08.852", "00:32:13.138", "00:36:58.658", "00:39:26.456", "00:40:00.047",
  "00:40:57.151", "00:42:27.845", "00:44:01.899", "00:45:44.350", "00:46:44.813",
  "00:48:02.072"
]

def to_seconds(t: str) -> float:
    h, m, s = t.split(":")
    return float(h) * 3600 + float(m) * 60 + float(s)

secs = [to_seconds(t) for t in timecodes]

# Режем сегменты между таймкодами
for i in range(len(secs) - 1):
    start = secs[i]
    duration = secs[i+1] - start
    if duration <= 0:
        continue
    
    out_file = os.path.join(script_dir, f"Footage_{i+1:03d}.mp4")
    print(f"✂️ Режу сегмент {i+1}/{len(secs)-1}: {out_file} ({start:.3f} s -> {start+duration:.3f} s)")

    cmd = [
        "ffmpeg",
        "-i", input_file,
        "-ss", str(start),
        "-t", str(duration),
        "-c", "copy",   # Без перекодирования (быстро и без потери качества)
        "-y",           # Автоматически перезаписывать, если файл есть
        out_file
    ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("❌ Ошибка FFmpeg при нарезке сегмента:")
        print(res.stderr)
        exit(1)

# Последний сегмент (от последнего таймкода до конца)
last_start = secs[-1]
out_last = os.path.join(script_dir, "Footage_last.mp4")
print(f"✂️ Режу последний сегмент: {out_last} (от {last_start:.3f} с до конца)")

cmd_last = [
    "ffmpeg",
    "-i", input_file,
    "-ss", str(last_start),
    "-c", "copy",
    "-y",
    out_last
]
res_last = subprocess.run(cmd_last, capture_output=True, text=True)
if res_last.returncode != 0:
    print("❌ Ошибка FFmpeg (последний сегмент):")
    print(res_last.stderr)
    exit(1)

print("🎉 ГОТОВО! Все файлы сохранены в папке проекта.")
