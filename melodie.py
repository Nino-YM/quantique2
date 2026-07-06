# melodie.py --- Sujet 9 : Generateur de musique quantique
#
# Trois idees du sujet, chacune portee par un petit circuit :
#   - mesure -> note        : un registre de qubits en superposition (H) est
#                             mesure, le resultat pointe une note dans la gamme.
#   - superposition -> nappe : meme principe sur un registre plus petit, mais
#                             on garde l'accord obtenu comme fond harmonique
#                             tenu, plutot que comme note isolee.
#   - intrication -> voix    : une paire de qubits intriquee (H + CX) ne peut
#                             donner que '00' ou '11'. On s'en sert pour lier
#                             une seconde voix a la premiere : leur relation
#                             harmonique (unisson ou tierce) n'est pas un
#                             choix independant, elle vient du meme tirage.

from qiskit import QuantumCircuit
from quantum_core import quantum_sample
from music21 import stream, note, chord, tempo, instrument

GAMME = [60, 62, 64, 65, 67, 69, 71, 72]  # Do majeur, en hauteurs MIDI

ACCORDS = [
    [60, 64, 67],  # I   Do majeur
    [65, 69, 72],  # IV  Fa majeur
    [67, 71, 74],  # V   Sol majeur
    [57, 60, 64],  # vi  La mineur
]


def index_quantique(nbits):
    """H sur nbits qubits + mesure -> entier uniforme dans [0, 2**nbits - 1]."""
    qc = QuantumCircuit(nbits, nbits)
    qc.h(range(nbits))
    qc.measure(range(nbits), range(nbits))
    return int(next(iter(quantum_sample(qc, shots=1))), 2)


def melodie(n_notes=16):
    """Une note par mesure : 3 qubits -> 8 issues -> un degre de la gamme."""
    return [GAMME[index_quantique(3)] for _ in range(n_notes)]


def nappe(n_mesures=4):
    """Un accord par mesure musicale, tire par un registre de 2 qubits.
    L'accord reste indetermine tant que la mesure quantique n'a pas eu lieu."""
    return [ACCORDS[index_quantique(2)] for _ in range(n_mesures)]


def paire_intriquee():
    """Etat de Bell : le resultat est toujours '00' ou '11', jamais un
    melange. Les deux qubits ne sont plus decrits independamment."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return next(iter(quantum_sample(qc, shots=1)))


def duo_intrique(n_notes=8):
    """La voix 1 vient d'une mesure classique (mesure -> note). La voix 2 en
    est deduite : unisson si la paire intriquee donne '00', tierce si elle
    donne '11'. Le lien entre les deux voix vient donc de l'intrication, pas
    d'un second tirage independant."""
    voix1, voix2 = [], []
    for _ in range(n_notes):
        i1 = index_quantique(3)
        decalage = 2 if paire_intriquee() == "11" else 0
        i2 = min(i1 + decalage, len(GAMME) - 1)
        voix1.append(GAMME[i1])
        voix2.append(GAMME[i2])
    return voix1, voix2


def construire_partition():
    piece = stream.Score()
    piece.insert(0, tempo.MetronomeMark(number=90))

    piste_nappe = stream.Part()
    piste_nappe.insert(0, instrument.ElectricPiano())
    for accord in nappe(4):
        piste_nappe.append(chord.Chord(accord, quarterLength=4))

    piste_melodie = stream.Part()
    piste_melodie.insert(0, instrument.Flute())
    for hauteur in melodie(16):
        piste_melodie.append(note.Note(hauteur, quarterLength=1))

    voix1, voix2 = duo_intrique(8)

    piste_voix1 = stream.Part()
    piste_voix1.insert(0, instrument.Violin())
    piste_voix1.append(note.Rest(quarterLength=16))
    for hauteur in voix1:
        piste_voix1.append(note.Note(hauteur, quarterLength=1))

    piste_voix2 = stream.Part()
    piste_voix2.insert(0, instrument.Clarinet())
    piste_voix2.append(note.Rest(quarterLength=16))
    for hauteur in voix2:
        piste_voix2.append(note.Note(hauteur, quarterLength=1))

    for piste in (piste_nappe, piste_melodie, piste_voix1, piste_voix2):
        piece.insert(0, piste)

    return piece


if __name__ == "__main__":
    construire_partition().write("midi", fp="melodie_quantique.mid")
    print("melodie_quantique.mid genere")
