import librosa
import numpy as np
import json

# ------------------------------
# 基本周波数とコードマッピング
# ------------------------------
NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NOTE_FREQS = np.array([261.63, 277.18, 293.66, 311.13, 329.63, 349.23,
                       369.99, 392.00, 415.30, 440.00, 466.16, 493.88])

# 基本コード（メジャーのみ簡易）
CODES = {
    "C": [0, 4, 7],    # C E G
    "D": [2, 6, 9],
    "E": [4, 8, 11],
    "F": [5, 9, 0],
    "G": [7, 11, 2],
    "A": [9, 1, 4],
    "B": [11, 3, 6],
    # マイナーコード追加例
    "Cm": [0, 3, 7],
    "Dm": [2, 5, 9],
    "Em": [4, 7, 11],
    "Fm": [5, 8, 0],
    "Gm": [7, 10, 2],
    "Am": [9, 0, 4],
    "Bm": [11, 2, 6]
}

# ------------------------------
# FFTで複数ピーク抽出して近似コード判定
# ------------------------------
def detect_chord(y, sr):
    fft = np.fft.rfft(y)
    freqs = np.fft.rfftfreq(len(y), 1/sr)
    magnitudes = np.abs(fft)

    # 上位5ピークの周波数を取得
    top_idx = magnitudes.argsort()[-5:]
    top_freqs = freqs[top_idx]

    # 近いノートにマッピング
    detected_notes = []
    for f in top_freqs:
        idx = (np.abs(NOTE_FREQS - f)).argmin()
        detected_notes.append(idx)

    # コード照合（シンプル）
    for code_name, code_notes in CODES.items():
        if all(note in detected_notes for note in code_notes):
            return code_name
    # 該当なければ最も強い音を返す
    return NOTE_NAMES[detected_notes[0]]

# ------------------------------
# 音声読み込み
# ------------------------------
audio_path = "c_major.mp3"
y, sr = librosa.load(audio_path, sr=22050, mono=True)

# ------------------------------
# 無音区間で分割
# ------------------------------
intervals = librosa.effects.split(y, top_db=20)
progression = []

for start, end in intervals:
    y_segment = y[start:end]
    chord = detect_chord(y_segment, sr)
    progression.append({
        "start_time": round(start/sr, 2),
        "end_time": round(end/sr, 2),
        "chord": chord
    })

# ------------------------------
# 結果出力
# ------------------------------
output_json = json.dumps(progression, indent=2)
print(output_json)

with open("chord_progression.json", "w") as f:
    f.write(output_json)

print("コード進行解析完了 → chord_progression.json に保存されました")
