import os
import uuid
from typing import Optional

import boto3
from botocore.client import Config
from firebase_admin import storage as fb_storage
from google.cloud import storage as gcs_storage
import json

from . import config


def _build_local_url(filename: str) -> str:
    base = config.IMAGE_PUBLIC_BASE_URL.rstrip("/")
    path = f"/uploads/{filename}"
    return f"{base}{path}" if base else path


def save_image(user_id: str, image_bytes: bytes) -> Optional[str]:
    mode = config.IMAGE_STORAGE_MODE
    if mode == "none":
        return None

    file_name = f"{user_id}/{uuid.uuid4().hex}.jpg"

    if mode == "local":
        try:
            os.makedirs(config.IMAGE_LOCAL_DIR, exist_ok=True)
            abs_path = os.path.join(config.IMAGE_LOCAL_DIR, file_name)
            os.makedirs(os.path.dirname(abs_path), exist_ok=True)
            with open(abs_path, "wb") as f:
                f.write(image_bytes)
            return _build_local_url(file_name)
        except Exception as e:
            print(f"Failed to save image locally: {e}")
            return None

    if mode == "gcs":
        try:
            bucket = fb_storage.bucket()
            blob = bucket.blob(file_name)
            blob.upload_from_string(image_bytes, content_type="image/jpeg")
            blob.make_public()
            return blob.public_url
        except Exception as e:
            print(f"Failed to save image to GCS: {e}")
            return None

    if mode == "gcs_bucket":
        try:
            if not config.GCS_BUCKET:
                print("GCS_BUCKET not set, skip upload.")
                return None

            client = None
            if config.GCS_CREDENTIALS_JSON:
                try:
                    cred_dict = json.loads(config.GCS_CREDENTIALS_JSON)
                    client = gcs_storage.Client.from_service_account_info(cred_dict)
                except Exception as e:
                    print(f"Invalid GCS_CREDENTIALS_JSON: {e}")
                    return None
            else:
                client = gcs_storage.Client()

            bucket = client.bucket(config.GCS_BUCKET)
            blob = bucket.blob(file_name)
            blob.upload_from_string(image_bytes, content_type="image/jpeg")
            blob.make_public()
            return blob.public_url
        except Exception as e:
            print(f"Failed to save image to GCS bucket: {e}")
            return None

    if mode in ("s3", "r2"):
        try:
            if not config.S3_BUCKET:
                print("S3_BUCKET not set, skip upload.")
                return None
            session = boto3.session.Session()
            client = session.client(
                "s3",
                region_name=config.S3_REGION,
                aws_access_key_id=config.S3_ACCESS_KEY,
                aws_secret_access_key=config.S3_SECRET_KEY,
                endpoint_url=config.S3_ENDPOINT_URL,
                config=Config(signature_version="s3v4"),
            )
            client.put_object(
                Bucket=config.S3_BUCKET,
                Key=file_name,
                Body=image_bytes,
                ContentType="image/jpeg",
                ACL="public-read",
            )
            endpoint = (config.S3_ENDPOINT_URL or client.meta.endpoint_url).rstrip("/")
            return f"{endpoint}/{config.S3_BUCKET}/{file_name}"
        except Exception as e:
            print(f"Failed to save image to S3/R2: {e}")
            return None

    return None
