# melodie.py --- Generateur de melodie + nappes quantiques (sujet 9 de la fiche)
#
# Deux concepts quantiques distincts sont mobilises ici :
#
# 1) MESURE -> NOTE : chaque note de la melodie est l'effondrement d'un
#    registre de qubits mis en superposition uniforme (portes H). Le
#    bitstring mesure est converti en un indice qui pointe dans une gamme.
#    Avec n qubits en superposition H, les 2**n issues sont equiprobables :
#    on obtient donc une melodie "aleatoire quantique" uniforme sur la gamme.
#
# 2) SUPERPOSITION -> NAPPE (accord tenu) : au lieu de forcer un unique
#    accord, on tire l'accord de fond (le "pad") par un second registre de
#    qubits en superposition. La superposition represente ici l'ensemble des
#    couleurs harmoniques possibles tant que la mesure n'a pas eu lieu ; une
#    fois mesuree, on obtient UN accord qui sera tenu (nappe) pendant la
#    section, exactement comme un etat quantique s'effondre vers un resultat
#    classique unique au moment de l'observation.

from qiskit import QuantumCircuit
from quantum_core import quantum_sample

# Gamme de Do majeur, encodee en hauteurs MIDI (60 = Do central)
GAMME = [60, 62, 64, 65, 67, 69, 71, 72]

# 4 accords diatoniques de Do majeur (degres I, IV, V, vi), en hauteurs MIDI
ACCORDS = {
    0: ("I (Do maj)", [60, 64, 67]),
    1: ("IV (Fa maj)", [65, 69, 72]),
    2: ("V (Sol maj)", [67, 71, 74]),
    3: ("vi (La min)", [57, 60, 64]),
}


def index_quantique(nbits=3):
    """Met `nbits` qubits en superposition uniforme (H) et mesure : renvoie un
    entier dans [0, 2**nbits - 1] tire uniformement au hasard quantique.
    """
    qc = QuantumCircuit(nbits, nbits)
    qc.h(range(nbits))
    qc.measure(range(nbits), range(nbits))
    bitstring = next(iter(quantum_sample(qc, shots=1)))
    return int(bitstring, 2)


def note_quantique(gamme=GAMME):
    """Une note tiree uniformement dans la gamme via mesure quantique."""
    nbits = (len(gamme) - 1).bit_length()  # 3 qubits pour 8 notes
    return gamme[index_quantique(nbits) % len(gamme)]


def melodie(n_notes=16, gamme=GAMME):
    """Une liste de `n_notes` hauteurs MIDI, chacune choisie par effondrement
    d'un registre de qubits en superposition (cf. note_quantique)."""
    return [note_quantique(gamme) for _ in range(n_notes)]


def accord_quantique():
    """Tire l'un des 4 accords de ACCORDS par mesure d'un registre de 2 qubits
    en superposition H : la nappe harmonique n'existe qu'en superposition
    tant qu'elle n'a pas ete mesuree une fois pour la section en cours."""
    idx = index_quantique(nbits=2)
    return ACCORDS[idx]


def suite_accords(n_accords=4):
    """Une progression d'accords, un accord quantique par mesure/section."""
    return [accord_quantique() for _ in range(n_accords)]


# Table de correspondance (cf. note de synthese) :
#   3 qubits + H + mesure -> entier 0..7 -> indice dans GAMME (Do majeur)
#   2 qubits + H + mesure -> entier 0..3 -> accord parmi {I, IV, V, vi}
#   (la nappe reste "indeterminee" -- en superposition -- jusqu'a la mesure
#    qui fixe l'accord pour toute la duree de la section)


if __name__ == "__main__":
    print("Melodie   :", melodie(16))
    print("Accords   :", [nom for nom, _ in suite_accords(4)])
