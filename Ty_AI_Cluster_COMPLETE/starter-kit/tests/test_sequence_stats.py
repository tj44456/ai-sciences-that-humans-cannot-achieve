"""DNA sequence-statistics calculator tests.

Standard library only.
"""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))

from tycluster.sequence_stats import (  # noqa: E402
    APPLIED_BIOINFORMATICS_GC_COUNT,
    APPLIED_BIOINFORMATICS_GC_LENGTH,
    APPLIED_BIOINFORMATICS_GC_PERCENT,
    APPLIED_BIOINFORMATICS_GC_SEQUENCE,
    APPLIED_BIOINFORMATICS_PALINDROME,
    SequenceStatsError,
    gc_fraction,
    nucleotide_counts,
    reverse_complement,
)

# Applied Bioinformatics, Chapter 1.2.1.
# Hendrix, Applied Bioinformatics, Oregon State open textbook, 2019.
# Sequence ATGGCGGGAAAATGA has published GC content 46.666666666666664.
# Checkable copy:
# https://open.oregonstate.education/appliedbioinformatics/chapter/chapter-1/
# The published percent is the IEEE-754 print of 100 * 7 / 15.
# The kit test uses a 1e-12 identity tolerance on that published percent
# and an exact Fraction check of 7/15.
GC_PERCENT_TOLERANCE = 1e-12

# Applied Bioinformatics, Chapter 1.2.3.
# reverse_complement of ACGTACGTACGT is ACGTACGTACGT.
# The same chapter prints the reverse of that string as TGCATGCATGCA.
# Reverse-complement identity is exact, so the stated tolerance is 0.


class TestSequenceStatsCalculator(unittest.TestCase):
    def test_applied_bioinformatics_gc_46_666_reference(self):
        got = gc_fraction(APPLIED_BIOINFORMATICS_GC_SEQUENCE)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["length"], APPLIED_BIOINFORMATICS_GC_LENGTH)
        self.assertEqual(got["gc_count"], APPLIED_BIOINFORMATICS_GC_COUNT)
        self.assertEqual(got["gc_fraction"], Fraction(7, 15))
        self.assertAlmostEqual(
            float(got["gc_percent"]),
            APPLIED_BIOINFORMATICS_GC_PERCENT,
            delta=GC_PERCENT_TOLERANCE,
        )

    def test_applied_bioinformatics_nucleotide_counts_reference(self):
        got = nucleotide_counts(APPLIED_BIOINFORMATICS_GC_SEQUENCE)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["A"], 6)
        self.assertEqual(got["T"], 2)
        self.assertEqual(got["G"], 6)
        self.assertEqual(got["C"], 1)
        self.assertEqual(got["length"], 15)
        self.assertEqual(got["A"] + got["C"] + got["G"] + got["T"], got["length"])

    def test_applied_bioinformatics_reverse_complement_palindrome_reference(self):
        got = reverse_complement(APPLIED_BIOINFORMATICS_PALINDROME)
        self.assertEqual(got["label"], "computed")
        self.assertEqual(got["evidence_ladder_max"], "simulated")
        self.assertEqual(got["reverse_complement"], APPLIED_BIOINFORMATICS_PALINDROME)
        self.assertEqual(got["sequence"][::-1], "TGCATGCATGCA")

    def test_reverse_complement_preserves_gc_fraction(self):
        forward = gc_fraction(APPLIED_BIOINFORMATICS_GC_SEQUENCE)
        reverse = reverse_complement(APPLIED_BIOINFORMATICS_GC_SEQUENCE)
        reverse_gc = gc_fraction(reverse["reverse_complement"])
        twice = reverse_complement(reverse["reverse_complement"])
        self.assertEqual(reverse["reverse_complement"], "TCATTTTCCCGCCAT")
        self.assertEqual(reverse_gc["gc_fraction"], forward["gc_fraction"])
        self.assertEqual(twice["reverse_complement"], forward["sequence"])
        self.assertEqual(reverse["label"], "computed")

    def test_lowercase_and_whitespace_are_accepted(self):
        got = gc_fraction("atggcggg aaaatga")
        self.assertEqual(got["sequence"], APPLIED_BIOINFORMATICS_GC_SEQUENCE)
        self.assertEqual(got["gc_fraction"], Fraction(7, 15))
        counts = nucleotide_counts("atg")
        self.assertEqual(counts["A"], 1)
        self.assertEqual(counts["T"], 1)
        self.assertEqual(counts["G"], 1)
        self.assertEqual(counts["C"], 0)

    def test_bad_input_refused(self):
        with self.assertRaises(SequenceStatsError):
            nucleotide_counts("")
        with self.assertRaises(SequenceStatsError):
            gc_fraction("   ")
        with self.assertRaises(SequenceStatsError):
            reverse_complement("ATGCN")
        with self.assertRaises(SequenceStatsError):
            nucleotide_counts("AUGC")
        with self.assertRaises(SequenceStatsError):
            gc_fraction(None)
        with self.assertRaises(SequenceStatsError):
            reverse_complement(b"ATGC")
        with self.assertRaises(SequenceStatsError):
            nucleotide_counts(["A", "T"])


if __name__ == "__main__":
    unittest.main()
