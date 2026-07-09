"""S3/MinIO storage abstraction."""

import io
import uuid
from typing import BinaryIO

import boto3
from botocore.config import Config

from app.config import settings


def get_storage_client():
    """Return a boto3 S3 client configured for MinIO or S3."""
    return boto3.client(
        "s3",
        endpoint_url=settings.STORAGE_ENDPOINT,
        aws_access_key_id=settings.STORAGE_ACCESS_KEY,
        aws_secret_access_key=settings.STORAGE_SECRET_KEY,
        region_name=settings.STORAGE_REGION,
        config=Config(signature_version="s3v4"),
    )


async def upload_file(file_data: bytes, filename: str, content_type: str) -> str:
    """Upload a file to storage. Returns the object key."""
    key = f"{uuid.uuid4().hex}/{filename}"
    client = get_storage_client()
    try:
        client.head_bucket(Bucket=settings.STORAGE_BUCKET)
    except Exception:
        client.create_bucket(Bucket=settings.STORAGE_BUCKET)
    client.put_object(
        Bucket=settings.STORAGE_BUCKET,
        Key=key,
        Body=file_data,
        ContentType=content_type,
    )
    return key


def get_presigned_url(key: str, expires_in: int = 900) -> str:
    """Generate a presigned URL for temporary access to a stored file."""
    client = get_storage_client()
    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.STORAGE_BUCKET, "Key": key},
        ExpiresIn=expires_in,
    )


def delete_file(key: str) -> None:
    """Delete a file from storage."""
    client = get_storage_client()
    client.delete_object(Bucket=settings.STORAGE_BUCKET, Key=key)