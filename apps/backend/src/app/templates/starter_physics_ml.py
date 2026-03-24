"""
Scientific Pipeline Template Definitions

Five domain-specific starter templates:
1. Physics ML — Neural network potentials + PyTorch + molecular dynamics
2. Quantum Computing — Qiskit circuits + VQC + hybrid ML
3. Bioinformatics — RDKit + Biopython + sequence analysis
4. Materials Science — LAMMPS + DFT + property prediction
5. General ML — Tabular data + time series + classification
"""

from __future__ import annotations

from app.models.tables import PipelineTemplate

# =============================================================================
# Template Data
# =============================================================================

TEMPLATES = [

    # -------------------------------------------------------------------------
    # 1. Physics ML Pipeline
    # -------------------------------------------------------------------------
    {
        "slug": "starter-physics-ml",
        "name": "Physics ML: Neural Network Potential",
        "description": (
            "End-to-end machine learning pipeline for fitting neural network "
            "potentials to quantum chemistry data. Combines PyTorch model "
            "training with validation against physical constraints "
            "(energy conservation, force consistency). Produces deployable "
            "MD potentials with provenance tracking."
        ),
        "category": "physics_ml",
        "domain": "physics",
        "scientific_fields": ["computational physics", "machine learning", "molecular dynamics"],
        "difficulty": "advanced",
        "tags": ["pytorch", "neural network potentials", "NequIP", "molecular dynamics", "MLFF"],
        "required_packages": [
            "torch>=2.0.0",
            "pytorch-lightning>=2.0.0",
            "ase>=3.22.0",
            "numpy>=1.24.0",
            "sympy>=1.12",
        ],
        "version": "1.0.0",
        "author": "ResearchCode Team",
        "is_featured": True,
        "is_verified": True,
        "example_input": {
            "training_data": "qm9_energies_forces.xyz",
            "validation_split": 0.2,
            "target_property": "energy",
            "epochs": 500,
            "learning_rate": 1e-3,
        },
        "expected_output_description": (
            "Trained PyTorch model (.pt checkpoint), training curves (loss vs epoch), "
            "validation metrics (energy MAE, force RMSE), parity plots, "
            "W3C PROV-O provenance document."
        ),
        "graph_definition": {
            "nodes": [
                {
                    "id": "hypothesis-node-1",
                    "type": "hypothesis",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "label": "Physics Hypothesis",
                        "description": "Analyze training data and formulate NN potential hypothesis",
                        "node_type": "hypothesis",
                    },
                },
                {
                    "id": "code-gen-node-1",
                    "type": "code_gen",
                    "position": {"x": 350, "y": 200},
                    "data": {
                        "label": "PyTorch Model Generator",
                        "description": "Generate E(3)-equivariant neural network architecture",
                        "node_type": "code_gen",
                        "config": {
                            "model_architecture": "graph_network",
                            "output_heads": ["energy", "forces"],
                            "activation": "swish",
                            "num_layers": 4,
                        },
                    },
                },
                {
                    "id": "simulator-node-1",
                    "type": "simulator",
                    "position": {"x": 600, "y": 200},
                    "data": {
                        "label": "Training Loop",
                        "description": "Train PyTorch model with gradient accumulation",
                        "node_type": "simulator",
                        "config": {
                            "backend": "pytorch",
                            "batch_size": 32,
                            "epochs": 500,
                            "optimizer": "AdamW",
                            "scheduler": "CosineAnnealing",
                        },
                    },
                },
                {
                    "id": "analyzer-node-1",
                    "type": "analyzer",
                    "position": {"x": 850, "y": 200},
                    "data": {
                        "label": "Physical Validation",
                        "description": "Validate energy conservation and force consistency",
                        "node_type": "analyzer",
                        "config": {
                            "tests": ["energy_conservation", "force_rotational_invariance", "size_extensivity"],
                        },
                    },
                },
                {
                    "id": "paper-writer-node-1",
                    "type": "paper_writer",
                    "position": {"x": 1100, "y": 200},
                    "data": {
                        "label": "Documentation",
                        "description": "Generate methods section and supplementary information",
                        "node_type": "paper_writer",
                        "config": {
                            "template": "nature_physics",
                            "include_code": True,
                            "include_figures": True,
                        },
                    },
                },
            ],
            "edges": [
                {"id": "e1", "source": "hypothesis-node-1", "target": "code-gen-node-1", "animated": True},
                {"id": "e2", "source": "code-gen-node-1", "target": "simulator-node-1", "animated": True},
                {"id": "e3", "source": "simulator-node-1", "target": "analyzer-node-1", "animated": True},
                {"id": "e4", "source": "analyzer-node-1", "target": "paper-writer-node-1", "animated": True},
            ],
        },
    },

    # -------------------------------------------------------------------------
    # 2. Quantum Computing Pipeline
    # -------------------------------------------------------------------------
    {
        "slug": "starter-quantum-vqc",
        "name": "Quantum ML: Variational Quantum Classifier",
        "description": (
            "Build and execute a Variational Quantum Circuit (VQC) for "
            "classification tasks. Combines Qiskit circuit construction, "
            "statevector simulation, and hybrid quantum-classical training. "
            "Implements data encoding, parameterized ansatz, and measurement."
        ),
        "category": "quantum",
        "domain": "quantum computing",
        "scientific_fields": ["quantum computing", "quantum machine learning", "classification"],
        "difficulty": "intermediate",
        "tags": ["qiskit", "VQC", "variational quantum circuit", "quantum classification", "Pennylane"],
        "required_packages": [
            "qiskit>=1.0.0",
            "qiskit-aer>=0.13.0",
            "qiskit-machine-learning>=0.7.0",
            "numpy>=1.24.0",
        ],
        "version": "1.0.0",
        "author": "ResearchCode Team",
        "is_featured": True,
        "is_verified": True,
        "example_input": {
            "num_data_qubits": 4,
            "num_ancilla": 1,
            "layers": 2,
            "shots": 1024,
            "backend": "statevector",
            "training_size": 100,
        },
        "expected_output_description": (
            "Trained VQC model parameters (JSON), classification accuracy vs classical baseline, "
            "quantum circuit diagram (SVG), Bloch sphere visualization, "
            "convergence plots, PROV-O provenance."
        ),
        "graph_definition": {
            "nodes": [
                {
                    "id": "hypothesis-node-1",
                    "type": "hypothesis",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "label": "Quantum Hypothesis",
                        "description": "Formulate quantum advantage hypothesis for classification",
                        "node_type": "hypothesis",
                    },
                },
                {
                    "id": "code-gen-node-1",
                    "type": "code_gen",
                    "position": {"x": 350, "y": 200},
                    "data": {
                        "label": "VQC Builder",
                        "description": "Generate parameterized quantum circuit with data encoding",
                        "node_type": "code_gen",
                        "config": {
                            "encoding": "angle",
                            "ansatz": "strongly_entangled",
                            "num_parameters": 24,
                        },
                    },
                },
                {
                    "id": "simulator-node-1",
                    "type": "simulator",
                    "position": {"x": 600, "y": 200},
                    "data": {
                        "label": "Qiskit Execution",
                        "description": "Execute circuits on Qiskit statevector simulator",
                        "node_type": "simulator",
                        "config": {
                            "backend": "qiskit",
                            "shots": 1024,
                            "optimization_level": 1,
                        },
                    },
                },
                {
                    "id": "analyzer-node-1",
                    "type": "analyzer",
                    "position": {"x": 850, "y": 200},
                    "data": {
                        "label": "Benchmark Analysis",
                        "description": "Compare VQC vs classical SVM/Random Forest",
                        "node_type": "analyzer",
                        "config": {
                            "baselines": ["svm", "random_forest", "neural_network"],
                            "metrics": ["accuracy", "f1", "auc_roc"],
                        },
                    },
                },
                {
                    "id": "paper-writer-node-1",
                    "type": "paper_writer",
                    "position": {"x": 1100, "y": 200},
                    "data": {
                        "label": "Quantum Paper",
                        "description": "Generate QML paper with circuit diagrams",
                        "node_type": "paper_writer",
                        "config": {
                            "template": "quantum",
                            "include_circuits": True,
                        },
                    },
                },
            ],
            "edges": [
                {"id": "e1", "source": "hypothesis-node-1", "target": "code-gen-node-1", "animated": True},
                {"id": "e2", "source": "code-gen-node-1", "target": "simulator-node-1", "animated": True},
                {"id": "e3", "source": "simulator-node-1", "target": "analyzer-node-1", "animated": True},
                {"id": "e4", "source": "analyzer-node-1", "target": "paper-writer-node-1", "animated": True},
            ],
        },
    },

    # -------------------------------------------------------------------------
    # 3. Bioinformatics Pipeline
    # -------------------------------------------------------------------------
    {
        "slug": "starter-bioinformatics",
        "name": "Bioinformatics: Molecular Property Prediction",
        "description": (
            "Full cheminformatics pipeline for predicting molecular properties "
            "(LogP, solubility, toxicity) from SMILES strings. Combines RDKit "
            "descriptor calculation, Morgan fingerprint generation, and "
            "Biopython sequence analysis for protein targets."
        ),
        "category": "bioinformatics",
        "domain": "biochemistry",
        "scientific_fields": ["cheminformatics", "bioinformatics", "drug discovery"],
        "difficulty": "beginner",
        "tags": ["rdkit", "biopython", "molecular fingerprints", "QSAR", "drug discovery"],
        "required_packages": [
            "rdkit>=2024.0.0",
            "biopython>=1.83",
            "pytorch>=2.0.0",
            "scikit-learn>=1.4.0",
            "pandas>=2.0.0",
        ],
        "version": "1.0.0",
        "author": "ResearchCode Team",
        "is_featured": True,
        "is_verified": True,
        "example_input": {
            "smiles_dataset": "chembl_molecule_set.smi",
            "target_property": "logp",
            "split": "scaffold",
            "test_size": 0.2,
        },
        "expected_output_description": (
            "Trained QSAR model (.pkl), descriptor importance ranking, "
            "parity plots for predicted vs measured properties, "
            "RDKit molecular visualizations (SVG), "
            "W3C PROV-O provenance document."
        ),
        "graph_definition": {
            "nodes": [
                {
                    "id": "hypothesis-node-1",
                    "type": "hypothesis",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "label": "Bioactivity Hypothesis",
                        "description": "Analyze structure-activity relationships",
                        "node_type": "hypothesis",
                    },
                },
                {
                    "id": "code-gen-node-1",
                    "type": "code_gen",
                    "position": {"x": 350, "y": 200},
                    "data": {
                        "label": "RDKit Descriptor Gen",
                        "description": "Generate RDKit descriptors and Morgan fingerprints",
                        "node_type": "code_gen",
                        "config": {
                            "descriptors": ["rdkit", "morgan", "maccs"],
                            "fingerprint_radius": 2,
                            "fingerprint_bits": 2048,
                        },
                    },
                },
                {
                    "id": "simulator-node-1",
                    "type": "simulator",
                    "position": {"x": 600, "y": 200},
                    "data": {
                        "label": "QSAR Training",
                        "description": "Train Random Forest + XGBoost ensemble",
                        "node_type": "simulator",
                        "config": {
                            "backend": "pytorch",
                            "models": ["random_forest", "xgboost"],
                            "cv_folds": 5,
                        },
                    },
                },
                {
                    "id": "analyzer-node-1",
                    "type": "analyzer",
                    "position": {"x": 850, "y": 200},
                    "data": {
                        "label": "Model Validation",
                        "description": "R², RMSE, MAE, y-randomization test",
                        "node_type": "analyzer",
                        "config": {
                            "metrics": ["r2", "rmse", "mae", "y_randomization"],
                            "external_validation": True,
                        },
                    },
                },
                {
                    "id": "paper-writer-node-1",
                    "type": "paper_writer",
                    "position": {"x": 1100, "y": 200},
                    "data": {
                        "label": "QSAR Paper",
                        "description": "Generate QSAR/QSPR paper with molecular figures",
                        "node_type": "paper_writer",
                        "config": {
                            "template": "cheminformatics",
                            "include_molecules": True,
                        },
                    },
                },
            ],
            "edges": [
                {"id": "e1", "source": "hypothesis-node-1", "target": "code-gen-node-1", "animated": True},
                {"id": "e2", "source": "code-gen-node-1", "target": "simulator-node-1", "animated": True},
                {"id": "e3", "source": "simulator-node-1", "target": "analyzer-node-1", "animated": True},
                {"id": "e4", "source": "analyzer-node-1", "target": "paper-writer-node-1", "animated": True},
            ],
        },
    },

    # -------------------------------------------------------------------------
    # 4. Materials Science Pipeline
    # -------------------------------------------------------------------------
    {
        "slug": "starter-materials",
        "name": "Materials Science: Crystal Property Prediction",
        "description": (
            "Materials genome initiative pipeline for predicting crystal "
            "properties (formation energy, band gap, bulk modulus) from "
            "structure files (CIF, POSCAR). Combines symmetry analysis, "
            "LAMMPS MD, and ML surrogate models."
        ),
        "category": "materials",
        "domain": "materials science",
        "scientific_fields": ["materials science", "computational chemistry", "crystallography"],
        "difficulty": "advanced",
        "tags": ["LAMMPS", "crystal structures", "CIF", "density functional theory", "property prediction"],
        "required_packages": [
            "pymatgen>=2024.0.0",
            "ase>=3.22.0",
            "lammps>=2024.0.0",
            "scikit-learn>=1.4.0",
            "torch>=2.0.0",
        ],
        "version": "1.0.0",
        "author": "ResearchCode Team",
        "is_featured": False,
        "is_verified": True,
        "example_input": {
            "structure_file": "materials_project_subset.cif",
            "properties": ["formation_energy_per_atom", "band_gap", "bulk_modulus"],
            "descriptor_type": "composition+structure",
        },
        "expected_output_description": (
            "ML surrogate model for materials properties, pareto front of property tradeoffs, "
            "CIF files with relaxation steps, LAMMPS output logs, "
            "SHAP feature importance analysis, PROV-O provenance."
        ),
        "graph_definition": {
            "nodes": [
                {
                    "id": "hypothesis-node-1",
                    "type": "hypothesis",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "label": "Materials Hypothesis",
                        "description": "Identify composition-structure-property relationships",
                        "node_type": "hypothesis",
                    },
                },
                {
                    "id": "code-gen-node-1",
                    "type": "code_gen",
                    "position": {"x": 350, "y": 200},
                    "data": {
                        "label": "Structure Processor",
                        "description": "Parse CIF/POSCAR and compute symmetry descriptors",
                        "node_type": "code_gen",
                        "config": {
                            "structure_format": "cif",
                            "symmetry_precision": 0.01,
                            " descriptors": ["composition", "symmetry", "coordination"],
                        },
                    },
                },
                {
                    "id": "simulator-node-1",
                    "type": "simulator",
                    "position": {"x": 600, "y": 200},
                    "data": {
                        "label": "LAMMPS Relaxation",
                        "description": "Run LAMMPS energy minimization and cell relaxation",
                        "node_type": "simulator",
                        "config": {
                            "ensemble": "npt",
                            "temperature": 300,
                            "timestep_fs": 1.0,
                            "n_steps": 10000,
                        },
                    },
                },
                {
                    "id": "analyzer-node-1",
                    "type": "analyzer",
                    "position": {"x": 850, "y": 200},
                    "data": {
                        "label": "Property Analysis",
                        "description": "ML surrogate model + uncertainty quantification",
                        "node_type": "analyzer",
                        "config": {
                            "models": ["gaussian_process", "gradient_boosting"],
                            "uncertainty": "aleatoric+epistemic",
                        },
                    },
                },
                {
                    "id": "paper-writer-node-1",
                    "type": "paper_writer",
                    "position": {"x": 1100, "y": 200},
                    "data": {
                        "label": "MGI Paper",
                        "description": "Generate MGI-aligned methods and data paper",
                        "node_type": "paper_writer",
                        "config": {
                            "template": "materials",
                            "include_cif": True,
                        },
                    },
                },
            ],
            "edges": [
                {"id": "e1", "source": "hypothesis-node-1", "target": "code-gen-node-1", "animated": True},
                {"id": "e2", "source": "code-gen-node-1", "target": "simulator-node-1", "animated": True},
                {"id": "e3", "source": "simulator-node-1", "target": "analyzer-node-1", "animated": True},
                {"id": "e4", "source": "analyzer-node-1", "target": "paper-writer-node-1", "animated": True},
            ],
        },
    },

    # -------------------------------------------------------------------------
    # 5. General ML Pipeline
    # -------------------------------------------------------------------------
    {
        "slug": "starter-general-ml",
        "name": "General ML: Tabular Classification",
        "description": (
            "Production-ready ML pipeline for tabular classification tasks. "
            "Implements data loading from CSV/Parquet, automated feature "
            "engineering, model selection (LightGBM/XGBoost/CatBoost ensemble), "
            "cross-validation, hyperparameter tuning, and model interpretability."
        ),
        "category": "general_ml",
        "domain": "machine learning",
        "scientific_fields": ["machine learning", "data science", "statistics"],
        "difficulty": "beginner",
        "tags": ["lightgbm", "xgboost", "catboost", "feature engineering", "hyperparameter tuning"],
        "required_packages": [
            "lightgbm>=4.0.0",
            "xgboost>=2.0.0",
            "catboost>=1.2.0",
            "scikit-learn>=1.4.0",
            "optuna>=3.5.0",
            "shap>=0.45.0",
            "pandas>=2.0.0",
            "numpy>=1.24.0",
        ],
        "version": "1.0.0",
        "author": "ResearchCode Team",
        "is_featured": True,
        "is_verified": True,
        "example_input": {
            "dataset": "titanic_train.csv",
            "target_column": "survived",
            "problem_type": "classification",
            "cv_folds": 5,
            "n_trials": 50,
        },
        "expected_output_description": (
            "Trained ensemble model (.pkl), feature importance (SHAP beeswarm plot), "
            "ROC/PR curves, cross-validation results, "
            "Hyperparameter optimization study (Optuna), "
            "CITATION.cff and codemeta.json for reproducibility."
        ),
        "graph_definition": {
            "nodes": [
                {
                    "id": "hypothesis-node-1",
                    "type": "hypothesis",
                    "position": {"x": 100, "y": 200},
                    "data": {
                        "label": "ML Hypothesis",
                        "description": "Formulate predictive modeling hypothesis",
                        "node_type": "hypothesis",
                    },
                },
                {
                    "id": "code-gen-node-1",
                    "type": "code_gen",
                    "position": {"x": 350, "y": 200},
                    "data": {
                        "label": "Feature Engineering",
                        "description": "Automated feature engineering and encoding",
                        "node_type": "code_gen",
                        "config": {
                            "numeric_strategy": "median",
                            "categorical_strategy": "target_encoding",
                            "feature_selection": "mutual_information",
                        },
                    },
                },
                {
                    "id": "simulator-node-1",
                    "type": "simulator",
                    "position": {"x": 600, "y": 200},
                    "data": {
                        "label": "Model Training",
                        "description": "Train LightGBM/XGBoost/CatBoost ensemble with Optuna tuning",
                        "node_type": "simulator",
                        "config": {
                            "models": ["lightgbm", "xgboost", "catboost"],
                            "ensemble_method": "stacking",
                            "n_trials": 50,
                            "cv_folds": 5,
                        },
                    },
                },
                {
                    "id": "analyzer-node-1",
                    "type": "analyzer",
                    "position": {"x": 850, "y": 200},
                    "data": {
                        "label": "Model Analysis",
                        "description": "SHAP interpretability and error analysis",
                        "node_type": "analyzer",
                        "config": {
                            "interpretability": ["shap", "permutation_importance"],
                            "error_analysis": True,
                        },
                    },
                },
                {
                    "id": "paper-writer-node-1",
                    "type": "paper_writer",
                    "position": {"x": 1100, "y": 200},
                    "data": {
                        "label": "ML Paper",
                        "description": "Generate ML paper with reproducibility checklist",
                        "node_type": "paper_writer",
                        "config": {
                            "template": "ml_journal",
                            "include_code": True,
                            "include_shap": True,
                        },
                    },
                },
            ],
            "edges": [
                {"id": "e1", "source": "hypothesis-node-1", "target": "code-gen-node-1", "animated": True},
                {"id": "e2", "source": "code-gen-node-1", "target": "simulator-node-1", "animated": True},
                {"id": "e3", "source": "simulator-node-1", "target": "analyzer-node-1", "animated": True},
                {"id": "e4", "source": "analyzer-node-1", "target": "paper-writer-node-1", "animated": True},
            ],
        },
    },
]


def get_template_by_slug(slug: str) -> dict | None:
    """Get a template definition by slug."""
    for t in TEMPLATES:
        if t["slug"] == slug:
            return t
    return None


def list_all_slugs() -> list[str]:
    """List all template slugs."""
    return [t["slug"] for t in TEMPLATES]


def get_templates_by_category(category: str) -> list[dict]:
    """Get all templates in a category."""
    return [t for t in TEMPLATES if t["category"] == category]
