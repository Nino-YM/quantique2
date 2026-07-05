# generer_note.py --- Construit la note de synthese (1-2 pages) en .docx
#
# Reutilise les donnees exactement tirees par main.py (sortie/matiere_quantique.json)
# afin que les exemples cites dans la note correspondent bien au MIDI/WAV livres.
#
# Lancer APRES main.py :  python generer_note.py

import json
import os

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

DOSSIER = "sortie"


def charger_donnees():
    chemin = os.path.join(DOSSIER, "matiere_quantique.json")
    with open(chemin, "r", encoding="utf-8") as f:
        return json.load(f)


def titre(doc, texte, niveau=1):
    h = doc.add_heading(texte, level=niveau)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x3B, 0x57)
    return h


def paragraphe(doc, texte, taille=10.5):
    p = doc.add_paragraph(texte)
    for run in p.runs:
        run.font.size = Pt(taille)
    return p


def construire_note(m):
    doc = Document()

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Calibri"
    style_normal.font.size = Pt(10.5)

    # ---- Page de titre compacte -----------------------------------------
    t = doc.add_heading("Générateur de musique quantique", level=0)
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER

    sous_titre = doc.add_paragraph()
    sous_titre.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = sous_titre.add_run(
        "Mini-projet créatif quantique — Famille Musique\n"
        "Sujets combinés : 9. Générateur de mélodie · 10. Boîte à rythmes · "
        "11. Mutation de mélodie · bonus intrication à 2 voix\n"
        "Qiskit (AerSimulator) · music21 · synthèse audio Python"
    )
    run.italic = True
    run.font.size = Pt(10)

    # ---- 1. Démarche ------------------------------------------------------
    titre(doc, "1. Démarche et choix de périmètre")
    paragraphe(
        doc,
        "La fiche de TP propose trois sujets « Musique » distincts (mélodie, boîte à "
        "rythmes, mutation), plus une piste bonus (voix intriquées). Plutôt que de traiter "
        "un seul sujet isolément, nous les avons assemblés en une unique pièce musicale de "
        "4 sections, chacune démontrant un concept quantique différent tout en s'enchaînant "
        "musicalement : Intro rythmique → Thème → Variation → Coda intriquée. Ce choix "
        "permet de mobiliser superposition, mesure, rotation paramétrée et intrication dans "
        "un même livrable cohérent, sans complexifier le circuit quantique lui-même "
        "(chaque brique reste un circuit à 1, 2 ou 6 qubits)."
    )

    # ---- 2. Concepts quantiques --------------------------------------------
    titre(doc, "2. Concepts quantiques mobilisés")
    concepts = [
        ("Superposition + mesure (porte H)",
         "Un registre de qubits est placé en superposition uniforme puis mesuré : le "
         "bitstring obtenu encode un choix équiprobable (indice de note dans la gamme, "
         "indice d'accord, décision de mutation). Tant que la mesure n'a pas eu lieu, "
         "aucune de ces valeurs n'est déterminée — exactement l'idée de « nappe » en "
         "attente d'effondrement pour les accords."),
        ("Rotation paramétrée (porte RY) + mesure probabiliste",
         "Pour le rythme, l'angle theta = 2*arcsin(sqrt(densité)) règle l'amplitude du "
         "qubit de sorte que P(mesurer 1) = densité. La probabilité classique de frappe "
         "est donc directement encodée dans l'état quantique avant d'être révélée par la "
         "mesure, pas simulée après coup."),
        ("Intrication (H + CX, état de Bell)",
         "Deux qubits préparés en H puis CX ne peuvent plus être décrits indépendamment : "
         "leur mesure renvoie toujours un résultat corrélé. Nous exploitons cette "
         "corrélation comme registre harmonique partagé entre deux voix mélodiques "
         "(section 4)."),
    ]
    for nom, expl in concepts:
        p = doc.add_paragraph()
        r = p.add_run(nom + " — ")
        r.bold = True
        r.font.size = Pt(10.5)
        r2 = p.add_run(expl)
        r2.font.size = Pt(10.5)

    # ---- 3. Table de correspondance -----------------------------------------
    titre(doc, "3. Table de correspondance état quantique → élément musical")
    table = doc.add_table(rows=1, cols=3)
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    hdr[0].text = "Module / circuit"
    hdr[1].text = "Mesure quantique"
    hdr[2].text = "Élément musical produit"

    lignes = [
        ("rythme.py — RY(θ) + mesure (1 qubit / pas)",
         "P(mesure=1) = densité",
         "1 = frappe jouée, 0 = silence (pistes kick / snare / hi-hat indépendantes)"),
        ("melodie.py — 3×H + mesure",
         "entier 0–7 uniforme",
         "indice dans la gamme de Do majeur (GAMME[i])"),
        ("melodie.py — 2×H + mesure",
         "entier 0–3 uniforme",
         "accord parmi {I, IV, V, vi} tenu en nappe (pad)"),
        ("mutation.py — 2×H + mesure",
         "4 issues équiprobables",
         "00 garder · 01 monter d'un degré · 10 descendre d'un degré · 11 remplacer"),
        ("intrication.py — H+CX (Bell) + 4×H",
         "bit partagé (intriqué) + 2 bits indépendants / voix",
         "registre grave/aigu commun aux 2 voix (intrication) + variation mélodique propre à chacune"),
    ]
    for a, b, c in lignes:
        row = table.add_row().cells
        row[0].text = a
        row[1].text = b
        row[2].text = c
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)

    doc.add_paragraph()

    # ---- 4. Structure de la pièce et exemple concret -----------------------
    titre(doc, "4. Structure de la pièce (≈ 19 s, 100 BPM, 8 mesures)")
    structure = [
        ("Intro (mes. 1-2)", "Rythme quantique seul (kick/snare/hi-hat), densités "
         "0.35 / 0.20 / 0.55 — installe le tempo avant l'entrée mélodique."),
        ("Thème (mes. 3-4)", f"Nappe d'accords quantique ({', '.join(n for n, _ in m['accords_theme'])}) "
         f"+ mélodie quantique : {m['melodie_theme']}"),
        ("Variation (mes. 5-6)", f"Mutation quantique du thème : {m['melodie_mutee']}"),
        ("Coda intriquée (mes. 7-8)", f"Duo de voix corrélées par intrication — "
         f"voix 1 : {m['voix1']} · voix 2 : {m['voix2']}"),
    ]
    for nom, expl in structure:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(nom + " — ")
        r.bold = True
        r.font.size = Pt(10)
        r2 = p.add_run(expl)
        r2.font.size = Pt(10)

    chemin_png = os.path.join(DOSSIER, "apercu_quantique.png")
    if os.path.exists(chemin_png):
        doc.add_picture(chemin_png, width=Cm(15))
        cap = doc.add_paragraph("Figure 1 — grille rythmique, mélodie vs. mutation, "
                                 "et corrélation de registre entre les 2 voix intriquées.")
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in cap.runs:
            r.italic = True
            r.font.size = Pt(9)

    doc.add_page_break()

    # ---- 5. Réalisation technique -------------------------------------------
    titre(doc, "5. Réalisation technique")
    paragraphe(
        doc,
        "Le projet suit le socle commun quantum_core.py imposé par la fiche. Chaque sujet "
        "est isolé dans son propre module (rythme.py, melodie.py, mutation.py, "
        "intrication.py), et main.py orchestre un unique tirage quantique partagé pour "
        "construire à la fois la partition music21 (export MIDI multi-pistes) et le rendu "
        "audio. Le rendu .wav est produit par un petit synthétiseur écrit en Python pur "
        "(synth.py, numpy + module wave standard, enveloppes ADSR et bruit filtré pour les "
        "percussions) afin de livrer un audio écoutable sans dépendre d'un soundfont ou "
        "d'un DAW externe — le fichier MIDI reste néanmoins fourni pour être réarrangé "
        "dans n'importe quel DAW, comme suggéré par la fiche."
    )
    paragraphe(
        doc,
        "Point technique notable : le simulateur AerSimulator plafonne le nombre de qubits "
        "par circuit (30 dans cet environnement). La grille rythmique (32 pas) est donc "
        "découpée en plusieurs circuits indépendants de 24 qubits maximum, concaténés "
        "ensuite — sans incidence sur la statistique, chaque pas restant un tirage "
        "quantique indépendant."
    )
    paragraphe(
        doc,
        "Exécution : pip install -r requirements.txt puis python main.py "
        "(génère sortie/melodie_quantique.mid, sortie/rendu_quantique.wav, "
        "sortie/apercu_quantique.png et sortie/table_correspondance.txt)."
    )

    # ---- 6. Limites et pistes ------------------------------------------------
    titre(doc, "6. Limites et pistes d'amélioration")
    limites = [
        "Le synthétiseur est volontairement rudimentaire (ondes simples + bruit filtré) : "
        "un rendu via un vrai soundfont/DAW serait plus riche timbriquement.",
        "L'intrication n'est démontrée qu'à travers une corrélation de registre (grave/aigu) ; "
        "on pourrait pousser vers une corrélation rythmique ou harmonique plus fine.",
        "Le tempo et la tonalité restent fixes ; un qubit supplémentaire pourrait piloter "
        "la tonalité ou le tempo par section pour plus de diversité d'une exécution à l'autre.",
    ]
    for l in limites:
        p = doc.add_paragraph(l, style="List Bullet")
        for r in p.runs:
            r.font.size = Pt(10)

    # ---- 7. Conclusion ---------------------------------------------------
    titre(doc, "7. Conclusion")
    paragraphe(
        doc,
        "Ce mini-projet illustre trois manifestations concrètes de la mécanique quantique — "
        "l'indétermination avant mesure (superposition), le contrôle continu d'une "
        "probabilité par une rotation, et la corrélation non locale de l'intrication — en "
        "les convertissant directement en décisions musicales audibles. Chaque exécution du "
        "script produit une pièce différente : les qubits s'effondrent, à chaque fois, dans "
        "un sens différent."
    )

    return doc


def main():
    m = charger_donnees()
    doc = construire_note(m)
    chemin = os.path.join(DOSSIER, "note_synthese.docx")
    doc.save(chemin)
    print(f"Note de synthese exportee : {chemin}")


if __name__ == "__main__":
    main()
