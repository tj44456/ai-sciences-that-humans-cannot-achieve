"""DNA sequence-statistics calculator.

Nucleotide counts for a canonical DNA string over {A, C, G, T}.
GC fraction (Applied Bioinformatics, Chapter 1):

    gc_fraction = (G + C) / (A + T + G + C)

    gc_percent = 100 * gc_fraction

Watson-Crick reverse complement: pair A with T and G with C,
then reverse the complemented string so it is written 5' to 3'
on the opposite strand.

Counts and the GC fraction use exact integers and
fractions.Fraction. Results are labelled "computed". On the
science evidence ladder that is at most simulated. This is
classroom bioinformatics arithmetic, not a lab measurement, and
it does not design proteins, molecules, pathogens, or organisms.
"""
from __future__ import annotations

from fractions import Fraction

# Applied Bioinformatics, Chapter 1.2.1:
# Seq("ATGGCGGGAAAATGA") has published GC content 46.666666666666664.
APPLIED_BIOINFORMATICS_GC_SEQUENCE = "ATGGCGGGAAAATGA"
APPLIED_BIOINFORMATICS_GC_PERCENT = 46.666666666666664
APPLIED_BIOINFORMATICS_GC_LENGTH = 15
APPLIED_BIOINFORMATICS_GC_COUNT = 7

# Applied Bioinformatics, Chapter 1.2.3:
# reverse complement of ACGTACGTACGT is ACGTACGTACGT.
APPLIED_BIOINFORMATICS_PALINDROME = "ACGTACGTACGT"

DNA_BASES = frozenset("ACGT")
COMPLEMENT = str.maketrans("ACGT", "TGCA")


class SequenceStatsError(ValueError):
    """Input cannot be used for a DNA sequence-statistics calculation."""


def _as_dna(sequence) -> str:
    if not isinstance(sequence, str):
        raise SequenceStatsError("sequence must be a DNA string of A, C, G, and T")
    cleaned = "".join(sequence.split()).upper()
    if not cleaned:
        raise SequenceStatsError("sequence must contain at least one DNA base")
    unknown = sorted({base for base in cleaned if base not in DNA_BASES})
    if unknown:
        raise SequenceStatsError(
            "sequence must contain only A, C, G, and T; refused "
            + ",".join(unknown)
        )
    return cleaned


def nucleotide_counts(sequence) -> dict:
    """Return exact A, C, G, and T counts for a DNA sequence."""
    dna = _as_dna(sequence)
    counts = {base: dna.count(base) for base in "ACGT"}
    length = len(dna)
    return {
        "sequence": dna,
        "length": length,
        "A": counts["A"],
        "C": counts["C"],
        "G": counts["G"],
        "T": counts["T"],
        "counts": counts,
        "formula": "count each of A, C, G, and T",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def gc_fraction(sequence) -> dict:
    """Return the exact GC fraction (G + C) / length."""
    counted = nucleotide_counts(sequence)
    gc_count = counted["G"] + counted["C"]
    fraction = Fraction(gc_count, counted["length"])
    percent = 100 * fraction
    return {
        "sequence": counted["sequence"],
        "length": counted["length"],
        "gc_count": gc_count,
        "gc_fraction": fraction,
        "gc_percent": percent,
        "A": counted["A"],
        "C": counted["C"],
        "G": counted["G"],
        "T": counted["T"],
        "formula": "gc_fraction = (G + C) / (A + T + G + C)",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }


def reverse_complement(sequence) -> dict:
    """Return the Watson-Crick reverse complement written 5' to 3'."""
    dna = _as_dna(sequence)
    complement = dna.translate(COMPLEMENT)
    reverse = complement[::-1]
    return {
        "sequence": dna,
        "complement": complement,
        "reverse_complement": reverse,
        "length": len(dna),
        "formula": "pair A-T and G-C, then reverse",
        "label": "computed",
        "evidence_ladder_max": "simulated",
    }
