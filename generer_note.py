# generer_note.py --- construit la note de synthese (1 page) a partir d'un
# tirage quantique frais. A lancer apres avoir ecoute/arrange melodie.py.

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from docx import Document
from docx.shared import Cm

from melodie import GAMME, melodie, nappe, duo_intrique

NOMS_ACCORDS = {tuple(v): n for n, v in zip(["I", "IV", "V", "vi"], [
    [60, 64, 67], [65, 69, 72], [67, 71, 74], [57, 60, 64],
])}


def figure_melodie(theme, chemin="melodie_apercu.png"):
    degres = [GAMME.index(n) for n, _ in theme]
    plt.figure(figsize=(6, 2.5))
    plt.plot(degres, marker="o")
    plt.title("Melodie tiree par la marche quantique")
    plt.xlabel("note n°")
    plt.ylabel("degre de gamme (0-7)")
    plt.tight_layout()
    plt.savefig(chemin, dpi=140)
    plt.close()
    return chemin


def main():
    theme = melodie(12)
    duree_theme = sum(d for _, d in theme)
    accords = nappe(3, duree_theme)
    voix1, voix2 = duo_intrique(6)

    chemin_fig = figure_melodie(theme)

    doc = Document()

    doc.add_heading("Générateur de musique quantique", level=1)
    doc.add_paragraph(
        "TP Initiation à l'informatique quantique — Binôme : Thafat KANEM & Yanis MORIN"
    )

    doc.add_heading("Le sujet", level=2)
    doc.add_paragraph(
        "Nous avons choisi le sujet 9, Générateur de musique quantique. L'idée : une "
        "mélodie n'est plus écrite note par note, elle sort de la mesure d'un circuit "
        "quantique. Le fichier quantum_core.py fourni dans l'énoncé nous sert de socle ; "
        "tout le reste tient dans melodie.py."
    )

    doc.add_heading("Ce que le circuit fait vraiment", level=2)
    doc.add_paragraph(
        "Trois idées du sujet sont utilisées, chacune avec un circuit très court :"
    )
    doc.add_paragraph(
        "Mesure → note. Un premier essai tirait chaque note indépendamment et "
        "uniformément sur les 8 degrés de la gamme : ça sautait dans tous les sens, "
        "aucune ligne mélodique ne se dégageait. On a gardé le même circuit (3 qubits, "
        "porte H, mesure — 8 issues équiprobables) mais changé ce que chaque résultat "
        "représente : au lieu d'un degré, c'est un pas (-2 à +2), et plusieurs des 8 "
        "issues pointent vers un petit pas plutôt qu'un grand. La mélodie avance donc "
        "presque toujours degré par degré, avec de temps en temps un saut de tierce, "
        "et se referme sur la tonique à la dernière note.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Superposition → nappe. Un registre de deux qubits (4 issues) choisit un "
        "accord tenu en fond plutôt qu'une note isolée. L'accord reste indéterminé "
        "jusqu'à la mesure, comme la note.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Intrication → voix. Une paire de qubits en état de Bell (H puis CX) ne renvoie "
        "jamais '01' ou '10', seulement '00' ou '11' : les deux mesures sont corrélées. "
        "On s'en sert pour décider si une seconde voix double la mélodie à l'unisson ou "
        "à la tierce — ce choix n'est pas indépendant d'une note à l'autre, il vient du "
        "même tirage intriqué que la voix principale.",
        style="List Bullet",
    )

    doc.add_heading("Table de correspondance", level=2)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light List Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "Circuit"
    hdr[1].text = "Résultat de mesure"
    hdr[2].text = "Élément musical"
    lignes = [
        ("3 qubits, H, mesure", "8 issues, mappées sur un pas (-2..+2)", "avance de la mélodie sur la gamme"),
        ("2 qubits, H, mesure", "entier 0-3", "accord tenu (I, IV, V, vi)"),
        ("2 qubits, H puis CX, mesure", "'00' ou '11' uniquement", "voix 2 : unisson ou tierce"),
    ]
    for a, b, c in lignes:
        row = table.add_row().cells
        row[0].text, row[1].text, row[2].text = a, b, c

    doc.add_heading("Exemple tiré pendant la rédaction de cette note", level=2)
    doc.add_paragraph(f"Mélodie : {[p for p, _ in theme]}")
    doc.add_paragraph(f"Accords : {[NOMS_ACCORDS[tuple(a)] for a, _ in accords]}")
    doc.add_paragraph(f"Voix 1 : {voix1}")
    doc.add_paragraph(f"Voix 2 : {voix2}")
    doc.add_picture(chemin_fig, width=Cm(14))

    doc.add_heading("Réalisation et rendu", level=2)
    doc.add_paragraph(
        "melodie.py exporte une partition MIDI à 4 pistes (nappe, mélodie, et les deux "
        "voix intriquées en coda) via music21. Comme le suggère l'énoncé, ce MIDI est "
        "ensuite importé dans un DAW pour l'habillage sonore final — on n'a pas cherché "
        "à resynthétiser l'audio nous-mêmes, le plus intéressant du sujet est le mapping "
        "quantique, pas la synthèse."
    )

    doc.add_heading("Limites", level=2)
    doc.add_paragraph(
        "La gamme, le tempo et la grille d'accords restent fixes ; la mélodie ne tient "
        "pas compte de l'accord joué en dessous, donc certaines notes tombent hors "
        "accord. On aurait pu pondérer les pas en fonction de l'harmonie du moment, "
        "mais on s'en est tenus à un circuit simple, comme demandé dans la fiche."
    )

    doc.save("note_synthese.docx")
    print("note_synthese.docx genere")


if __name__ == "__main__":
    main()
