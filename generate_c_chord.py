import numpy as np
from scipy.io import wavfile
from pydub import AudioSegment
import os

def generate_chord(frequencies, duration=2.0, sample_rate=44100, amplitude=0.5):
    """
    Cコード（Cメジャートライアド）を生成する関数
    Cコードの構成音: C4(261.63Hz), E4(329.63Hz), G4(392.00Hz)
    """
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # 各周波数の正弦波を生成
    chord_wave = np.zeros_like(t)
    for freq in frequencies:
        chord_wave += amplitude * np.sin(2 * np.pi * freq * t)
    
    # 波形を正規化
    chord_wave = chord_wave / np.max(np.abs(chord_wave))
    
    # 16ビット整数に変換
    chord_wave = np.int16(chord_wave * 32767)
    
    return chord_wave, sample_rate

def save_audio(waveform, sample_rate, filename):
    """WAVファイルとして保存"""
    wavfile.write(filename, sample_rate, waveform)
    print(f"Saved: {filename}")

def convert_to_mp3(wav_filename, mp3_filename):
    """WAVをMP3に変換"""
    audio = AudioSegment.from_wav(wav_filename)
    audio.export(mp3_filename, format="mp3")
    print(f"Converted to MP3: {mp3_filename}")

def main():
    # Cメジャートライアドの周波数（C4, E4, G4）
    c_major_frequencies = [261.63, 329.63, 392.00]  # C4, E4, G4
    
    # オクターブ違いのバリエーション（必要に応じて選択）
    # c_major_frequencies_low = [130.81, 164.81, 196.00]  # C3, E3, G3
    # c_major_frequencies_high = [523.25, 659.25, 783.99]  # C5, E5, G5
    
    # 生成パラメータ
    duration = 3.0  # 3秒間
    filename_base = "c_major_chord"
    
    # WAVファイル生成
    waveform, sample_rate = generate_chord(c_major_frequencies, duration)
    wav_filename = f"{filename_base}.wav"
    save_audio(waveform, sample_rate, wav_filename)
    
    # MP3に変換
    mp3_filename = f"{filename_base}.mp3"
    convert_to_mp3(wav_filename, mp3_filename)
    
    # 一時的なWAVファイルを削除（必要なければコメントアウト）
    os.remove(wav_filename)
    print("Temporary WAV file removed")

if __name__ == "__main__":
    main()