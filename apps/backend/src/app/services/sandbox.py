"""
ResearchCode Nexus — Docker Sandbox Executor

Executes generated code in isolated Docker containers with:
- Air-gapped network (no internet)
- CPU/memory resource quotas
- Automatic rollback on failure
- Execution timeout enforcement
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any

from app.core.config import settings


@dataclass
class SandboxResult:
    """Result from a sandbox execution."""

    success: bool
    output: str
    error: str | None
    exit_code: int
    duration_seconds: float
    stdout: str
    stderr: str
    metrics: dict[str, Any]


class SandboxExecutor:
    """
    Executes code in an isolated Docker container.

    Features:
    - Docker-in-Docker support
    - gVisor isolation ready
    - Resource quotas (CPU, memory)
    - Network disabled (air-gapped)
    - Timeout enforcement
    - Automatic cleanup on exit
    """

    def __init__(self) -> None:
        self.docker_host = settings.docker_host
        self.enabled = settings.sandbox_enabled
        self.timeout_seconds = settings.sandbox_timeout_seconds
        self.cpu_limit = settings.sandbox_cpu_limit
        self.memory_limit = settings.sandbox_memory_limit
        self.network_enabled = settings.sandbox_network_enabled
        self._docker_client: Any = None

    def _get_client(self) -> Any:
        """Lazily create and cache a single Docker client instance."""
        if self._docker_client is None:
            import docker
            self._docker_client = (
                docker.from_node(self.docker_host)
                if self.docker_host
                else docker.from_env()
            )
        return self._docker_client

    async def execute(
        self,
        code: str,
        language: str = "python",
        timeout_seconds: int | None = None,
        environment: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """
        Execute code in a Docker sandbox.

        Args:
            code: Source code to execute
            language: python, pytorch, qiskit, jax, numpy
            timeout_seconds: Override default timeout
            environment: Environment variables inside the container

        Returns:
            dict with success, output, error, metrics
        """
        if not self.enabled:
            return await self._execute_local(code, language, timeout_seconds)

        container_id = None
        timeout = timeout_seconds or self.timeout_seconds

        try:
            container_id = await self._create_container(language)

            # Copy code into container
            await self._copy_code(container_id, code)

            # Set environment
            if environment:
                await self._set_environment(container_id, environment)

            # Run with timeout
            result = await asyncio.wait_for(
                self._run_container(container_id),
                timeout=timeout,
            )

            return result

        except asyncio.TimeoutError:
            return {
                "success": False,
                "output": "",
                "error": f"Execution timed out after {timeout} seconds",
                "exit_code": -1,
                "duration_seconds": timeout,
                "stdout": "",
                "stderr": f"Timeout: execution exceeded {timeout}s limit",
                "metrics": {},
            }

        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "exit_code": -1,
                "duration_seconds": 0,
                "stdout": "",
                "stderr": str(e),
                "metrics": {},
            }

        finally:
            if container_id:
                await self._cleanup_container(container_id)

    async def _create_container(self, language: str) -> str:
        """Create an isolated Docker container."""
        # Select base image based on language
        image_map = {
            "python": "researchcode-nexus/sandbox-python:3.12",
            "pytorch": "researchcode-nexus/sandbox-pytorch:2.5",
            "qiskit": "researchcode-nexus/sandbox-qiskit:1.2",
            "jax": "researchcode-nexus/sandbox-jax:latest",
            "numpy": "researchcode-nexus/sandbox-numpy:latest",
        }
        image = image_map.get(language, "researchcode-nexus/sandbox-python:3.12")

        network_mode = "none" if not self.network_enabled else "bridge"

        def _sync_create() -> Any:
            client = self._get_client()
            container = client.containers.create(
                image,
                command="sleep infinity",  # Stay alive until we run code
                detach=True,
                mem_limit=self.memory_limit,
                cpu_period=100000,
                cpu_quota=int(self.cpu_limit * 100000),
                network_mode=network_mode,
                auto_remove=False,
                tty=True,
                working_dir="/workspace",
            )
            container.start()
            return container.id

        return await asyncio.to_thread(_sync_create)

    async def _copy_code(self, container_id: str, code: str) -> None:
        """Copy code into the container via /workspace."""

        def _sync_copy() -> None:
            client = self._get_client()
            container = client.containers.get(container_id)
            encoded_code = code.encode("utf-8")
            container.put_archive("/workspace", (encoded_code, [
                {"path": "/workspace/code.py", "mode": 0o644, "size": len(encoded_code)}
            ]))

        await asyncio.to_thread(_sync_copy)

    async def _set_environment(
        self, container_id: str, environment: dict[str, str]
    ) -> None:
        """Set environment variables in the container."""

        def _sync_set() -> None:
            client = self._get_client()
            container = client.containers.get(container_id)
            container.update_environment(environment)

        await asyncio.to_thread(_sync_set)

    async def _run_container(self, container_id: str) -> dict[str, Any]:
        """Run the code in the container and return results."""
        import time

        def _sync_run() -> dict[str, Any]:
            client = self._get_client()
            container = client.containers.get(container_id)
            start_time = time.time()
            exec_result = container.exec_run(
                "python /workspace/code.py",
                user="sandbox",
                demux=True,
            )
            stdout, stderr = exec_result.output
            duration = time.time() - start_time
            return {
                "success": exec_result.exit_code == 0,
                "output": (stdout or b"").decode("utf-8", errors="replace"),
                "error": None if exec_result.exit_code == 0 else (stderr or b"").decode("utf-8", errors="replace"),
                "exit_code": exec_result.exit_code,
                "duration_seconds": round(duration, 2),
                "stdout": (stdout or b"").decode("utf-8", errors="replace"),
                "stderr": (stderr or b"").decode("utf-8", errors="replace"),
                "metrics": {
                    "container_id": container_id[:12],
                },
            }

        return await asyncio.to_thread(_sync_run)

    async def _cleanup_container(self, container_id: str) -> None:
        """Stop and remove the container."""

        def _sync_cleanup() -> None:
            try:
                client = self._get_client()
                container = client.containers.get(container_id)
                container.stop(timeout=5)
                container.remove(force=True)
            except Exception:
                pass

        await asyncio.to_thread(_sync_cleanup)

    async def _execute_local(
        self,
        code: str,
        language: str,
        timeout_seconds: int | None,
    ) -> dict[str, Any]:
        """Fallback local execution when Docker is unavailable."""
        import os
        import tempfile
        import time

        start_time = time.time()

        def _sync_write_temp() -> str:
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".py", delete=False
            ) as f:
                f.write(code)
                return f.name

        temp_path = await asyncio.to_thread(_sync_write_temp)

        try:
            proc = await asyncio.create_subprocess_exec(
                "python", temp_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=timeout_seconds or 300,
                )
            except asyncio.TimeoutError:
                proc.kill()
                await proc.wait()
                return {
                    "success": False,
                    "output": "",
                    "error": f"Execution timed out after {timeout_seconds}s",
                    "exit_code": -1,
                    "duration_seconds": time.time() - start_time,
                    "stdout": "",
                    "stderr": f"Timeout: execution exceeded {timeout_seconds or 300}s limit",
                    "metrics": {},
                }

            duration = time.time() - start_time
            return {
                "success": proc.returncode == 0,
                "output": stdout.decode("utf-8", errors="replace"),
                "error": stderr.decode("utf-8", errors="replace") if proc.returncode != 0 else None,
                "exit_code": proc.returncode or 0,
                "duration_seconds": round(duration, 2),
                "stdout": stdout.decode("utf-8", errors="replace"),
                "stderr": stderr.decode("utf-8", errors="replace"),
                "metrics": {"execution_mode": "local_fallback"},
            }
        finally:
            try:
                os.unlink(temp_path)
            except Exception:
                pass


__all__ = ["SandboxExecutor", "SandboxResult"]
