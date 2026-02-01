import os
import librosa
import crepe
from demucs.separate import main
from pychord import find_chords_from_notes
from music21 import stream, chord

# -----------------------------
# ギター抽出（other stem を利用）
# -----------------------------
def extract_guitar(mp3_path, model="mdx_extra", out_dir="separated"):
    """Demucsでギターを強調（実際はother stem）"""
    main(["-n", model, "--out", out_dir, mp3_path])

    song_name = os.path.splitext(os.path.basename(mp3_path))[0]
    # ギターは "other" に含まれている
    return os.path.join(out_dir, model, song_name, "other.wav")

# -----------------------------
# ピッチ推定 → 音名変換
# -----------------------------
def pitch_to_notes(wav_path, sr=16000):
    y, sr = librosa.load(wav_path, sr=sr)
    time, frequency, confidence, activation = crepe.predict(y, sr, viterbi=True)
    notes = [librosa.hz_to_note(f) if f > 0 else None for f in frequency]
    return notes

# -----------------------------
# pychord 用に音名整形
# -----------------------------
def sanitize_notes(notes):
    sanitized = []
    for n in notes:
        if n is None:
            continue
        # C♯4 -> C# に変換、オクターブ削除
        n_clean = n.replace("♯", "#").replace("♭", "b")
        n_clean = ''.join([c for c in n_clean if not c.isdigit()])
        sanitized.append(n_clean)
    return sanitized

# -----------------------------
# music21 用に音名整形
# -----------------------------
def sanitize_notes_for_music21(notes):
    sanitized = []
    for n in notes:
        if n is None:
            continue
        # C♯4 -> C#4, D♭4 -> Db4
        n_clean = n.replace("♯", "#").replace("♭", "b")
        sanitized.append(n_clean)
    return sanitized

# -----------------------------
# コード解析
# -----------------------------
def notes_to_chords(notes, window_size=100):
    chords = []
    for i in range(0, len(notes), window_size):
        window = [n for n in notes[i:i+window_size] if n is not None]
        if window:
            window = sanitize_notes(window)
            chords.append(find_chords_from_notes(window))
    return chords

# -----------------------------
# 楽譜化
# -----------------------------
def chords_to_score(notes, window_size=100):
    s = stream.Stream()
    for i in range(0, len(notes), window_size):
        window = [n for n in notes[i:i+window_size] if n is not None]
        if window:
            window = sanitize_notes_for_music21(window)
            s.append(chord.Chord(window))
    return s

# -----------------------------
# 全体解析
# -----------------------------
def analyze_song(mp3_path):
    # 1. ギター強調音源を取得
    guitar_wav = extract_guitar(mp3_path)

    # 2. ピッチ推定 → 音名
    notes = pitch_to_notes(guitar_wav)

    # 3. コード解析
    chords = notes_to_chords(notes)
    print("解析されたコード例:", chords[:5])  # 最初の数個を表示

    # 4. 楽譜化
    score = chords_to_score(notes)

    # 5. MusicXML に書き出し
    output_path = os.path.splitext(mp3_path)[0] + "_score.musicxml"
    score.write("musicxml", fp=output_path)
    print(f"楽譜ファイルを書き出しました: {output_path}")

    return score

# -----------------------------
# 実行例
# -----------------------------
if __name__ == "__main__":
    analyze_song("c_major.mp3")
