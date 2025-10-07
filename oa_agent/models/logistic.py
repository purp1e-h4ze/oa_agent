import boto3, joblib
from io import BytesIO
from oa_agent.config.settings import get_settings

def score(df):
    s = get_settings()
    s3 = boto3.client("s3")
    buf = BytesIO()
    key = f"{s.MODEL_S3_PREFIX}/free_to_paid_model.joblib"
    s3.download_fileobj(s.S3_BUCKET, key, buf)
    buf.seek(0)
    model = joblib.load(buf)
    df["p_convert"] = model.predict_proba(df)[:, 1]
    return df