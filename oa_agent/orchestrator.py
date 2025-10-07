from oa_agent.config.settings import get_settings
from oa_agent.data_sources.chargebee_client import fetch_sample_data
from oa_agent.features.feature_builder import build_features
from oa_agent.models import get_model
from oa_agent.clustering.audience_clusterer import generate_audiences
from oa_agent.storage.s3_utils import upload_json
from oa_agent.utils.logging_utils import setup_logger

def run_job(site_name: str, intent: str):
    logger = setup_logger()
    settings = get_settings()
    logger.info(f"🚀 Starting OA job for site={site_name}, intent={intent}")

    # 1️⃣ Fetch data
    raw_data = fetch_sample_data(site_name, limit=settings.SAMPLE_LIMIT)

    # 2️⃣ Feature extraction
    features_df = build_features(raw_data)

    # 3️⃣ Run ML model
    model_module = get_model(intent)
    scored_df = model_module.score(features_df)

    # 4️⃣ Clustering / Audience Generation
    audiences = generate_audiences(scored_df)

    # 5️⃣ Upload result to S3
    key = f"results/{site_name}/{intent}/audiences.json"
    upload_json(audiences, settings.S3_BUCKET, key)

    logger.info(f"✅ Job completed. Results uploaded to s3://{settings.S3_BUCKET}/{key}")