from setuptools import setup, find_packages

setup(
    name="oa-agent",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "pandas",
        "scikit-learn",
        "boto3",
        "requests",
        "pydantic",
        "joblib",
    ],
)