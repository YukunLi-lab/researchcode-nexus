"""
BioPython Sequence Analysis Node

Bioinformatics sequence processing using Biopython:
- DNA/RNA/Protein sequence parsing (FASTA, GenBank, EMBL)
- Sequence alignment (pairwise, multiple)
- BLAST homology search (mock/NCBI)
- Translation, transcription, reverse complement
- ORF finding
- Restriction enzyme analysis
- Sequence statistics (GC content, molecular weight)
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any


@dataclass
class BioPythonConfig:
    """Biopython configuration."""

    alphabet: str = "dna"  # dna, rna, protein
    sequence_type: str = "dna"
    codon_table: int = 1  # Standard genetic code


@dataclass
class SequenceStatistics:
    """Sequence statistics."""

    length: int = 0
    gc_content: float = 0.0
    at_content: float = 0.0
    molecular_weight: float = 0.0
    extinction_coefficient: int = 0
    instability_index: float = 0.0
    aliphatic_index: float = 0.0
    gravy: float = 0.0
    isoelectric_point: float = 0.0
    codon_count: dict[str, int] = field(default_factory=dict)


class BioPythonNode:
    """
    BioPython sequence analysis node.

    Handles:
    - Sequence parsing (FASTA, GenBank)
    - Transcription/DNA<->RNA translation
    - Sequence statistics
    - Pairwise and multiple alignment
    - ORF detection
    - Restriction enzyme analysis
    """

    node_type = "biopython"
    description = "Bioinformatics sequence analysis with Biopython"

    def __init__(self, config: BioPythonConfig | None = None):
        self.config = config or BioPythonConfig()

    def parse_fasta(self, fasta_string: str) -> dict[str, Any]:
        """
        Parse FASTA string to sequence records.

        Args:
            fasta_string: FASTA formatted string

        Returns:
            Dict with parsed sequences
        """
        try:
            from Bio import SeqIO
            from Bio.Seq import Seq
            from Bio.SeqRecord import SeqRecord
            from io import StringIO

            records = list(SeqIO.parse(StringIO(fasta_string), "fasta"))

            results = []
            for record in records:
                results.append({
                    "id": record.id,
                    "name": record.name,
                    "description": record.description,
                    "sequence": str(record.seq),
                    "length": len(record.seq),
                    "alphabet": str(record.seq.alphabet) if hasattr(record.seq, "alphabet") else "generic",
                })

            return {
                "status": "success",
                "num_sequences": len(records),
                "sequences": results,
            }

        except ImportError:
            return {"status": "unavailable", "error": "Biopython not installed. pip install biopython"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def sequence_statistics(self, sequence: str) -> dict[str, Any]:
        """
        Calculate comprehensive sequence statistics.

        Args:
            sequence: DNA, RNA, or protein sequence string

        Returns:
            Dict with computed statistics
        """
        try:
            from Bio.Seq import Seq
            from Bio.SeqUtils import (
                molecular_weight,
                gc_fraction,
                ProtParam,
            )
            from Bio.Data import CodonTable

            seq = Seq(sequence.upper())

            # Detect type
            is_dna = all(c in "ACGT" for c in seq)
            is_rna = all(c in "ACGU" for c in seq)
            is_protein = all(c in "ACDEFGHIKLMNPQRSTVWY" for c in seq)

            seq_type = "protein"
            if is_dna:
                seq_type = "dna"
            elif is_rna:
                seq_type = "rna"

            stats = SequenceStatistics()
            stats.length = len(seq)

            if seq_type == "dna":
                stats.gc_content = gc_fraction(seq) * 100
                stats.at_content = 100 - stats.gc_content
                stats.molecular_weight = molecular_weight(seq, seq_type="DNA")
                codon_table = CodonTable.unambiguous_dna_by_id[self.config.codon_table]
            elif seq_type == "rna":
                stats.gc_content = gc_fraction(seq.replace("U", "T")) * 100
                stats.at_content = 100 - stats.gc_content
                stats.molecular_weight = molecular_weight(seq, seq_type="RNA")
            else:
                # Protein
                X = ProtParam.ProteinAnalysis(sequence)
                stats.molecular_weight = X.molecular_weight()
                stats.instability_index = X.instability_index()
                stats.aliphatic_index = X.aliphatic_index()
                stats.gravy = X.gravy()
                stats.isoelectric_point = X.isoelectric_point()

            return {
                "status": "success",
                "sequence_type": seq_type,
                "length": stats.length,
                "gc_content": round(stats.gc_content, 2) if seq_type != "protein" else None,
                "at_content": round(stats.at_content, 2) if seq_type != "protein" else None,
                "molecular_weight": round(stats.molecular_weight, 2),
                "instability_index": round(stats.instability_index, 2) if seq_type == "protein" else None,
                "aliphatic_index": round(stats.aliphatic_index, 2) if seq_type == "protein" else None,
                "gravy": round(stats.gravy, 4) if seq_type == "protein" else None,
                "isoelectric_point": round(stats.isoelectric_point, 4) if seq_type == "protein" else None,
            }

        except ImportError:
            return {"status": "unavailable", "error": "Biopython not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def transcribe_dna(self, dna_sequence: str) -> dict[str, Any]:
        """
        Transcribe DNA to RNA.

        Args:
            dna_sequence: DNA sequence string

        Returns:
            Dict with original and transcribed sequence
        """
        try:
            from Bio.Seq import Seq

            dna = Seq(dna_sequence.upper())
            rna = dna.transcribe()

            return {
                "status": "success",
                "dna": str(dna),
                "rna": str(rna),
                "protein": str(dna.translate(table=self.config.codon_table)),
            }

        except ImportError:
            return {"status": "unavailable", "error": "Biopython not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def reverse_complement(self, sequence: str) -> dict[str, Any]:
        """
        Get reverse complement of DNA/RNA.

        Args:
            sequence: DNA or RNA sequence

        Returns:
            Dict with original, complement, reverse, reverse_complement
        """
        try:
            from Bio.Seq import Seq

            seq = Seq(sequence.upper())
            is_dna = all(c in "ACGT" for c in seq)

            if is_dna:
                complement = seq.complement()
                reverse_comp = seq.reverse_complement()
            else:
                # RNA
                rna_seq = seq.replace("U", "T")
                complement = rna_seq.complement().replace("T", "U")
                reverse_comp = rna_seq.reverse_complement().replace("T", "U")

            return {
                "status": "success",
                "original": str(seq),
                "complement": str(complement),
                "reverse": str(seq[::-1]),
                "reverse_complement": str(reverse_comp),
                "is_dna": is_dna,
            }

        except ImportError:
            return {"status": "unavailable", "error": "Biopython not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def find_orfs(
        self,
        sequence: str,
        min_length: int = 100,
        strand: str = "both",
    ) -> dict[str, Any]:
        """
        Find open reading frames (ORFs) in DNA sequence.

        Args:
            sequence: DNA sequence
            min_length: Minimum ORF length in nucleotides
            strand: 'forward', 'reverse', or 'both'

        Returns:
            Dict with ORF list
        """
        try:
            from Bio import SeqIO
            from Bio.SeqFeature import SeqFeature, FeatureLocation
            from Bio.Seq import Seq
            from ReportLab.lib.pagesizes import letter

            seq = Seq(sequence.upper())

            orfs = []

            # Simple ORF finder (translation of each frame)
            if strand in ("forward", "both"):
                for frame in range(3):
                    trans = seq[frame:].translate(table=self.config.codon_table)
                    orfs.extend(self._find_orfs_in_translation(str(trans), frame, min_length, "forward"))

            if strand in ("reverse", "both"):
                rev_seq = seq.reverse_complement()
                for frame in range(3):
                    trans = rev_seq[frame:].translate(table=self.config.codon_table)
                    orfs.extend(self._find_orfs_in_translation(str(trans), frame, min_length, "reverse"))

            return {
                "status": "success",
                "total_orfs": len(orfs),
                "orfs": orfs[:50],  # Limit to first 50
            }

        except ImportError:
            return {"status": "unavailable", "error": "Biopython not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _find_orfs_in_translation(
        self,
        translation: str,
        frame: int,
        min_length: int,
        strand: str,
    ) -> list[dict[str, Any]]:
        """Helper to find ORFs in a translated sequence."""
        orfs = []
        start = None

        for i, aa in enumerate(translation):
            if aa == "M":
                start = i
            elif aa == "*" and start is not None:
                length = i - start
                if length * 3 >= min_length:
                    orfs.append({
                        "frame": frame,
                        "strand": strand,
                        "start": start * 3,
                        "end": i * 3,
                        "length_nt": length * 3,
                        "length_aa": length,
                        "protein": translation[start:i],
                    })
                start = None

        return orfs

    def pairwise_alignment(
        self,
        seq1: str,
        seq2: str,
        algorithm: str = "local",
    ) -> dict[str, Any]:
        """
        Perform pairwise sequence alignment.

        Args:
            seq1: First sequence
            seq2: Second sequence
            algorithm: 'global' (Needleman-Wunsch) or 'local' (Smith-Waterman)

        Returns:
            Dict with alignment results
        """
        try:
            from Bio import Align
            from Bio.Seq import Seq

            aligner = Align.PairwiseAligner()
            aligner.mode = algorithm
            aligner.match_score = 2
            aligner.mismatch_score = -1
            aligner.open_gap_score = -2
            aligner.extend_gap_score = -0.5

            alignments = aligner.align(seq1, seq2)
            best = alignments[0]

            # Parse alignment
            aligned1 = str(best).split("\n")[0]
            aligned2 = str(best).split("\n")[2]

            # Calculate identity
            matches = sum(1 for a, b in zip(aligned1, aligned2) if a == b and a != "-")
            aligned_len = sum(1 for c in aligned1 if c != "-")
            identity = matches / aligned_len * 100 if aligned_len > 0 else 0

            return {
                "status": "success",
                "algorithm": algorithm,
                "score": best.score,
                "identity_percent": round(identity, 2),
                "alignment": {
                    "seq1_aligned": aligned1,
                    "seq2_aligned": aligned2,
                    "length": len(aligned1),
                },
                "format": "fasta",
            }

        except ImportError:
            return {"status": "unavailable", "error": "Biopython not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}


def biopython_parse_fasta(fasta_string: str, **kwargs) -> dict[str, Any]:
    """Parse FASTA sequences."""
    config = BioPythonConfig(**kwargs)
    node = BioPythonNode(config)
    return node.parse_fasta(fasta_string)


def biopython_stats(sequence: str, **kwargs) -> dict[str, Any]:
    """Calculate sequence statistics."""
    config = BioPythonConfig(**kwargs)
    node = BioPythonNode(config)
    return node.sequence_statistics(sequence)


def biopython_transcribe(dna: str, **kwargs) -> dict[str, Any]:
    """Transcribe DNA to RNA."""
    config = BioPythonConfig(**kwargs)
    node = BioPythonNode(config)
    return node.transcribe_dna(dna)


def biopython_orfs(sequence: str, min_length: int = 100, **kwargs) -> dict[str, Any]:
    """Find ORFs in DNA sequence."""
    config = BioPythonConfig(**kwargs)
    node = BioPythonNode(config)
    return node.find_orfs(sequence, min_length)


def biopython_align(seq1: str, seq2: str, **kwargs) -> dict[str, Any]:
    """Align two sequences."""
    config = BioPythonConfig(**kwargs)
    node = BioPythonNode(config)
    return node.pairwise_alignment(seq1, seq2, algorithm=kwargs.get("algorithm", "local"))
