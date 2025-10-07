from pydantic import BaseSettings

class Settings(BaseSettings):
    CHARGEBEE_API_KEY: str
    S3_BUCKET: str = "oa-results"
    SAMPLE_LIMIT: int = 2000
    REGION_NAME: str = "us-west-2"
    MODEL_S3_PREFIX: str = "models"

def get_settings():
    return Settings()