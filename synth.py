# synth.py --- petit synthetiseur audio 100% Python (numpy + module `wave`
# de la bibliotheque standard), sans dependance a un soundfont / DAW externe.
#
# Ce module n'a rien de quantique : il sert uniquement a transformer les
# evenements musicaux produits par rythme.py / melodie.py / mutation.py /
# intrication.py en un fichier .wav ecoutable directement, pour satisfaire
# le livrable "rendu audio" sans obliger a ouvrir un DAW.

import wave
import numpy as np
from dataclasses import dataclass

SR = 44100  # frequence d'echantillonnage


@dataclass
class Event:
    start: float      # date de debut (secondes)
    dur: float        # duree (secondes)
    freq: float = None  # frequence en Hz (None -> evenement percussif)
    waveform: str = "sine"  # 'sine' | 'triangle' | 'saw' | 'square' | 'kick' | 'snare' | 'hihat'
    amp: float = 0.3
    pan: float = 0.0  # -1 (gauche) .. +1 (droite)


def midi_to_freq(midi_note):
    return 440.0 * 2 ** ((midi_note - 69) / 12)


def _enveloppe(n, sr=SR, attack=0.01, decay=0.05, sustain_level=0.7, release=0.08):
    """Enveloppe ADSR (Attack/Decay/Sustain/Release), adaptee a des notes courtes."""
    a = min(int(sr * attack), n)
    r = min(int(sr * release), n - a)
    d = min(int(sr * decay), max(n - a - r, 0))
    s = max(n - a - d - r, 0)
    morceaux = []
    if a > 0:
        morceaux.append(np.linspace(0, 1, a, endpoint=False))
    if d > 0:
        morceaux.append(np.linspace(1, sustain_level, d, endpoint=False))
    if s > 0:
        morceaux.append(np.full(s, sustain_level))
    if r > 0:
        morceaux.append(np.linspace(sustain_level, 0, r, endpoint=True))
    env = np.concatenate(morceaux) if morceaux else np.zeros(n)
    if len(env) < n:
        env = np.concatenate([env, np.zeros(n - len(env))])
    return env[:n]


def _onde(freq, n, sr=SR, waveform="sine"):
    t = np.arange(n) / sr
    if waveform == "sine":
        return np.sin(2 * np.pi * freq * t)
    if waveform == "triangle":
        return 2 / np.pi * np.arcsin(np.sin(2 * np.pi * freq * t))
    if waveform == "saw":
        return 2 * (t * freq - np.floor(0.5 + t * freq))
    if waveform == "square":
        return np.sign(np.sin(2 * np.pi * freq * t))
    raise ValueError(f"waveform inconnue : {waveform}")


def _percussion(n, sr=SR, kind="kick"):
    t = np.arange(n) / sr
    if kind == "kick":
        freq_env = 90 * np.exp(-30 * t) + 40
        phase = 2 * np.pi * np.cumsum(freq_env) / sr
        return np.sin(phase) * np.exp(-18 * t)
    if kind == "snare":
        bruit = np.random.uniform(-1, 1, n)
        tonal = np.sin(2 * np.pi * 180 * t) * np.exp(-40 * t)
        return bruit * np.exp(-25 * t) * 0.7 + tonal * 0.5
    if kind == "hihat":
        bruit = np.random.uniform(-1, 1, n)
        aigu = np.diff(bruit, prepend=0.0)  # filtre passe-haut grossier
        return aigu * np.exp(-60 * t)
    raise ValueError(f"percussion inconnue : {kind}")


def render(events, sr=SR, queue=0.5):
    """Melange une liste d'Event en un signal stereo numpy (n_samples, 2)."""
    if not events:
        return np.zeros((sr, 2))
    fin = max(e.start + e.dur for e in events) + queue
    n_total = int(fin * sr) + 1
    buffer_ = np.zeros((n_total, 2))

    for e in events:
        n = max(int(e.dur * sr), 1)
        if e.freq is None:
            son = _percussion(n, sr, kind=e.waveform)
        else:
            son = _onde(e.freq, n, sr, waveform=e.waveform) * _enveloppe(n, sr)
        son = son * e.amp

        pan_norm = (e.pan + 1) / 2  # 0 = gauche, 1 = droite
        gauche = son * (1 - pan_norm)
        droite = son * pan_norm

        i0 = int(e.start * sr)
        i1 = i0 + n
        buffer_[i0:i1, 0] += gauche
        buffer_[i0:i1, 1] += droite

    pic = np.max(np.abs(buffer_))
    if pic > 1e-9:
        buffer_ = buffer_ / pic * 0.92  # normalisation, marge de securite anti-saturation
    return buffer_


def ecrire_wav(chemin, stereo, sr=SR):
    """Ecrit un signal stereo (float, [-1,1]) en PCM 16 bits, sans dependance
    autre que le module standard `wave`."""
    entiers = np.clip(stereo * 32767, -32768, 32767).astype(np.int16)
    with wave.open(chemin, "w") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(sr)
        f.writeframes(entiers.tobytes())
