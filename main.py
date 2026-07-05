# main.py --- Orchestration du "Generateur de musique quantique"
#
# Assemble en une seule piece les 4 sujets "Musique" de la fiche de TP :
#   1) Boite a rythmes quantique      (rythme.py)      -> section Intro
#   2) Generateur de melodie quantique (melodie.py)    -> section Theme
#   3) Mutation quantique de melodie   (mutation.py)   -> section Variation
#   4) Duo de voix intriquees          (intrication.py) -> section Coda
#
# Le script :
#   - tire TOUTE la matiere quantique une seule fois (une seule "performance"),
#   - construit une partition music21 multi-pistes et l'exporte en MIDI,
#   - rend directement un fichier .wav ecoutable via synth.py (sans DAW),
#   - sauvegarde une figure recapitulative (rythme / melodie / mutation / duo),
#   - imprime la table de correspondance etat quantique -> element musical.
#
# Lancer : python main.py

import os
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from music21 import stream, note, chord, meter, tempo, instrument

from rythme import grille_batterie
from melodie import GAMME, melodie, suite_accords
from mutation import muter_pitches
from intrication import duo_intrique
import synth

# ---------------------------------------------------------------------------
# Parametres generaux
# ---------------------------------------------------------------------------
BPM = 100
SPB = 60.0 / BPM  # secondes par temps (par noire)
DOSSIER_SORTIE = "sortie"
os.makedirs(DOSSIER_SORTIE, exist_ok=True)

random_seed_info = None  # (les tirages viennent du simulateur Qiskit, pas de numpy.random, sauf le bruit de percussion)


# ---------------------------------------------------------------------------
# 1) Tirage de TOUTE la matiere quantique (source unique pour MIDI + WAV)
# ---------------------------------------------------------------------------
def generer_matiere_quantique():
    print("Tirage quantique en cours (Qiskit / AerSimulator)...")

    grille_intro = grille_batterie(pas=32, densites={"kick": 0.35, "snare": 0.20, "hihat": 0.55})
    grille_theme = grille_batterie(pas=32, densites={"kick": 0.40, "snare": 0.25, "hihat": 0.70})
    grille_variation = grille_batterie(pas=32, densites={"kick": 0.55, "snare": 0.35, "hihat": 0.40})
    grille_coda = grille_batterie(pas=32, densites={"kick": 0.0, "snare": 0.0, "hihat": 0.15})

    accords_theme = suite_accords(2)
    accords_variation = suite_accords(2)
    accord_coda = suite_accords(1)

    melodie_theme = melodie(16, GAMME)
    melodie_mutee = muter_pitches(melodie_theme, GAMME)

    voix1, voix2 = duo_intrique(8, GAMME)

    print("Tirage termine.")
    return dict(
        grille_intro=grille_intro,
        grille_theme=grille_theme,
        grille_variation=grille_variation,
        grille_coda=grille_coda,
        accords_theme=accords_theme,
        accords_variation=accords_variation,
        accord_coda=accord_coda,
        melodie_theme=melodie_theme,
        melodie_mutee=melodie_mutee,
        voix1=voix1,
        voix2=voix2,
    )


# ---------------------------------------------------------------------------
# 2) Construction de la partition MIDI (music21)
# ---------------------------------------------------------------------------
def _part_percussion(nom, instr, motifs, pitch, ql_pas=0.25):
    p = stream.Part(id=nom)
    p.partName = nom
    p.insert(0, instr)
    for motif in motifs:
        for hit in motif:
            if hit:
                p.append(note.Note(pitch, quarterLength=ql_pas))
            else:
                p.append(note.Rest(quarterLength=ql_pas))
    return p


def _part_silence(nom, instr, quarterLength):
    p = stream.Part(id=nom)
    p.partName = nom
    p.insert(0, instr)
    p.append(note.Rest(quarterLength=quarterLength))
    return p


def _ajouter_notes(p, pitches, ql_note):
    for hauteur in pitches:
        p.append(note.Note(hauteur, quarterLength=ql_note))


def _ajouter_accords(p, accords, ql_accord):
    for nom_accord, pitches in accords:
        p.append(chord.Chord(pitches, quarterLength=ql_accord))


