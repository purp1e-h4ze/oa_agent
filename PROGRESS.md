📘 Onboarding Agent (OA) — Project Progress Report

🧠 Overview

The Onboarding Agent (OA) is a Python-based intelligent service that automates the process of audience and offer recommendations for merchants using the Chargebee subscription ecosystem. Its primary goal is to simplify onboarding and setup for new merchants by automatically generating targeted audiences (groups of subscribers) based on intent — for example, converting free trials to paid subscriptions.

The agent operates asynchronously via AWS Batch and outputs audience recommendations to S3 in JSON format. The ML model and orchestration are fully abstracted from the merchant’s perspective.

⸻

✅ Phase 1 — Completed Work

1. Business Context & Use Case Definition
	•	Defined the merchant onboarding workflow and its pain points.
	•	Established the MVP use case: “Free-to-Paid Conversion”.
	•	Clarified OA’s responsibility:
	•	Fetch up to 10k subscriptions using the Chargebee API.
	•	Enrich the data into ML-ready features.
	•	Execute a logistic regression model to predict conversion likelihood.
	•	Cluster subscribers and produce audience expressions (SpEL syntax).

⸻

2. ML Model Design and Training
	•	Developed a synthetic data generator to simulate 50k realistic subscription records.
	•	Designed and trained a logistic regression model to predict conversion probability.
	•	Introduced Gaussian noise to make the training set realistic.
	•	Evaluated model performance:
	•	ROC-AUC: ~0.70
	•	Precision: ~0.65
	•	Top Features: payment method presence, plan price, trial days remaining, invoice failures.
	•	Created a repeatable training script (train_model.py) that outputs evaluation metrics and coefficients.

⸻

3. Python Application Architecture
	•	Established a modular and scalable structure:

oa_agent/
├── config/           → Environment and settings management
├── data_sources/     → Chargebee API integrations
├── features/         → Feature engineering pipeline
├── models/           → Model loading and scoring logic
├── clustering/       → Decision tree–based audience generation
├── storage/          → S3 utilities for input/output
├── utils/            → Logging and helper functions
├── orchestrator.py   → Orchestration logic for end-to-end job
└── main.py           → Entry point for AWS Batch


	•	Integrated JSON-based structured logging via logging_utils.py.
	•	Included Dockerfile, requirements.txt, and setup.py for easy packaging and deployment.

⸻

4. Data Integration with Chargebee

Implemented a parallelized data collection layer (data_sources/chargebee_client.py) that interacts with key Chargebee APIs:

Data Type	Endpoint	Purpose
Subscriptions	/subscriptions	Base entity for feature generation
Customers	/customers	Payment method and location data
Invoices	/invoices	Billing and payment failure history
Transactions	/transactions	Payment success/failure tracking
Usage Events	/usage_events	Subscriber engagement and activity
Coupons	/coupons	Promotion and discount tracking
Promotional Credits	/promotional_credits	Balance and offer history
Orders	/orders	Fulfillment / onboarding completion

Each API’s results are aggregated into a unified structure consumed by the feature builder.

⸻

5. Feature Engineering Layer

The feature builder currently computes key attributes such as:
	•	trial_days_remaining
	•	has_payment_method
	•	invoices_failed_90d
	•	has_order_fulfilled
	•	mrr_plan_price
	•	usage_last_7d
	•	promotional_credits_balance

These serve as the foundation for conversion probability scoring.

⸻

6. Infrastructure and Execution
	•	Designed OA as a standalone async job that runs in AWS Batch.
	•	Job takes two parameters: site_name (Chargebee site) and intent (use case).
	•	On completion, results are written to S3 under:

s3://oa-results/{site_name}/{intent}/audiences.json



⸻

🚧 Phase 2 — Remaining Work

1. Advanced Feature Engineering

Enhance the feature_builder to compute higher-order features:
	•	usage_growth_rate_7d_vs_prev7d
	•	avg_invoice_value
	•	days_since_last_payment_success
	•	coupon_redemption_rate
	•	credits_redeemed_ratio

Add support for time-based aggregation windows (7d, 30d, 90d) to capture temporal behaviors.

⸻

2. Model Management and Deployment
	•	Store trained logistic model (.joblib) in S3.
	•	Integrate with AWS SageMaker or local inference using Batch.
	•	Create model versioning mechanism (e.g., models/free_to_paid/v1.0/).
	•	Implement periodic retraining (monthly or quarterly) using new merchant data.

⸻

3. Audience Generation and Clustering
	•	Expand decision tree segmentation to generate multiple audience clusters.
	•	Translate cluster paths into SpEL-like expressions such as:

hasPaymentMethod == true && trialDaysRemaining < 3 && mrrPlanPrice > 20


	•	Calculate and attach metadata per audience:
	•	audience_size
	•	avg_conversion_probability
	•	confidence_score

⸻

4. JSON Output Schema

Define a consistent schema for all OA results:

{
  "intent": "free_to_paid",
  "generated_at": "2025-10-05T19:00Z",
  "audiences": [
    {
      "spel_expression": "hasPaymentMethod == true && trialDaysRemaining < 3",
      "audience_size": 0.15,
      "avg_conversion_probability": 0.78,
      "confidence": 0.82
    }
  ]
}

Ensure the same schema applies across all intents.

⸻

5. Testing and QA
	•	Implement unit tests for all modules (pytest).
	•	Mock API responses for Chargebee endpoints.
	•	Validate data joins, feature generation, and clustering correctness.
	•	Conduct load tests for 10k-subscriber scenarios.

⸻

6. Infrastructure Integration
	•	Set up AWS Batch job definition, IAM roles, and environment variables.
	•	Configure CloudWatch for logs and alerts.
	•	Automate deployment through CI/CD (e.g., GitHub Actions or CodePipeline).

⸻

🚀 Future Roadmap

Milestone	Description
Offer Recommendations	Extend /offers endpoint to suggest coupon or credit strategies based on audience behavior.
Intent Expansion	Add new intents (e.g., Retain Cancelling Subscribers, Upsell to Premium).
LLM-Driven Insights	Use a language model to translate ML outputs into human-readable marketing insights.
Feature Store Integration	Persist enriched subscriber data into DynamoDB/Redis for real-time reusability.
Self-Serve UI	Build a dashboard to trigger jobs, view audiences, and download outputs.


⸻

🧩 Summary

You have successfully built the foundation of a data-driven AI onboarding agent capable of integrating with Chargebee, generating ML-ready features, and producing actionable audience recommendations. The next phase focuses on deepening the intelligence, automating retraining, and enabling multi-intent scalability.

Once completed, the OA will dramatically reduce merchant onboarding time while improving the relevance and ROI of marketing and retention campaigns.