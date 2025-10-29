import os
# s3_utils.py
import boto3
from botocore.exceptions import ClientError

# BUCKET = "ai-forwarder-bucket"
# REGION = "eu-north-1"
# KEY = "uploads/file.pdf"  # your object key

s3_client = boto3.client("s3", region_name="eu-north-1")

def generate_presigned_get_url(key: str, expires_in: int = 600) -> str:
    """
    Generate a temporary URL to download a file from S3.

    Args:
        key (str): Object key (path within the bucket)
        expires_in (int): URL validity period in seconds (default: 600)

    Returns:
        str: A presigned URL string
    """
    try:
        url = s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": "ai-forwarder-bucket", "Key": key},
            ExpiresIn=expires_in
        )
        return url
    except ClientError as e:
        print(f"Failed to generate presigned URL for {key}: {e}")
        return None
