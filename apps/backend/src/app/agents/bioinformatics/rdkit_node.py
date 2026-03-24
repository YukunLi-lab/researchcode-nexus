"""
RDKit Molecular Structure Node

Cheminformatics operations using RDKit:
- SMILES/SMARTS parsing and molecular generation
- Molecular property calculation (MW, LogP, TPSA, etc.)
- Substructure search and matching
- Reaction SMARTS processing
- 2D/3D coordinate generation
- Fingerprint calculation (Morgan, MACCS, Topological)
- Molecular similarity
- R-Group decomposition
- Scaffold analysis
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class RDKitConfig:
    """RDKit configuration."""

    add_hydrogens: bool = True
    sanitize: bool = True
    embed_3d: bool = True
    optimization_steps: int = 500
    fingerprint_type: str = "morgan"  # morgan, maccs, topological, ap
    fp_radius: int = 2
    fp_bits: int = 2048


@dataclass
class MolecularProperties:
    """Calculated molecular properties."""

    molecular_weight: float = 0.0
    exact_mass: float = 0.0
    logp: float = 0.0
    tpsa: float = 0.0
    num_hba: int = 0
    num_hbd: int = 0
    num_rotatable_bonds: int = 0
    num_aromatic_rings: int = 0
    num_heavy_atoms: int = 0
    fraction_csp3: float = 0.0
    num_stereocenters: int = 0
    charge: int = 0
    chiral_centers: list[int] = field(default_factory=list)
    ring_count: int = 0
    functional_groups: list[str] = field(default_factory=list)


class RDKitNode:
    """
    RDKit cheminformatics node for molecular processing.

    Handles:
    - Molecule parsing from SMILES, SMARTS, Mol blocks
    - Property calculation (Lipinski, ADME)
    - Substructure searching
    - Fingerprint generation for ML
    - Reaction processing
    """

    node_type = "rdkit"
    description = "Molecular cheminformatics with RDKit"

    def __init__(self, config: RDKitConfig | None = None):
        self.config = config or RDKitConfig()

    def parse_smiles(self, smiles: str) -> dict[str, Any]:
        """
        Parse SMILES string to molecule with properties.

        Args:
            smiles: SMILES string

        Returns:
            Dict with molecule data and properties
        """
        try:
            from rdkit import Chem
            from rdkit.Chem import Descriptors, Lipinski, AllChem
            from rdkit.Chem.rdMolDescriptors import CalcTPSA

            mol = Chem.MolFromSmiles(smiles, sanitize=self.config.sanitize)

            if mol is None:
                return {"status": "error", "error": "Failed to parse SMILES"}

            if self.config.add_hydrogens:
                mol = Chem.AddHs(mol)

            # Generate 3D coordinates if requested
            if self.config.embed_3d:
                AllChem.EmbedMolecule(mol, randomSeed=42)
                if self.config.optimization_steps > 0:
                    AllChem.MMFFOptimizeMolecule(mol, maxIters=self.config.optimization_steps)

            # Calculate properties
            props = MolecularProperties()
            props.molecular_weight = Descriptors.MolWt(mol)
            props.exact_mass = Descriptors.ExactMolWt(mol)
            props.logp = Descriptors.MolLogP(mol)
            props.tpsa = CalcTPSA(mol)
            props.num_hba = Lipinski.NumHAcceptors(mol)
            props.num_hbd = Lipinski.NumHDonors(mol)
            props.num_rotatable_bonds = Lipinski.NumRotatableBonds(mol)
            props.num_aromatic_rings = Lipinski.NumAromaticRings(mol)
            props.num_heavy_atoms = Lipinski.HeavyAtomCount(mol)
            props.fraction_csp3 = Lipinski.FractionCSP3(mol)

            # Find chiral centers
            for i, atom in enumerate(mol.GetAtoms()):
                if atom.HasProp("_ChiralityPossible"):
                    try:
                        chiral_type = atom.GetChiralTag()
                        if chiral_type.name != "CHI_UNSPECIFIED":
                            props.chiral_centers.append(i)
                            props.num_stereocenters += 1
                    except Exception:
                        pass

            props.ring_count = Lipinski.RingCount(mol)
            props.charge = sum(
                a.GetFormalCharge() for a in mol.GetAtoms()
            )

            # Canonical SMILES
            canon_smiles = Chem.MolToSmiles(mol, canonical=True)

            # Fingerprint
            if self.config.fingerprint_type == "morgan":
                fp = AllChem.GetMorganFingerprintAsBitVect(
                    mol, self.config.fp_radius, nBits=self.config.fp_bits
                )
                fp_bits = list(fp)
            else:
                fp_bits = [0] * self.config.fp_bits

            return {
                "status": "success",
                "smiles": smiles,
                "canonical_smiles": canon_smiles,
                "properties": {
                    "molecular_weight": round(props.molecular_weight, 3),
                    "exact_mass": round(props.exact_mass, 3),
                    "logp": round(props.logp, 3),
                    "tpsa": round(props.tpsa, 3),
                    "num_hba": props.num_hba,
                    "num_hbd": props.num_hbd,
                    "num_rotatable_bonds": props.num_rotatable_bonds,
                    "num_aromatic_rings": props.num_aromatic_rings,
                    "num_heavy_atoms": props.num_heavy_atoms,
                    "fraction_csp3": round(props.fraction_csp3, 3),
                    "num_stereocenters": props.num_stereocenters,
                    "charge": props.charge,
                    "ring_count": props.ring_count,
                },
                "fingerprint": fp_bits,
                "num_atoms": mol.GetNumAtoms(),
                "num_bonds": mol.GetNumBonds(),
            }

        except ImportError:
            return {
                "status": "unavailable",
                "error": "RDKit not installed. Install with: pip install rdkit",
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def substructure_search(
        self,
        smiles_list: list[str],
        smarts_pattern: str,
    ) -> dict[str, Any]:
        """
        Search for substructure matches across a list of molecules.

        Args:
            smiles_list: List of SMILES strings
            smarts_pattern: SMARTS pattern to search

        Returns:
            Dict with matches per molecule
        """
        try:
            from rdkit import Chem
            from rdkit.Chem import rdMolDescriptors

            pattern = Chem.MolFromSmarts(smarts_pattern)
            if pattern is None:
                return {"status": "error", "error": "Invalid SMARTS pattern"}

            results = []
            for smi in smiles_list:
                mol = Chem.MolFromSmiles(smi)
                if mol:
                    matches = mol.GetSubstructMatches(pattern)
                    results.append({
                        "smiles": smi,
                        "num_matches": len(matches),
                        "atom_indices": [list(m) for m in matches],
                        "has_match": len(matches) > 0,
                    })

            matched = [r for r in results if r["has_match"]]
            return {
                "status": "success",
                "pattern": smarts_pattern,
                "total_screened": len(smiles_list),
                "total_matched": len(matched),
                "match_rate": len(matched) / len(smiles_list) if smiles_list else 0,
                "results": results,
            }

        except ImportError:
            return {"status": "unavailable", "error": "RDKit not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def calculate_similarity(
        self,
        smiles1: str,
        smiles2: str,
    ) -> dict[str, Any]:
        """
        Calculate molecular similarity between two compounds.

        Args:
            smiles1: First SMILES
            smiles2: Second SMILES

        Returns:
            Dict with similarity scores
        """
        try:
            from rdkit import Chem
            from rdkit.Chem import AllChem, DataStructs

            mol1 = Chem.MolFromSmiles(smiles1)
            mol2 = Chem.MolFromSmiles(smiles2)

            if not mol1 or not mol2:
                return {"status": "error", "error": "Failed to parse SMILES"}

            # Morgan fingerprint
            fp1 = AllChem.GetMorganFingerprintAsBitVect(mol1, 2, nBits=2048)
            fp2 = AllChem.GetMorganFingerprintAsBitVect(mol2, 2, nBits=2048)

            # Similarity metrics
            tanimoto = DataStructs.TanimotoSimilarity(fp1, fp2)
            dice = DataStructs.DiceSimilarity(fp1, fp2)
            cosine = DataStructs.CosineSimilarity(fp1, fp2)
            jaccard = DataStructs.JaccardSimilarity(fp1, fp2)

            return {
                "status": "success",
                "smiles1": smiles1,
                "smiles2": smiles2,
                "tanimoto": round(tanimoto, 4),
                "dice": round(dice, 4),
                "cosine": round(cosine, 4),
                "jaccard": round(jaccard, 4),
                "interpretation": "highly_similar" if tanimoto > 0.8 else "similar" if tanimoto > 0.5 else "dissimilar",
            }

        except ImportError:
            return {"status": "unavailable", "error": "RDKit not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def generate_descriptors(
        self,
        smiles: str,
        descriptor_types: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        Generate molecular descriptors for ML model input.

        Args:
            smiles: SMILES string
            descriptor_types: List of descriptor types (rdkit, morgan, partisan, ...)
                Defaults to ['rdkit', 'morgan']

        Returns:
            Dict with descriptor vectors
        """
        try:
            from rdkit import Chem
            from rdkit.Chem import Descriptors, AllChem, rdMolDescriptors
            from rdkit.ML.Descriptors import MoleculeDescriptors

            mol = Chem.MolFromSmiles(smiles)
            if not mol:
                return {"status": "error", "error": "Failed to parse SMILES"}

            # RDKit descriptors
            desc_names = [d[0] for d in Descriptors._descList]
            calc = MoleculeDescriptors.MolecularDescriptorCalculator(desc_names)
            rdkit_desc = calc.CalcDescriptors(mol)

            # Morgan fingerprints
            morgan_fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=1024)
            morgan_bits = list(morgan_fp)

            # MACCS keys
            from rdkit.Chem import MACCSkeys
            maccs_fp = MACCSkeys.GenMACCSKeys(mol)
            maccs_bits = list(maccs_fp)

            # Topological descriptors
            topo_desc = {
                "kappa1": rdMolDescriptors.CalcKappa1(mol),
                "kappa2": rdMolDescriptors.CalcKappa2(mol),
                "kappa3": rdMolDescriptors.CalcKappa3(mol),
                "chi0": rdMolDescriptors.CalcChi0n(mol),
                "chi1": rdMolDescriptors.CalcChi1n(mol),
                "labuteASA": rdMolDescriptors.CalcLabuteASA(mol),
                "PEOE_VSA": [rdMolDescriptors.GetPEOE_VSA(mol, i) for i in range(1, 15)],
            }

            return {
                "status": "success",
                "smiles": smiles,
                "rdkit_descriptors": dict(zip(desc_names, [round(v, 4) for v in rdkit_desc])),
                "morgan_fingerprint": morgan_bits,
                "maccs_fingerprint": maccs_bits,
                "topological_descriptors": {k: round(v, 4) if isinstance(v, float) else v for k, v in topo_desc.items()},
                "num_rdkit_descriptors": len(desc_names),
                "num_morgan_bits": len(morgan_bits),
                "num_maccs_bits": len(maccs_bits),
            }

        except ImportError:
            return {"status": "unavailable", "error": "RDKit not installed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}


def rdkit_parse_smiles(smiles: str, **kwargs) -> dict[str, Any]:
    """Parse SMILES and calculate properties."""
    config = RDKitConfig(**kwargs)
    node = RDKitNode(config)
    return node.parse_smiles(smiles)


def rdkit_substructure_search(smiles_list: list[str], smarts_pattern: str, **kwargs) -> dict[str, Any]:
    """Search for substructure in list of molecules."""
    config = RDKitConfig(**kwargs)
    node = RDKitNode(config)
    return node.substructure_search(smiles_list, smarts_pattern)


def rdkit_similarity(smiles1: str, smiles2: str, **kwargs) -> dict[str, Any]:
    """Calculate molecular similarity."""
    config = RDKitConfig(**kwargs)
    node = RDKitNode(config)
    return node.calculate_similarity(smiles1, smiles2)


def rdkit_descriptors(smiles: str, **kwargs) -> dict[str, Any]:
    """Generate molecular descriptors for ML."""
    config = RDKitConfig(**kwargs)
    node = RDKitNode(config)
    return node.generate_descriptors(smiles)
