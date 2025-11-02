from . import agent

import boto3
import json
import os
from botocore.exceptions import ClientError
from google.cloud import secretmanager


def get_aws_secret():
    secret_name = "prod/googleai"
    # use AWS_REGION env var when available
    region_name = os.environ.get("AWS_REGION", "us-east-1")

    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    try:
        get_secret_value_response = client.get_secret_value(SecretId=secret_name)
    except ClientError as e:
        raise e

    secret = get_secret_value_response['SecretString']
    keys = json.loads(secret)
    os.environ["GOOGLE_API_KEY"] = keys.get("GOOGLE_API_KEY")


def access_secret_version(project_id, secret_id, version_id="latest"):
    """
    Access a secret version from Google Cloud Secret Manager.

    Args:
        project_id: GCP project ID
        secret_id: ID of the secret (e.g., "GOOGLE_API_KEY")
        version_id: Version of the secret (default: "latest")

    Returns:
        The secret value as a string
    """
    # Create the Secret Manager client
    client = secretmanager.SecretManagerServiceClient()

    # Build the resource name of the secret version
    name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"

    # Access the secret version
    response = client.access_secret_version(request={"name": name})

    # Return the decoded secret payload
    return response.payload.data.decode("UTF-8")


# Only activate the get_secret call if AWS_REGION is present in the environment
if os.environ.get("AWS_REGION"):
    get_aws_secret()

# Only activate the Google Secret Manager call if GOOGLE_PROJECT_ID is present in the environment
if os.environ.get("GOOGLE_PROJECT_ID"):
    # Replace with your GCP project ID
    PROJECT_ID = os.environ.get("GOOGLE_PROJECT_ID")
    SECRET_NAME = "GOOGLE_API_KEY"

    try:
        os.environ["GOOGLE_API_KEY"] = access_secret_version(PROJECT_ID, SECRET_NAME)
    except Exception as e:
        print(f"Error retrieving secret: {e}")