Générateur de musique quantique
TP Initiation à l'informatique quantique — Sujet 9

---

Le principe du TP

- Rendre concrètes les notions du cours (superposition, mesure, intrication) à travers une réalisation créative
- Un socle commun fourni : quantum_core.py (Qiskit + AerSimulator)
- Notre choix : sujet 9, Générateur de musique quantique

---

L'idée du sujet

- Une mélodie n'est plus écrite note par note : elle sort de la mesure d'un circuit quantique
- Trois mécanismes du cours, trois usages musicaux :
  mesure → note, superposition → nappe d'accords, intrication → seconde voix

---

Mesure → note

- 3 qubits, porte H, puis mesure — 8 résultats équiprobables (000 à 111)
- Premier essai : chaque résultat = un degré de la gamme, tiré indépendamment à chaque note → ça sautait dans tous les sens
- Version retenue : chaque résultat = un pas (-2 à +2), plusieurs résultats pointent vers un petit pas
- La mélodie avance donc degré par degré, avec parfois un saut de tierce, et se referme sur la tonique

---

Superposition → nappe

- Même principe sur 2 qubits (4 résultats)
- Le résultat choisit un accord (I, IV, V, vi) tenu en fond sous la mélodie
- L'accord reste indéterminé jusqu'à la mesure, comme la note

---

Intrication → deuxième voix

- 2 qubits en état de Bell (H puis CX)
- La mesure ne donne jamais '01' ou '10', seulement '00' ou '11'
- On s'en sert pour décider si la voix 2 double la mélodie à l'unisson ou à la tierce
- Ce choix vient du même tirage que la voix 1, pas d'un tirage séparé

---

Le code

- quantum_core.py : socle fourni, inchangé
- melodie.py : les fonctions ci-dessus, puis l'assemblage en partition music21
- Export direct en MIDI (melodie_quantique.mid), 4 pistes : nappe, mélodie, voix 1, voix 2
- Le MIDI est ensuite importé dans un DAW pour l'arrangement, comme suggéré par l'énoncé

---

Table de correspondance

| Circuit | Résultat | Élément musical |
|---|---|---|
| 3 qubits, H, mesure | 8 issues, mappées sur un pas (-2..+2) | avance de la mélodie sur la gamme |
| 2 qubits, H, mesure | entier 0-3 | accord tenu (I/IV/V/vi) |
| 2 qubits, H+CX, mesure | '00' ou '11' | voix 2 : unisson ou tierce |

---

Ce qu'on obtient

- Une mélodie de 16 notes sur une nappe de 4 accords
- Une coda où deux voix jouent ensemble, toujours dans la même relation harmonique
- Un exemple de tirage, une mélodie différente à chaque exécution du script

---

Limites et ce qu'on ferait différemment

- Gamme, tempo et grille d'accords fixes
- La mélodie ne tient pas compte de l'accord joué en dessous : certaines notes tombent hors accord
- On a gardé un circuit volontairement simple, comme demandé par la fiche
