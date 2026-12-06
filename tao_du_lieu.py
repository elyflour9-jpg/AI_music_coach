import os
import numpy as np
from scipy.io.wavfile import write
import matplotlib.pyplot as plt
import matplotlib.patches as patches

os.makedirs("assets/chords", exist_ok=True)
os.makedirs("assets/audio", exist_ok=True)

sample_rate = 44100

# 1. TẠO ÂM THANH HỢP ÂM MẪU CHO 3 NHẠC CỤ
chords_freqs = {
    "C": (261.63, 329.63, 392.00),
    "G": (196.00, 246.94, 293.66),
    "Am": (220.00, 261.63, 329.63),
    "Em": (164.81, 196.00, 246.94),
    "F": (174.61, 220.00, 261.63),
    "Dm": (146.83, 174.61, 220.00)
}

def make_chord_sound(freqs, inst_type):
    t = np.linspace(0, 1.3, int(sample_rate * 1.3), False)
    wave = np.zeros_like(t)
    for f in freqs:
        if inst_type == "guitar":
            w = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t)
            env = np.exp(-2.5 * t)
        elif inst_type == "piano":
            w = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.1 * np.sin(6 * np.pi * f * t)
            env = np.exp(-1.5 * t)
        else:
            w = 0.6 * np.sin(2 * np.pi * f * t) + 0.4 * (2 * (t * f - np.floor(0.5 + t * f)))
            env = np.minimum(1.0, t * 4) * np.minimum(1.0, (1.3 - t) * 4)
        wave += w * env
    return wave / np.max(np.abs(wave))

progressions = {
    "canon": ("C", "G", "Am", "Em", "F", "C", "F", "G"),
    "ballad": ("C", "G", "Am", "F"),
    "pop": ("Am", "F", "C", "G")
}

for inst in ("guitar", "piano", "violin"):
    for prog_name, chord_list in progressions.items():
        full_song = np.concatenate(tuple(make_chord_sound(chords_freqs[c], inst) for c in chord_list))
        write(f"assets/audio/{inst}_{prog_name}.wav", sample_rate, np.int16(full_song * 32767))

# 2. TẠO GIAI ĐIỆU HÁT MẪU NGÂN CHUẨN CAO ĐỘ TỪNG BÀI
N = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
    "G4": 392.00, "A4": 440.00, "B4": 493.88, "C5": 523.25,
    "D5": 587.33, "E5": 659.25, "REST": 0.0
}

song_melodies = {
    "song_1": (
        ("E4", 0.45), ("G4", 0.45), ("A4", 0.45), ("C5", 0.9), ("REST", 0.2),
        ("A4", 0.45), ("G4", 0.45), ("E4", 0.45), ("G4", 0.9)
    ),
    "song_2": (
        ("E4", 0.35), ("G4", 0.35), ("A4", 0.45), ("G4", 0.35), ("E4", 0.35),
        ("D4", 0.35), ("E4", 0.35), ("G4", 0.45), ("C4", 0.8)
    ),
    "song_3": (
        ("G4", 0.35), ("E4", 0.35), ("G4", 0.45), ("E4", 0.35), ("G4", 0.35),
        ("A4", 0.45), ("G4", 0.35), ("E4", 0.35), ("D4", 0.7)
    ),
    "song_4": (
        ("C4", 0.35), ("D4", 0.35), ("E4", 0.45), ("G4", 0.45), ("E4", 0.35),
        ("D4", 0.35), ("E4", 0.35), ("G4", 0.45), ("A4", 0.45), ("G4", 0.8)
    ),
    "song_5": (
        ("E4", 0.4), ("G4", 0.4), ("A4", 0.5), ("G4", 0.4), ("E4", 0.4),
        ("D4", 0.4), ("E4", 0.4), ("D4", 0.4), ("C4", 0.8)
    ),
    "song_6": (
        ("A4", 0.4), ("G4", 0.4), ("E4", 0.45), ("D4", 0.4), ("C4", 0.4), ("D4", 0.8)
    ),
    "song_7": (
        ("G4", 0.6), ("E4", 0.35), ("G4", 0.35), ("A4", 0.45), ("G4", 0.35),
        ("E4", 0.35), ("D4", 0.35), ("C4", 0.4), ("D4", 0.8)
    ),
    "song_8": (
        ("A4", 0.35), ("A4", 0.35), ("G4", 0.35), ("A4", 0.5), ("REST", 0.15),
        ("E4", 0.35), ("G4", 0.35), ("A4", 0.35), ("C5", 0.35), ("B4", 0.35), ("A4", 0.7)
    )
}

