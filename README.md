# Générateur de musique quantique

Mini-projet créatif quantique — famille **Musique** (fiche « Initiation à
l'Informatique Quantique », édition 2025-2026), combinant les sujets :

- **9. Générateur de musique quantique** (mélodie + nappe d'accords)
- **10. Boîte à rythmes quantique**
- **11. Mutation quantique de mélodie**
- **Bonus** : duo de deux voix intriquées (« intrication → voix »)

en une seule pièce de 4 sections : **Intro rythmique → Thème → Variation →
Coda intriquée** (~19 secondes, 100 BPM).

## Installation

```bash
pip install -r requirements.txt
```

Nécessite Python 3.9+.

## Utilisation

```bash
python main.py           # tire la matière quantique, exporte MIDI + WAV + figure
python generer_note.py   # construit la note de synthese (sortie/note_synthese.docx)
```

Chaque exécution de `main.py` effectue un **nouveau tirage quantique** (le
simulateur n'est pas fixé par une graine) : la mélodie, le rythme, les
accords, la mutation et le duo intriqué changent à chaque lancement.

## Fichiers produits (dossier `sortie/`)

| Fichier | Contenu |
|---|---|
| `melodie_quantique.mid` | Partition MIDI multi-pistes (percussions, nappe, mélodie, variation, duo intriqué) — à ouvrir/arranger dans n'importe quel DAW |
| `rendu_quantique.wav` | Rendu audio direct de la pièce, généré en Python pur (aucun DAW/soundfont requis) |
| `apercu_quantique.png` | Figure récapitulative : grille rythmique, mélodie vs. mutation, corrélation des 2 voix intriquées |
| `table_correspondance.txt` | Table de correspondance état quantique → élément musical, avec les valeurs tirées |
| `matiere_quantique.json` | Données brutes du tirage (pour reproduire exactement le rendu dans la note) |
| `note_synthese.docx` | Note de synthèse (1-2 pages) pour le rendu |

## Organisation du code

```
quantum_core.py    socle commun imposé par la fiche (quantum_sample / quantum_bits)
rythme.py           sujet 10 : RY(theta) + mesure -> pattern rythmique (densite pilotee par l'angle)
melodie.py           sujet 9  : H + mesure -> indice de note / indice d'accord (nappe)
mutation.py          sujet 11 : H + mesure -> decision garder/monter/descendre/remplacer
intrication.py       bonus     : etat de Bell (H+CX) -> registre partage entre 2 voix
synth.py             synthetiseur audio pur Python (numpy + module wave) : aucune dependance externe
main.py              orchestration : tirage quantique unique -> export MIDI + WAV + figure + table
generer_note.py      construit note_synthese.docx a partir de matiere_quantique.json
```

Chaque module quantique (`rythme.py`, `melodie.py`, `mutation.py`,
`intrication.py`) est exécutable seul (`python rythme.py`, etc.) pour
inspecter son comportement indépendamment de l'orchestration.

## Concepts quantiques mobilisés

- **Superposition + mesure** (porte H) : choix équiprobable d'une note, d'un
  accord ou d'une décision de mutation.
- **Rotation paramétrée RY + mesure probabiliste** : la densité rythmique
  (probabilité de frappe) est encodée dans l'amplitude du qubit avant
  d'être révélée par la mesure.
- **Intrication** (H + CX, état de Bell) : deux voix mélodiques partagent un
  même registre (grave/aigu) sans être identiques, illustrant la corrélation
  quantique entre deux systèmes qui ne peuvent plus être décrits
  indépendamment.

Le détail complet (table de correspondance, structure de la pièce, choix
techniques, limites) est dans `sortie/note_synthese.docx`.
