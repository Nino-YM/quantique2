Générateur de musique quantique
Mini-projet créatif quantique — Famille Musique
Qiskit · music21 · Python | Édition 2025-2026

---

Le contexte du TP

- Rendre tangibles les notions du cours — **superposition, mesure, intrication, portes quantiques** — à travers une réalisation créative
- 3 familles au choix : Jeu vidéo, Création 2D/3D, **Musique**
- Socle commun imposé : `quantum_core.py` (Qiskit + AerSimulator)
- Rendu attendu : code commenté, livrable créatif, note de synthèse

---

Notre sujet : fusionner 3 approches en une pièce

- Sujet 9 — **Générateur de mélodie** quantique (+ nappes d'accords)
- Sujet 10 — **Boîte à rythmes** quantique
- Sujet 11 — **Mutation** quantique de mélodie
- Bonus — **Duo de voix intriquées**
- Une seule pièce en 4 mouvements : Intro → Thème → Variation → Coda intriquée (~19 s, 100 BPM)

---

Concept 1 — Superposition + mesure

- Un registre de qubits est mis en superposition uniforme (porte **H**)
- La mesure fait s'effondrer l'état vers UNE valeur classique
- Utilisé pour : choisir une note dans la gamme, un accord, une direction de mutation
- Tant que la mesure n'a pas eu lieu, aucun de ces choix n'existe encore

---

Concept 2 — Rotation paramétrée RY

- theta = 2·arcsin(√densité) réglé sur 1 qubit
- P(mesurer 1) = densité → probabilité continue encodée dans l'amplitude
- Pilote la **densité rythmique** : proche de 0 → peu de frappes, proche de 1 → motif dense
- Trois registres indépendants pour kick / snare / hi-hat

---

Concept 3 — Intrication (état de Bell)

- 2 qubits : porte **H** puis **CX** → état de Bell
- Mesure toujours corrélée : jamais indépendante
- Appliqué à 2 voix mélodiques : un bit partagé fixe le même registre grave/aigu pour les deux voix
- Les voix restent différentes note à note, mais toujours "dans le même monde harmonique"

---

Architecture du code

- `quantum_core.py` — socle commun fourni (quantum_sample / quantum_bits)
- `rythme.py`, `melodie.py`, `mutation.py`, `intrication.py` — un module par concept
- `synth.py` — synthétiseur audio 100% Python (numpy + wave), sans DAW ni soundfont
- `main.py` — un seul tirage quantique → export MIDI + WAV + figure + table
- `generer_note.py` — génère automatiquement la note de synthèse (.docx)

---

Table de correspondance (extrait)

| Module | Mesure quantique | Élément musical |
|---|---|---|
| rythme.py | P(1) = densité | frappe (1) / silence (0) |
| melodie.py (3×H) | entier 0-7 | indice de note (gamme Do majeur) |
| melodie.py (2×H) | entier 0-3 | accord {I, IV, V, vi} tenu en nappe |
| mutation.py (2×H) | 4 issues | garder / monter / descendre / remplacer |
| intrication.py (Bell) | bit corrélé | registre grave/aigu commun aux 2 voix |

---

Résultats

- Grille rythmique quantique (kick/snare/hi-hat) audible et visible pas à pas
- Mélodie originale vs. mutation quantique : variations reconnaissables mais différentes
- Duo intriqué : les 2 voix restent toujours dans le même registre — corrélation vérifiée sur les données produites
- Livrables : `melodie_quantique.mid` (multi-pistes) + `rendu_quantique.wav` (écoutable directement) + figure récapitulative

---

Démonstration

- 🎧 Écoute du rendu audio (`rendu_quantique.wav`)
- 📊 Figure : grille rythmique / mélodie vs mutation / corrélation des voix
- 🎹 Fichier MIDI ouvrable dans un DAW pour arrangement
- Chaque exécution de `main.py` = un tirage quantique différent = une pièce différente

---

Conclusion

- Trois manifestations concrètes de la mécanique quantique traduites en décisions musicales audibles
- Limites : synthé audio simplifié, tonalité et tempo fixes
- Pistes : qubit pilotant la tonalité/tempo, corrélation intriquée plus fine
- Que vos qubits s'effondrent dans le bon sens 🎶
