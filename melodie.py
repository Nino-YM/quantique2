# melodie.py --- Sujet 9 : Generateur de musique quantique
#
# Trois idees du sujet, chacune portee par un petit circuit :
#   - mesure -> note        : la melodie avance pas a pas sur la gamme (un
#                             degre a la fois, comme le ferait une vraie
#                             ligne melodique), chaque pas venant d'un
#                             registre en superposition puis mesure.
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

# Un premier essai tirait chaque note independamment, uniformement sur les
# 8 degres : la melodie sautait partout, sans ligne. Une vraie melodie
# avance surtout par petits pas. Le circuit reste le meme (3 qubits, H,
# mesure -> 8 issues equiprobables), seul le mapping bitstring -> pas
# change : plusieurs des 8 issues pointent vers le meme petit pas, donc au
# global +-1 degre est deux fois plus probable qu'un saut de tierce.
PAS = [-2, -1, -1, 0, 0, 1, 1, 2]

# Meme idee pour le rythme : 2 qubits, H, mesure -> 4 issues, mais la
# moitie d'entre elles donnent une noire, pour eviter un rythme trop plat
# tout en gardant la pulsation.
DUREES = [1, 1, 0.5, 1.5]


def index_quantique(nbits):
    """H sur nbits qubits + mesure -> entier uniforme dans [0, 2**nbits - 1]."""
    qc = QuantumCircuit(nbits, nbits)
    qc.h(range(nbits))
    qc.measure(range(nbits), range(nbits))
    return int(next(iter(quantum_sample(qc, shots=1))), 2)


def marche(n_notes, depart=4):
    """Suite de degres de gamme : chaque pas vient d'une mesure quantique
    (voir PAS), ajoute a la position courante et borne a la gamme. On part
    du milieu de la gamme (la quinte) pour laisser la marche de la place
    pour monter ou descendre, plutot que de partir coince contre un bord."""
    degres = [depart]
    for _ in range(n_notes - 1):
        pas = PAS[index_quantique(3)]
        degres.append(max(0, min(len(GAMME) - 1, degres[-1] + pas)))
    return degres


def melodie(n_notes=16):
    """La hauteur vient de la marche quantique, la duree d'un second tirage.
    La derniere note est ramenee sur la tonique : une cadence, choix
    delibere plutot que quantique, pour que la phrase se referme."""
    degres = marche(n_notes)
    degres[-1] = 0
    durees = [DUREES[index_quantique(2)] for _ in range(n_notes)]
    return [(GAMME[d], duree) for d, duree in zip(degres, durees)]


def nappe(n_accords, duree_totale):
    """Un accord par section, tire par un registre de 2 qubits, tenu sur
    duree_totale/n_accords temps. L'accord reste indetermine tant que la
    mesure quantique n'a pas eu lieu."""
    ql = duree_totale / n_accords
    return [(ACCORDS[index_quantique(2)], ql) for _ in range(n_accords)]


def paire_intriquee():
    """Etat de Bell : le resultat est toujours '00' ou '11', jamais un
    melange. Les deux qubits ne sont plus decrits independamment."""
    qc = QuantumCircuit(2, 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure([0, 1], [0, 1])
    return next(iter(quantum_sample(qc, shots=1)))


def duo_intrique(n_notes=8):
    """La voix 1 vient de la meme marche quantique que la melodie. La voix 2
    en est deduite : unisson si la paire intriquee donne '00', tierce si
    elle donne '11'. Le lien entre les deux voix vient de l'intrication,
    pas d'un second tirage independant."""
    degres1 = marche(n_notes)
    voix1, voix2 = [], []
    for d1 in degres1:
        decalage = 2 if paire_intriquee() == "11" else 0
        d2 = min(d1 + decalage, len(GAMME) - 1)
        voix1.append(GAMME[d1])
        voix2.append(GAMME[d2])
    return voix1, voix2


def construire_partition():
    piece = stream.Score()
    piece.insert(0, tempo.MetronomeMark(number=90))

    notes_melodie = melodie(16)
    duree_melodie = sum(duree for _, duree in notes_melodie)

    piste_nappe = stream.Part()
    piste_nappe.insert(0, instrument.ElectricPiano())
    for accord, ql in nappe(4, duree_melodie):
        piste_nappe.append(chord.Chord(accord, quarterLength=ql))

    piste_melodie = stream.Part()
    piste_melodie.insert(0, instrument.Flute())
    for hauteur, duree in notes_melodie:
        piste_melodie.append(note.Note(hauteur, quarterLength=duree))

    voix1, voix2 = duo_intrique(8)

    piste_voix1 = stream.Part()
    piste_voix1.insert(0, instrument.Violin())
    piste_voix1.append(note.Rest(quarterLength=duree_melodie))
    for hauteur in voix1:
        piste_voix1.append(note.Note(hauteur, quarterLength=1))

    piste_voix2 = stream.Part()
    piste_voix2.insert(0, instrument.Clarinet())
    piste_voix2.append(note.Rest(quarterLength=duree_melodie))
    for hauteur in voix2:
        piste_voix2.append(note.Note(hauteur, quarterLength=1))

    for piste in (piste_nappe, piste_melodie, piste_voix1, piste_voix2):
        piece.insert(0, piste)

    return piece


if __name__ == "__main__":
    construire_partition().write("midi", fp="melodie_quantique.mid")
    print("melodie_quantique.mid genere")
