# mutation.py --- Mutation quantique de melodie (sujet 11 de la fiche)
#
# Concept quantique mobilise : variation probabiliste pilotee par circuit.
# Pour chaque note du theme, on mesure un registre de 2 qubits en
# superposition H (4 issues equiprobables) qui decide du sort de la note :
#   00 -> conserver        01 -> monter d'un degre
#   10 -> descendre d'un degre   11 -> remplacer par une note quantique neuve
#
# C'est l'equivalent "quantum-inspired" d'une mutation genetique : le
# generateur de hasard qui decide si/comment une note change est un
# veritable tirage quantique, pas un pseudo-hasard classique.

from qiskit import QuantumCircuit
from quantum_core import quantum_sample
from melodie import GAMME, note_quantique


def decision():
    """2 qubits -> 4 issues equiprobables : garder / monter / descendre / remplacer."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)  # 50% de mutation sur le premier axe (garder vs modifier)
    qc.h(1)  # second axe : direction / remplacement
    qc.measure([0, 1], [0, 1])
    bitstring = next(iter(quantum_sample(qc, shots=1)))
    return int(bitstring, 2)


def muter(indices, gamme=GAMME):
    """Applique une mutation quantique a une melodie exprimee en INDICES de
    gamme (pas en hauteurs MIDI). Renvoie une nouvelle liste d'indices.
    """
    n = len(gamme)
    out = []
    for idx in indices:
        d = decision()
        if d == 0:
            out.append(idx)                              # garder
        elif d == 1:
            out.append(min(idx + 1, n - 1))                # monter d'un degre
        elif d == 2:
            out.append(max(idx - 1, 0))                    # descendre d'un degre
        else:
            out.append(gamme.index(note_quantique(gamme)))  # remplacer (nouveau tirage quantique)
    return out


def muter_pitches(pitches, gamme=GAMME):
    """Variante pratique : prend/renvoie directement des hauteurs MIDI plutot
    que des indices (evite les conversions cote appelant)."""
    indices = [gamme.index(p) for p in pitches]
    indices_mutes = muter(indices, gamme)
    return [gamme[i] for i in indices_mutes]


# Table de correspondance (cf. note de synthese) :
#   2 qubits + H + mesure -> 4 issues equiprobables
#   00 (0) garder | 01 (1) monter d'un degre | 10 (2) descendre d'un degre
#   11 (3) remplacer par un nouveau tirage quantique (note_quantique)


if __name__ == "__main__":
    theme = [60, 62, 64, 65, 67, 69, 71, 72]
    print("Theme  :", theme)
    print("Mutant :", muter_pitches(theme))