def construire_partition(m):
    score = stream.Score()
    score.insert(0, tempo.MetronomeMark(number=BPM))
    score.insert(0, meter.TimeSignature("4/4"))

    DUREE_SECTION = 8.0  # temps (noires) par section : 2 mesures a 4/4

    # --- Percussions : Kick / Snare / HiHat, actives sur les 4 sections -----
    kick = _part_percussion(
        "Kick", instrument.BassDrum(),
        [m["grille_intro"]["kick"], m["grille_theme"]["kick"], m["grille_variation"]["kick"], m["grille_coda"]["kick"]],
        pitch=35,
    )
    snare = _part_percussion(
        "Snare", instrument.SnareDrum(),
        [m["grille_intro"]["snare"], m["grille_theme"]["snare"], m["grille_variation"]["snare"], m["grille_coda"]["snare"]],
        pitch=38,
    )
    hihat = _part_percussion(
        "HiHat", instrument.HiHatCymbal(),
        [m["grille_intro"]["hihat"], m["grille_theme"]["hihat"], m["grille_variation"]["hihat"], m["grille_coda"]["hihat"]],
        pitch=44,
    )

    # --- Nappe (pad) : silence pendant l'intro, accords quantiques ensuite --
    pad = stream.Part(id="Pad")
    pad.partName = "Pad (nappe quantique)"
    pad.insert(0, instrument.ElectricPiano())
    pad.append(note.Rest(quarterLength=DUREE_SECTION))
    _ajouter_accords(pad, m["accords_theme"], ql_accord=DUREE_SECTION / len(m["accords_theme"]))
    _ajouter_accords(pad, m["accords_variation"], ql_accord=DUREE_SECTION / len(m["accords_variation"]))
    _ajouter_accords(pad, m["accord_coda"], ql_accord=DUREE_SECTION / len(m["accord_coda"]))

    # --- Theme : melodie quantique (silence ailleurs) -----------------------
    mel = stream.Part(id="Melodie")
    mel.partName = "Melodie (theme quantique)"
    mel.insert(0, instrument.Flute())
    mel.append(note.Rest(quarterLength=DUREE_SECTION))
    _ajouter_notes(mel, m["melodie_theme"], ql_note=DUREE_SECTION / len(m["melodie_theme"]))
    mel.append(note.Rest(quarterLength=DUREE_SECTION))
    mel.append(note.Rest(quarterLength=DUREE_SECTION))

    # --- Variation : melodie mutee (silence ailleurs) -----------------------
    var = stream.Part(id="Variation")
    var.partName = "Variation (mutation quantique)"
    var.insert(0, instrument.Violin())
    var.append(note.Rest(quarterLength=DUREE_SECTION))
    var.append(note.Rest(quarterLength=DUREE_SECTION))
    _ajouter_notes(var, m["melodie_mutee"], ql_note=DUREE_SECTION / len(m["melodie_mutee"]))
    var.append(note.Rest(quarterLength=DUREE_SECTION))

    # --- Coda : duo de voix intriquees (silence ailleurs) -------------------
    voix1 = stream.Part(id="DuoVoix1")
    voix1.partName = "Duo intrique - voix 1"
    voix1.insert(0, instrument.Oboe())
    for _ in range(3):
        voix1.append(note.Rest(quarterLength=DUREE_SECTION))
    _ajouter_notes(voix1, m["voix1"], ql_note=DUREE_SECTION / len(m["voix1"]))

    voix2 = stream.Part(id="DuoVoix2")
    voix2.partName = "Duo intrique - voix 2"
    voix2.insert(0, instrument.Clarinet())
    for _ in range(3):
        voix2.append(note.Rest(quarterLength=DUREE_SECTION))
    _ajouter_notes(voix2, m["voix2"], ql_note=DUREE_SECTION / len(m["voix2"]))

    for p in (kick, snare, hihat, pad, mel, var, voix1, voix2):
        score.insert(0, p)

    return score


