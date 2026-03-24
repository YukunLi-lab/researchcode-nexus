"""
ResearchCode Nexus — Physics ML Pipeline Agents

Scientific computing nodes for physics-based machine learning:
- PyTorch model training and evaluation
- SymPy symbolic physics derivation
- NumPy/SciPy numerical solvers
- LAMMPS MD simulation coordination
- Results validation against known physical laws
"""

from app.agents.physics.pytorch_model import PyTorchModelNode
from app.agents.physics.sympy_physics import SymPyPhysicsNode
from app.agents.physics.lammps_driver import LAMMPSNode

__all__ = [
    "PyTorchModelNode",
    "SymPyPhysicsNode",
    "LAMMPSNode",
]
