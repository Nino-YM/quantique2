# Générateur de musique quantique

Mini-projet créatif quantique — sujet 9 de la fiche (« Générateur de musique
quantique »), TP Initiation à l'informatique quantique.

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

```bash
python melodie.py        # tire une melodie et exporte melodie_quantique.mid
python generer_note.py   # construit note_synthese.docx (autre tirage a part)
```

Le MIDI est prévu pour être importé dans un DAW pour l'arrangement final,
comme suggéré par la fiche.

## Fichiers

- `quantum_core.py` — socle commun fourni par l'énoncé
- `melodie.py` — les circuits quantiques et l'assemblage en partition
  music21 (mélodie, nappe d'accords, duo de voix intriquées)
- `generer_note.py` — génère la note de synthèse (`note_synthese.docx`)
- `presentation_gamma.md` — trame de slides pour l'oral, à coller dans
  gamma.app

## Idée du sujet

Trois circuits, trois usages musicaux :

- **mesure → note** : 3 qubits en superposition (H) puis mesurés donnent un
  degré de la gamme
- **superposition → nappe** : même principe sur 2 qubits, le résultat fixe
  un accord tenu sous la mélodie
- **intrication → voix** : une paire de qubits en état de Bell (H + CX) ne
  renvoie jamais un résultat mixte ('00' ou '11' seulement) ; on s'en sert
  pour lier une seconde voix à la première (unisson ou tierce)

Chaque exécution de `melodie.py` tire une mélodie différente.