# ---------------------------------------------------------------------------
# 3) Construction des evenements audio (synth.py) et rendu WAV
# ---------------------------------------------------------------------------
def construire_evenements_audio(m):
    events = []
    t = 0.0  # temps courant (secondes)
    DUREE_SECTION_BEATS = 8.0
    DUREE_SECTION_SEC = DUREE_SECTION_BEATS * SPB
    ql_pas_sec = 0.25 * SPB

    grilles = [m["grille_intro"], m["grille_theme"], m["grille_variation"], m["grille_coda"]]

    # --- Percussions (4 sections) -------------------------------------------
    for grille in grilles:
        for i in range(32):
            debut = t + i * ql_pas_sec
            if grille["kick"][i]:
                events.append(synth.Event(debut, ql_pas_sec * 3, freq=None, waveform="kick", amp=0.9, pan=0.0))
            if grille["snare"][i]:
                events.append(synth.Event(debut, ql_pas_sec * 3, freq=None, waveform="snare", amp=0.7, pan=0.0))
            if grille["hihat"][i]:
                events.append(synth.Event(debut, ql_pas_sec * 1.5, freq=None, waveform="hihat", amp=0.35, pan=0.3))
        t += DUREE_SECTION_SEC

    # --- Pad : silence intro puis accords tenus ------------------------------
    t_pad = DUREE_SECTION_SEC  # demarre a la section Theme
    for accords, n_sections in ((m["accords_theme"], 1), (m["accords_variation"], 1), (m["accord_coda"], 1)):
        dur_accord = DUREE_SECTION_SEC / len(accords)
        for _, pitches in accords:
            for p in pitches:
                events.append(synth.Event(t_pad, dur_accord * 0.98, freq=synth.midi_to_freq(p),
                                           waveform="sine", amp=0.10, pan=0.0))
            t_pad += dur_accord

    # --- Melodie theme (section 2) ------------------------------------------
    t_mel = DUREE_SECTION_SEC
    dur_note = DUREE_SECTION_SEC / len(m["melodie_theme"])
    for p in m["melodie_theme"]:
        events.append(synth.Event(t_mel, dur_note * 0.95, freq=synth.midi_to_freq(p),
                                   waveform="triangle", amp=0.35, pan=-0.2))
        t_mel += dur_note

    # --- Variation (section 3) ------------------------------------------
    t_var = 2 * DUREE_SECTION_SEC
    dur_note = DUREE_SECTION_SEC / len(m["melodie_mutee"])
    for p in m["melodie_mutee"]:
        events.append(synth.Event(t_var, dur_note * 0.95, freq=synth.midi_to_freq(p),
                                   waveform="saw", amp=0.25, pan=0.2))
        t_var += dur_note

    # --- Duo intrique (section 4, coda) --------------------------------
    t_duo = 3 * DUREE_SECTION_SEC
    dur_note = DUREE_SECTION_SEC / len(m["voix1"])
    for p1, p2 in zip(m["voix1"], m["voix2"]):
        events.append(synth.Event(t_duo, dur_note * 0.9, freq=synth.midi_to_freq(p1),
                                   waveform="sine", amp=0.30, pan=-0.6))
        events.append(synth.Event(t_duo, dur_note * 0.9, freq=synth.midi_to_freq(p2),
                                   waveform="sine", amp=0.30, pan=0.6))
        t_duo += dur_note

    return events


# ---------------------------------------------------------------------------
# 4) Visualisation recapitulative (pour la note de synthese)
# ---------------------------------------------------------------------------
def visualiser(m, chemin_png):
    fig, axes = plt.subplots(3, 1, figsize=(9, 8))

    # Rythme (section Theme)
    ax = axes[0]
    for i, piste in enumerate(["kick", "snare", "hihat"]):
        motif = m["grille_theme"][piste]
        xs = [j for j, v in enumerate(motif) if v]
        ax.scatter(xs, [i] * len(xs), marker="s", s=40)
    ax.set_yticks([0, 1, 2])
    ax.set_yticklabels(["kick", "snare", "hihat"])
    ax.set_xlabel("pas (16e de note)")
    ax.set_title("Grille rythmique quantique - section Theme")

    # Melodie vs mutation (indices de gamme)
    ax = axes[1]
    idx_theme = [GAMME.index(p) for p in m["melodie_theme"]]
    idx_mutee = [GAMME.index(p) for p in m["melodie_mutee"]]
    ax.plot(idx_theme, marker="o", label="theme")
    ax.plot(idx_mutee, marker="x", label="mutation")
    ax.set_ylabel("degre de gamme (0-7)")
    ax.set_xlabel("note n°")
    ax.set_title("Melodie originale vs. mutation quantique")
    ax.legend()

    # Duo intrique
    ax = axes[2]
    idx_v1 = [GAMME.index(p) for p in m["voix1"]]
    idx_v2 = [GAMME.index(p) for p in m["voix2"]]
    ax.plot(idx_v1, marker="o", label="voix 1")
    ax.plot(idx_v2, marker="x", label="voix 2")
    registre = [1 if i >= 4 else 0 for i in idx_v1]
    ax.step(range(len(registre)), [r * 7 for r in registre], where="mid",
            linestyle=":", color="gray", label="registre partage (intrique)")
    ax.set_ylabel("degre de gamme (0-7)")
    ax.set_xlabel("note n°")
    ax.set_title("Duo de voix intriquees (registre grave/aigu correle)")
    ax.legend()

    fig.tight_layout()
    fig.savefig(chemin_png, dpi=140)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 5) Table de correspondance (affichee + sauvegardee en texte)
