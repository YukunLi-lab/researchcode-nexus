"""
PyTorch Model Training Node

Handles neural network model lifecycle:
- Architecture definition (FC, CNN, RNN, Transformer)
- Training loop with gradient accumulation
- Checkpointing and best-model selection
- Learning rate scheduling
- Metric tracking (loss, accuracy, custom)
- GPU/CPU device management
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

from app.agents.base import AgentState, BaseAgent
from app.services.sandbox import SandboxExecutor


@dataclass
class TrainingConfig:
    """PyTorch training configuration."""

    model_type: str = "feedforward"  # feedforward, convolutional, recurrent, transformer
    hidden_dims: list[int] = field(default_factory=lambda: [256, 128])
    activation: str = "relu"
    dropout: float = 0.2
    learning_rate: float = 1e-3
    weight_decay: float = 1e-5
    batch_size: int = 32
    epochs: int = 100
    gradient_accumulation_steps: int = 1
    warmup_epochs: int = 5
    scheduler: str = "cosine"  # cosine, step, exponential, none
    early_stopping_patience: int = 10
    checkpoint_dir: str = "/tmp/checkpoints"
    device: str = "auto"  # auto, cuda, cpu, mps


@dataclass
class TrainingMetrics:
    """Training run metrics."""

    train_loss: list[float] = field(default_factory=list)
    val_loss: list[float] = field(default_factory=list)
    train_accuracy: list[float] = field(default_factory=list)
    val_accuracy: list[float] = field(default_factory=list)
    learning_rates: list[float] = field(default_factory=list)
    epoch_durations: list[float] = field(default_factory=list)
    best_epoch: int = 0
    best_val_loss: float = float("inf")
    total_parameters: int = 0
    trainable_parameters: int = 0


class SimpleFeedforward(nn.Module):
    """Simple feedforward network for tabular data."""

    def __init__(self, input_dim: int, hidden_dims: list[int], output_dim: int, dropout: float = 0.2):
        super().__init__()
        layers = []
        prev_dim = input_dim
        for h_dim in hidden_dims:
            layers.extend([
                nn.Linear(prev_dim, h_dim),
                nn.ReLU() if dropout > 0 else nn.Identity(),
                nn.Dropout(dropout) if dropout > 0 else nn.Identity(),
            ])
            prev_dim = h_dim
        layers.append(nn.Linear(prev_dim, output_dim))
        self.network = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.network(x)


class PyTorchModelNode(BaseAgent):
    """
    PyTorch model training agent for physics ML pipelines.

    Handles:
    - Automatic device selection (CUDA/MPS/CPU)
    - Training loop with validation
    - Checkpoint management
    - Learning rate scheduling
    - Early stopping
    - Metrics logging
    """

    node_type = "pytorch_model"
    description = "Neural network model training with PyTorch"

    def __init__(self, config: TrainingConfig | None = None):
        self.config = config or TrainingConfig()
        self._device = None
        self._model = None
        self._optimizer = None
        self._scheduler = None
        self._metrics = TrainingMetrics()

    @property
    def device(self) -> torch.device:
        """Auto-detect best available device."""
        if self._device is None:
            if self.config.device == "auto":
                if torch.cuda.is_available():
                    self._device = torch.device("cuda")
                elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                    self._device = torch.device("mps")
                else:
                    self._device = torch.device("cpu")
            else:
                self._device = torch.device(self.config.device)
        return self._device

    def _build_model(self, input_dim: int, output_dim: int) -> nn.Module:
        """Build model based on configuration."""
        if self.config.model_type == "feedforward":
            model = SimpleFeedforward(
                input_dim=input_dim,
                hidden_dims=self.config.hidden_dims,
                output_dim=output_dim,
                dropout=self.config.dropout,
            )
        else:
            raise ValueError(f"Unknown model type: {self.config.model_type}")

        self._metrics.total_parameters = sum(p.numel() for p in model.parameters())
        self._metrics.trainable_parameters = sum(
            p.numel() for p in model.parameters() if p.requires_grad
        )
        return model

    def _create_optimizer(self, model: nn.Module) -> torch.optim.Optimizer:
        """Create optimizer with weight decay."""
        return torch.optim.AdamW(
            model.parameters(),
            lr=self.config.learning_rate,
            weight_decay=self.config.weight_decay,
        )

    def _create_scheduler(self, optimizer: torch.optim.Optimizer) -> Any:
        """Create learning rate scheduler."""
        if self.config.scheduler == "cosine":
            return torch.optim.lr_scheduler.CosineAnnealingLR(
                optimizer, T_max=self.config.epochs, eta_min=self.config.learning_rate * 0.01
            )
        elif self.config.scheduler == "step":
            return torch.optim.lr_scheduler.StepLR(
                optimizer, step_size=30, gamma=0.1
            )
        elif self.config.scheduler == "exponential":
            return torch.optim.lr_scheduler.ExponentialLR(optimizer, gamma=0.95)
        return None

    async def train(
        self,
        train_dataset: Dataset,
        val_dataset: Dataset | None = None,
        input_dim: int = 10,
        output_dim: int = 1,
    ) -> dict[str, Any]:
        """
        Run full training loop.

        Args:
            train_dataset: Training dataset
            val_dataset: Optional validation dataset
            input_dim: Input feature dimension
            output_dim: Output dimension (e.g., number of classes)

        Returns:
            Dictionary with training metrics and checkpoint path
        """
        Path(self.config.checkpoint_dir).mkdir(parents=True, exist_ok=True)

        model = self._build_model(input_dim, output_dim).to(self.device)
        self._model = model
        optimizer = self._create_optimizer(model)
        self._optimizer = optimizer
        self._scheduler = self._create_scheduler(optimizer)

        criterion = nn.CrossEntropyLoss() if output_dim > 1 else nn.MSELoss()

        train_loader = DataLoader(
            train_dataset, batch_size=self.config.batch_size, shuffle=True, drop_last=True
        )
        val_loader = DataLoader(val_dataset, batch_size=self.config.batch_size) if val_dataset else None

        patience_counter = 0

        for epoch in range(self.config.epochs):
            epoch_start = time.time()

            # Training phase
            model.train()
            train_loss = 0.0
            train_correct = 0
            train_total = 0

            optimizer.zero_grad()
            for step, (inputs, targets) in enumerate(train_loader):
                inputs, targets = inputs.to(self.device), targets.to(self.device)

                outputs = model(inputs)
                if output_dim == 1:
                    loss = criterion(outputs.squeeze(), targets.float())
                else:
                    loss = criterion(outputs, targets)

                loss = loss / self.config.gradient_accumulation_steps
                loss.backward()

                if (step + 1) % self.config.gradient_accumulation_steps == 0:
                    torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                    optimizer.step()
                    optimizer.zero_grad()

                train_loss += loss.item() * self.config.gradient_accumulation_steps
                if output_dim > 1:
                    _, predicted = outputs.max(1)
                    train_total += targets.size(0)
                    train_correct += predicted.eq(targets).sum().item()

            train_loss /= len(train_loader)
            self._metrics.train_loss.append(train_loss)

            if output_dim > 1:
                self._metrics.train_accuracy.append(100.0 * train_correct / train_total)

            # Validation phase
            val_loss = 0.0
            val_correct = 0
            val_total = 0

            if val_loader:
                model.eval()
                with torch.no_grad():
                    for inputs, targets in val_loader:
                        inputs, targets = inputs.to(self.device), targets.to(self.device)
                        outputs = model(inputs)

                        if output_dim == 1:
                            v_loss = criterion(outputs.squeeze(), targets.float())
                        else:
                            v_loss = criterion(outputs, targets)
                            _, predicted = outputs.max(1)
                            val_total += targets.size(0)
                            val_correct += predicted.eq(targets).sum().item()

                        val_loss += v_loss.item()

                val_loss /= len(val_loader)
                self._metrics.val_loss.append(val_loss)
                if output_dim > 1:
                    self._metrics.val_accuracy.append(100.0 * val_correct / val_total)

                # Early stopping
                if val_loss < self._metrics.best_val_loss:
                    self._metrics.best_val_loss = val_loss
                    self._metrics.best_epoch = epoch
                    patience_counter = 0
                    # Save best model
                    best_path = Path(self.config.checkpoint_dir) / "best_model.pt"
                    torch.save(model.state_dict(), best_path)
                else:
                    patience_counter += 1

                if patience_counter >= self.config.early_stopping_patience:
                    break

            # LR scheduling
            if self._scheduler:
                self._scheduler.step()
                current_lr = optimizer.param_groups[0]["lr"]
            else:
                current_lr = optimizer.param_groups[0]["lr"]

            self._metrics.learning_rates.append(current_lr)
            epoch_duration = time.time() - epoch_start
            self._metrics.epoch_durations.append(epoch_duration)

            # Emit progress
            progress = (epoch + 1) / self.config.epochs
            await self._emit_progress(progress, f"Epoch {epoch + 1}/{self.config.epochs} - loss: {train_loss:.4f}")

        best_path = Path(self.config.checkpoint_dir) / "best_model.pt"
        return {
            "status": "completed",
            "best_epoch": self._metrics.best_epoch,
            "best_val_loss": self._metrics.best_val_loss,
            "checkpoint_path": str(best_path),
            "total_parameters": self._metrics.total_parameters,
            "trainable_parameters": self._metrics.trainable_parameters,
            "device": str(self.device),
            "metrics": {
                "train_loss": self._metrics.train_loss,
                "val_loss": self._metrics.val_loss,
                "train_accuracy": self._metrics.train_accuracy,
                "val_accuracy": self._metrics.val_accuracy,
                "learning_rates": self._metrics.learning_rates,
                "epoch_durations": self._metrics.epoch_durations,
            },
        }

    async def evaluate(self, dataset: Dataset, output_dim: int = 1) -> dict[str, float]:
        """Evaluate model on a dataset."""
        if self._model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        self._model.eval()
        loader = DataLoader(dataset, batch_size=self.config.batch_size)
        criterion = nn.CrossEntropyLoss() if output_dim > 1 else nn.MSELoss()

        total_loss = 0.0
        correct = 0
        total = 0

        with torch.no_grad():
            for inputs, targets in loader:
                inputs, targets = inputs.to(self.device), targets.to(self.device)
                outputs = self._model(inputs)

                if output_dim == 1:
                    loss = criterion(outputs.squeeze(), targets.float())
                else:
                    loss = criterion(outputs, targets)
                    _, predicted = outputs.max(1)
                    total += targets.size(0)
                    correct += predicted.eq(targets).sum().item()

                total_loss += loss.item()

        avg_loss = total_loss / len(loader)
        accuracy = 100.0 * correct / total if output_dim > 1 else None

        return {
            "loss": avg_loss,
            "accuracy": accuracy,
            "num_samples": len(dataset),
        }

    async def predict(self, inputs: torch.Tensor) -> torch.Tensor:
        """Run inference on input tensor."""
        if self._model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        self._model.eval()
        with torch.no_grad():
            return self._model(inputs.to(self.device))

    async def _emit_progress(self, progress: float, message: str) -> None:
        """Emit progress event (to be hooked by executor)."""
        # This will be called by the parent executor
        pass

    def get_state(self) -> AgentState:
        """Get current agent state for serialization."""
        return {
            "node_type": self.node_type,
            "config": {
                "model_type": self.config.model_type,
                "hidden_dims": self.config.hidden_dims,
                "learning_rate": self.config.learning_rate,
                "batch_size": self.config.batch_size,
                "epochs": self.config.epochs,
            },
            "metrics": {
                "best_epoch": self._metrics.best_epoch,
                "best_val_loss": self._metrics.best_val_loss,
                "total_parameters": self._metrics.total_parameters,
            },
        }


def train_pytorch_model(
    train_data: list[tuple[list[float], list[float]]],
    val_data: list[tuple[list[float], list[float]]] | None = None,
    config: TrainingConfig | None = None,
    input_dim: int = 10,
    output_dim: int = 1,
) -> dict[str, Any]:
    """
    Synchronous wrapper for training a PyTorch model.

    Usage from code_gen node:
        result = train_pytorch_model(train_data, val_data, config)
    """
    import numpy as np

    class NumpyDataset(Dataset):
        def __init__(self, data: list[tuple[list[float], list[float]]]):
            self.data = data

        def __len__(self) -> int:
            return len(self.data)

        def __getitem__(self, idx: int):
            x, y = self.data[idx]
            return torch.FloatTensor(x), torch.FloatTensor(y)

    cfg = config or TrainingConfig()
    node = PyTorchModelNode(cfg)

    train_dataset = NumpyDataset(train_data)
    val_dataset = NumpyDataset(val_data) if val_data else None

    # Run in event loop
    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(node.train(train_dataset, val_dataset, input_dim, output_dim))
    finally:
        loop.close()

    return result
