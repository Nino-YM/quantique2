# rythme.py --- Boite a rythmes quantique (sujet 10 de la fiche)
#
# Concept quantique mobilise : mesure probabiliste.
# Une porte RY(theta) place le qubit dans une superposition
#   |psi> = cos(theta/2) |0>  +  sin(theta/2) |1>
# de sorte que P(mesurer 1) = sin^2(theta/2) = densite.
# La "temperature" du rythme (nombre de frappes) est donc reglee en pilotant
# l'angle de la porte, puis chaque pas de la grille est fige par une mesure
# independante : c'est un pur exemple de probabilite quantique pilotant une
# decision creative (ici : y a-t-il une frappe a ce pas, oui/non).

import numpy as np
from qiskit import QuantumCircuit
from quantum_core import quantum_sample


def pattern(pas=16, densite=0.5):
    """densite dans [0,1] : probabilite de frappe a chaque pas (mesure quantique).

    Reprend telle quelle l'idee du sujet 10 : un qubit unique est prepare avec
    RY(theta) puis mesure a chaque pas, theta etant choisi pour que
    P(1) = densite.
    """
    theta = 2 * np.arcsin(np.sqrt(np.clip(densite, 0.0, 1.0)))
    motif = []
    for _ in range(pas):
        qc = QuantumCircuit(1, 1)
        qc.ry(theta, 0)
        qc.measure(0, 0)
        motif.append(int(next(iter(quantum_sample(qc, shots=1)))))
    return motif


MAX_QUBITS_PAR_CIRCUIT = 24  # marge de securite sous la limite du simulateur (30)


def pattern_batch(pas=16, densite=0.5, shots=None):
    """Variante optimisee : un seul circuit a `pas` qubits independants,
    echantillonne en un seul run (shots=1) au lieu de `pas` executions
    successives. Meme statistique que pattern(), beaucoup plus rapide car
    on ne paye qu'une seule transpilation/simulation.

    Au-dela de MAX_QUBITS_PAR_CIRCUIT qubits, le tirage est decoupe en
    plusieurs circuits independants concatenes (le simulateur limite le
    nombre de qubits par circuit).
    """
    if pas > MAX_QUBITS_PAR_CIRCUIT:
        bits = []
        reste = pas
        while reste > 0:
            taille = min(MAX_QUBITS_PAR_CIRCUIT, reste)
            bits.extend(pattern_batch(taille, densite))
            reste -= taille
        return bits

    theta = 2 * np.arcsin(np.sqrt(np.clip(densite, 0.0, 1.0)))
    qc = QuantumCircuit(pas, pas)
    for i in range(pas):
        qc.ry(theta, i)
    qc.measure(range(pas), range(pas))
    bitstring = next(iter(quantum_sample(qc, shots=1)))
    # bitstring[::-1] : le qubit 0 est le caractere le plus a droite (convention Qiskit)
    bits = bitstring[::-1]
    return [int(b) for b in bits]


def grille_batterie(pas=32, densites=None):
    """Construit une grille de batterie multi-pistes.

    densites : dict {nom_piste: densite}. Chaque piste est un pattern quantique
    independant (un registre de qubits distinct), ce qui illustre que plusieurs
    tirages quantiques independants peuvent cohabiter dans un meme morceau.

    Renvoie {nom_piste: [0/1, ...]} de longueur `pas`.
    """
    if densites is None:
        densites = {"kick": 0.35, "snare": 0.22, "hihat": 0.65}
    return {nom: pattern_batch(pas, d) for nom, d in densites.items()}


# Table de correspondance (rappelee dans la note de synthese) :
#   angle RY theta = 2*arcsin(sqrt(densite))  -->  P(mesure = 1) = densite
#   mesure = 1  -> frappe jouee sur ce pas / cet instrument
#   mesure = 0  -> silence
#   densite haute (proche de 1)  -> motif dense (hi-hat)
#   densite basse (proche de 0) -> motif clairseme (kick)


if __name__ == "__main__":
    grille = grille_batterie(16)
    for nom, motif in grille.items():
        print(f"{nom:6s} : {motif}")