def make_vocal_note(freq, dur):
    t = np.linspace(0, dur, int(sample_rate * dur), False)
    if freq == 0.0:
        return np.zeros_like(t)
    vibrato = 1.0 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1.0, t * 3)
    f_t = freq * vibrato
    vocal = (
        1.0 * np.sin(2 * np.pi * f_t * t) +
        0.55 * np.sin(4 * np.pi * f_t * t) +
        0.25 * np.sin(6 * np.pi * f_t * t) +
        0.10 * np.sin(8 * np.pi * f_t * t)
    )
    attack = np.minimum(1.0, t / 0.06)
    release = np.minimum(1.0, (dur - t) / 0.08)
    return vocal * attack * release

for song_id, notes in song_melodies.items():
    wave_parts = tuple(make_vocal_note(N[note], dur) for note, dur in notes)
    full_vocal = np.concatenate(wave_parts)
    full_vocal = full_vocal / np.max(np.abs(full_vocal))
    write(f"assets/audio/vocal_{song_id}.wav", sample_rate, np.int16(full_vocal * 32767))

# 3. VẼ 18 HÌNH HỢP ÂM CHO GUITAR, PIANO, VIOLIN
guitar_shapes = {
    "C": ((2, 1), (4, 2), (5, 3)), "G": ((5, 2), (6, 3), (1, 3)),
    "Am": ((2, 1), (4, 2), (3, 2)), "Em": ((5, 2), (4, 2)),
    "F": ((1, 1), (2, 1), (3, 2), (4, 3)), "Dm": ((1, 1), (3, 2), (2, 3))
}
piano_keys = {
    "C": (0, 2, 4), "G": (4, 6, 8), "Am": (5, 7, 9),
    "Em": (2, 4, 6), "F": (3, 5, 7), "Dm": (1, 3, 5)
}
violin_shapes = {
    "C": ((1, 3), (2, 2)), "G": ((1, 0), (2, 0)), "Am": ((2, 0), (3, 0)),
    "Em": ((3, 1), (4, 0)), "F": ((1, 1), (2, 1)), "Dm": ((2, 0), (3, 3))
}

for chord in ("C", "G", "Am", "Em", "F", "Dm"):
    fig, ax = plt.subplots(figsize=(3, 3.5))
    for i in range(1, 7): ax.plot((i, i), (0, 4), color="black", lw=1.5)
    for j in range(5): ax.plot((1, 6), (j, j), color="gray", lw=2 if j==4 else 1)
    for string, fret in guitar_shapes[chord]:
        ax.add_patch(patches.Circle((7 - string, 4.5 - fret), 0.25, color="#e74c3c"))
    ax.set_xlim(0.5, 6.5); ax.set_ylim(-0.2, 4.5); ax.axis("off")
    ax.set_title(f"Guitar - {chord}", fontsize=14, fontweight="bold")
    plt.savefig(f"assets/chords/guitar_{chord}.png", bbox_inches="tight"); plt.close()

    fig, ax = plt.subplots(figsize=(4, 2.5))
    for k in range(10):
        color = "#3498db" if k in piano_keys[chord] else "white"
        ax.add_patch(patches.Rectangle((k, 0), 1, 4, facecolor=color, edgecolor="black"))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")
    ax.set_title(f"Piano - {chord}", fontsize=14, fontweight="bold")
    plt.savefig(f"assets/chords/piano_{chord}.png", bbox_inches="tight"); plt.close()

    fig, ax = plt.subplots(figsize=(3, 3.5))
    for i in range(1, 5): ax.plot((i, i), (0, 4), color="#8e44ad", lw=2)
    for j in range(1, 4): ax.plot((1, 4), (j, j), color="lightgray", ls="--")
    for string, pos in violin_shapes[chord]:
        y = 3.8 if pos == 0 else 4.5 - pos
        c = "#2ecc71" if pos == 0 else "#e67e22"
        ax.add_patch(patches.Circle((string, y), 0.22, color=c))
    ax.set_xlim(0.5, 4.5); ax.set_ylim(-0.2, 4.5); ax.axis("off")
    ax.set_title(f"Violin - {chord}", fontsize=13, fontweight="bold")
    plt.savefig(f"assets/chords/violin_{chord}.png", bbox_inches="tight"); plt.close()

print("HOAN TAT! Da tao xong toan bo du lieu am thanh va hinh anh.")