"""
ResearchCode Nexus — Storage Service

S3-compatible storage for artifacts with DVC integration.
"""

from __future__ import annotations

from typing import Any

import s3fs

from app.core.config import settings


class StorageService:
    """Manages artifact storage in S3/MinIO with DVC versioning."""

    def __init__(self) -> None:
        self.bucket = settings.s3_bucket
        self.fs: s3fs.S3FileSystem | None = None

        if settings.s3_endpoint:
            self.fs = s3fs.S3FileSystem(
                key=settings.s3_access_key,
                secret=settings.s3_secret_key,
                endpoint_url=settings.s3_endpoint,
                region=settings.s3_region,
            )
        elif settings.dvc_remote_url:
            # Use DVC remote (local/S3 path)
            self.fs = s3fs.S3FileSystem(
                key=settings.s3_access_key or "minioadmin",
                secret=settings.s3_secret_key or "minioadmin",
                client_kwargs={"endpoint_url": "http://localhost:9000"},
            )

    async def upload_file(self, artifact_id: str, file_path: str) -> str:
        """Upload a file to S3 and return the URL."""
        if self.fs is None:
            return file_path  # Return local path if no S3

        remote_path = f"{self.bucket}/artifacts/{artifact_id}/{file_path.split('/')[-1]}"
        self.fs.put_file(file_path, remote_path)
        return remote_path

    async def download_file(self, remote_path: str, local_path: str) -> None:
        """Download a file from S3 to local path."""
        if self.fs:
            self.fs.get_file(remote_path, local_path)

    async def get_presigned_url(
        self,
        remote_path: str,
        expires_in_seconds: int = 3600,
    ) -> str:
        """Generate a pre-signed URL for temporary download access."""
        if self.fs is None:
            return remote_path

        return self.fs.url(remote_path, expires=expires_in_seconds)

    async def delete_file(self, remote_path: str) -> None:
        """Delete a file from S3."""
        if self.fs:
            self.fs.rm(remote_path)

    async def list_artifacts(self, prefix: str = "") -> list[str]:
        """List all artifacts under a prefix."""
        if self.fs is None:
            return []

        full_prefix = f"{self.bucket}/artifacts/{prefix}"
        try:
            return self.fs.ls(full_prefix)
        except Exception:
            return []


__all__ = ["StorageService"]
