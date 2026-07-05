# intrication.py --- Duo de voix intriquees (bonus du sujet 9 : "intrication -> voix")
#
# Concept quantique mobilise : intrication (correlation quantique entre deux
# qubits qui ne peuvent plus etre decrits independamment l'un de l'autre).
#
# Demonstration minimale (reprise de l'exemple "gardes_intriques" du sujet 1) :
# deux qubits prepares en H puis CNOT donnent un etat de Bell (|00> + |11>)/sqrt(2).
# Mesures : le resultat est TOUJOURS '00' ou '11', jamais '01'/'10'. Mesurer le
# premier qubit determine instantanement le second, meme si chacun, pris
# isolement, semble parfaitement aleatoire (50/50).
#
# Application musicale : on utilise ce bit partage comme registre commun
# (grave/aigu) entre deux voix, tandis que des qubits supplementaires en
# superposition (non intriques) ajoutent une variation independante a
# l'interieur de ce registre. Les deux voix restent ainsi correlees -- elles
# "respirent" toujours dans la meme moitie de la gamme -- sans etre identiques,
# ce qui rend l'intrication audible sous forme d'harmonie qui suit le meme
# mouvement grave/aigu d'une voix a l'autre.

from qiskit import QuantumCircuit
from quantum_core import quantum_sample
from melodie import GAMME


def bit_intrique():
    """Exemple minimal (sujet 1, transpose ici) : un etat de Bell mesure
    renvoie toujours '00' ou '11'. Sert a illustrer/valider l'intrication
    avant de l'exploiter musicalement."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)  # intrication
    qc.measure([0, 1], [0, 1])
    bits = next(iter(quantum_sample(qc, shots=1)))
    return bits  # toujours '00' ou '11'


def paire_intriquee_indices(gamme=GAMME):
    """Tire un couple (index_voix1, index_voix2) dans la gamme grace a un
    circuit a 6 qubits :

      q0            : qubit "maitre", H -> superposition
      q1            : CNOT(q0 -> q1) -> intrique avec q0 (toujours q1 == q0)
      q2, q3         : bits fins INDEPENDANTS de la voix 1 (H chacun)
      q4, q5         : bits fins INDEPENDANTS de la voix 2 (H chacun)

    index_voix1 = q1 * 4 + q2 * 2 + q3   (3 bits -> 0..7)
    index_voix2 = q0 * 4 + q4 * 2 + q5   (3 bits -> 0..7)

    Comme q0 == q1 (intrication), le bit de poids fort -- celui qui choisit
    entre la moitie grave (0-3) et la moitie aigue (4-7) de la gamme -- est
    IDENTIQUE pour les deux voix : elles restent toujours dans le meme
    registre harmonique, alors que leurs 2 bits fins evoluent independamment.
    """
    n = len(gamme)
    qc = QuantumCircuit(6, 6)
    qc.h(0)
    qc.cx(0, 1)          # q1 intrique avec q0
    qc.h([2, 3, 4, 5])   # variation independante par voix
    qc.measure(range(6), range(6))

    bitstring = next(iter(quantum_sample(qc, shots=1)))
    bits = bitstring[::-1]  # qubit 0 = caractere le plus a droite -> on remet dans l'ordre q0..q5
    q0, q1, q2, q3, q4, q5 = (int(b) for b in bits)

    idx_voix1 = (q1 << 2) | (q2 << 1) | q3
    idx_voix2 = (q0 << 2) | (q4 << 1) | q5
    return idx_voix1 % n, idx_voix2 % n


def duo_intrique(n_notes=8, gamme=GAMME):
    """Genere deux voix melodiques correlees par intrication quantique.
    Renvoie (voix1, voix2), deux listes de hauteurs MIDI de longueur n_notes.
    """
    voix1, voix2 = [], []
    for _ in range(n_notes):
        i1, i2 = paire_intriquee_indices(gamme)
        voix1.append(gamme[i1])
        voix2.append(gamme[i2])
    return voix1, voix2


# Table de correspondance (cf. note de synthese) :
#   q0 --H-- .           q0, q1 intriques (Bell) : bit de registre PARTAGE
#   q1 ------X           entre les deux voix (meme moitie grave/aigue)
#   q2,q3 --H--          bits fins INDEPENDANTS -> detail melodique voix 1
#   q4,q5 --H--          bits fins INDEPENDANTS -> detail melodique voix 2
#   mesure -> (idx_voix1, idx_voix2) -> deux notes MIDI correlees


if __name__ == "__main__":
    print("Bell brut :", [bit_intrique() for _ in range(8)])
    v1, v2 = duo_intrique(8)
    print("Voix 1 :", v1)
    print("Voix 2 :", v2)