# ---------------------------------------------------------------------------
def table_correspondance_texte(m):
    lignes = [
        "TABLE DE CORRESPONDANCE - ETAT QUANTIQUE -> ELEMENT MUSICAL",
        "=" * 60,
        "",
        "[Rythme quantique] (rythme.py)",
        "  RY(theta) avec theta = 2*arcsin(sqrt(densite)) sur un qubit,",
        "  puis mesure : P(1) = densite.",
        "  mesure = 1 -> frappe jouee | mesure = 0 -> silence.",
        f"  Densites tirees (section Theme) : kick={0.40}, snare={0.25}, hihat={0.70}",
        "",
        "[Melodie quantique] (melodie.py)",
        "  3 qubits + H (superposition uniforme) + mesure -> entier 0..7",
        "  -> indice dans la gamme de Do majeur GAMME[i].",
        f"  Theme genere   : {m['melodie_theme']}",
        "",
        "[Nappe / accord quantique] (melodie.py)",
        "  2 qubits + H + mesure -> entier 0..3 -> accord parmi {I, IV, V, vi}.",
        f"  Accords theme     : {[n for n, _ in m['accords_theme']]}",
        f"  Accords variation : {[n for n, _ in m['accords_variation']]}",
        f"  Accord coda       : {[n for n, _ in m['accord_coda']]}",
        "",
        "[Mutation quantique] (mutation.py)",
        "  2 qubits + H + mesure -> 4 issues equiprobables :",
        "  00 garder | 01 monter d'un degre | 10 descendre d'un degre | 11 remplacer",
        f"  Theme  : {m['melodie_theme']}",
        f"  Mutant : {m['melodie_mutee']}",
        "",
        "[Duo de voix intriquees] (intrication.py)",
        "  Etat de Bell (H + CX) entre un qubit 'maitre' et son miroir : le bit",
        "  de registre (grave/aigu) est PARTAGE entre les deux voix (intrication),",
        "  chaque voix ayant en plus 2 qubits de variation independants.",
        f"  Voix 1 : {m['voix1']}",
        f"  Voix 2 : {m['voix2']}",
    ]
    return "\n".join(lignes)


# ---------------------------------------------------------------------------
# Point d'entree
# ---------------------------------------------------------------------------
def main():
    m = generer_matiere_quantique()

    score = construire_partition(m)
    chemin_midi = os.path.join(DOSSIER_SORTIE, "melodie_quantique.mid")
    score.write("midi", fp=chemin_midi)
    print(f"MIDI exporte : {chemin_midi}")

    events = construire_evenements_audio(m)
    signal = synth.render(events)
    chemin_wav = os.path.join(DOSSIER_SORTIE, "rendu_quantique.wav")
    synth.ecrire_wav(chemin_wav, signal)
    print(f"WAV exporte  : {chemin_wav}  ({len(signal) / synth.SR:.1f} s)")

    chemin_png = os.path.join(DOSSIER_SORTIE, "apercu_quantique.png")
    visualiser(m, chemin_png)
    print(f"Figure exportee : {chemin_png}")

    texte = table_correspondance_texte(m)
    chemin_txt = os.path.join(DOSSIER_SORTIE, "table_correspondance.txt")
    with open(chemin_txt, "w", encoding="utf-8") as f:
        f.write(texte)
    print(f"Table de correspondance exportee : {chemin_txt}")

    chemin_json = os.path.join(DOSSIER_SORTIE, "matiere_quantique.json")
    with open(chemin_json, "w", encoding="utf-8") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)
    print(f"Donnees brutes exportees : {chemin_json}")

    print()
    print(texte)


if __name__ == "__main__":
    main()
