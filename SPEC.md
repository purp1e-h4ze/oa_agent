🧠 Agentic Onboarder — Technical Specification (v1)

graph TD
  A[Merchant] -->|POST /audiences| B[OA API]
  B --> C[AWS Batch Job]
  C --> D[Chargebee APIs]
  C --> E[Model Engine]
  D --> F[Feature Extraction]
  F --> G[ML Inference]
  G --> H[Clustering & Audience Generation]
  H --> I[S3 - Results JSON]
  E -->|Model Stored in S3| I
  I -->|Results Returned| A

1. Overview

The Agentic Onboarder (OA) is an AI-driven service designed to automate merchant onboarding and accelerate value realization for businesses using the Chargebee billing ecosystem. It analyzes merchant subscription data, extracts behavioral patterns, and automatically generates audience recommendations — groups of subscribers that merchants can target for specific business intents.

In v1, OA supports a single use case:

Intent: Convert Free Trial subscribers to Paid Subscriptions

The long-term vision is to extend this system to other intents such as retention, upsell, and reactivation.

⸻

2. Objectives
	•	Reduce onboarding friction for new merchants by automating audience setup.
	•	Generate actionable subscriber segmentation using predictive modeling.
	•	Enable self-learning over time via real-world feedback (conversion outcomes).
	•	Integrate seamlessly with Chargebee’s API and merchant data pipelines.

⸻

3. System Architecture

Merchant
   │
   ├──> OA API (/audiences) ───────┐
   │                               │
   │                            AWS Batch Job
   │                               │
   │       ┌───────────────────────┴───────────────────────┐
   │       │                                               │
   │  Chargebee APIs                               Synthetic/Trained Model
   │       │                                               │
   │       └──────> Feature Extraction → ML Inference → Clustering
   │                                                       │
   │                                            JSON Output (S3)
   │                                                       │
   └──────────────────────────────────────────────<────────┘


⸻

4. Inputs Required from the Merchant

Input	Description	Example
site_name	Chargebee site name used to fetch data	acme-test
api_key	Chargebee API key (scoped for read access)	test_xxxxxx
intent	Business objective	free_to_paid
website_url	Merchant’s site URL (optional, used for pricing context)	https://acme.com


⸻

5. Model Details

5.1 Algorithm
	•	Type: Logistic Regression
	•	Purpose: Predicts the probability of a subscriber converting from free → paid.
	•	Why Logistic Regression?
	•	Interpretable and fast.
	•	Low training cost, ideal for bootstrapping.
	•	Well-suited for binary classification (converted / not converted).

5.2 Inputs (Features)

Feature	Description	Derived From
trial_days_remaining	Remaining days in free trial	Subscription
has_payment_method	Whether payment method is stored	Customer
usage_last_7d	Count of usage events in last 7 days	Usage Events
usage_growth_7d_vs_prev7d	Growth in usage vs previous 7 days	Usage Events
invoices_failed_90d	Failed invoices in 90 days	Invoices
has_order_fulfilled	Fulfillment status	Orders
coupon_redeemed_before	Whether coupon used previously	Coupons
promotional_credits_balance	Credits available for user	Promotional Credits
mrr_plan_price	Price of current plan	Subscription
country, currency	Geographic features	Customer


⸻

6. Synthetic Data Generation

To bootstrap the model before real data is available:
	1.	Synthetic Dataset Size: 50,000 records.
	2.	Generation Strategy:
	•	Start with uniformly distributed subscriber attributes (e.g., plan price, usage).
	•	Use correlated sampling (e.g., higher usage → higher conversion).
	•	Add Gaussian noise to simulate real-world variability.
	3.	Tools Used: numpy, scikit-learn, and pandas.
	4.	Output: CSV file or in-memory DataFrame used for training logistic regression.

This synthetic data allows OA to produce meaningful recommendations even for the first merchants.

⸻

7. Model Training & Retraining

7.1 Training Flow (Initial)
	1.	Generate or import training data.
	2.	Train logistic regression using scikit-learn.
	3.	Evaluate (ROC-AUC, Precision, Recall).
	4.	Store the serialized model (joblib) in S3:

s3://oa-models/free_to_paid_model_v1.joblib



7.2 Retraining (Feedback Loop)

Once merchants start using OA:
	1.	Actual conversion outcomes are logged (subscriber accepted/ignored offer).
	2.	These outcomes are stored in a training dataset bucket:
s3://oa-training-data/{site}/free_to_paid/conversions.csv
	3.	A retraining job (AWS Batch or SageMaker) periodically:
	•	Merges new labeled data.
	•	Re-trains and evaluates model.
	•	Version-tags the updated model (v1.1, v1.2).
	4.	Metadata (version, metrics) stored in DynamoDB or S3 manifest.

⸻

8. Feature Extraction Workflow
	1.	Fetch data via Chargebee APIs:
	•	/subscriptions
	•	/customers
	•	/invoices
	•	/transactions
	•	/usage_events
	•	/coupons
	•	/promotional_credits
	•	/orders
	2.	Parallelize API calls via ThreadPoolExecutor.
	3.	Aggregate per-subscriber data into a flat feature table (Pandas DataFrame).
	4.	Fill missing values and normalize numeric fields.
	5.	Pass feature set to the ML scoring layer.

⸻

9. ML Inference & Clustering

9.1 Scoring

Each subscriber gets a p_convert (probability of conversion):

df['p_convert'] = model.predict_proba(df)[:, 1]

9.2 Clustering
	•	Decision Tree Classifier groups subscribers into 3–5 clusters.
	•	Each cluster is translated into an audience expression, e.g.:

hasPaymentMethod == true && trialDaysRemaining < 3 && mrrPlanPrice > 20



9.3 Output Schema

{
  "intent": "free_to_paid",
  "generated_at": "2025-10-06T19:00Z",
  "audiences": [
    {
      "spel_expression": "hasPaymentMethod == true && trialDaysRemaining < 3",
      "audience_size": 0.15,
      "avg_conversion_probability": 0.78,
      "confidence": 0.82
    }
  ]
}


⸻

10. Tech Stack

Layer	Technology	Purpose
Language	Python 3.11	Core implementation
Data Processing	Pandas, NumPy	Feature extraction
Modeling	scikit-learn	Logistic regression + clustering
Storage	AWS S3	Models, job results
Compute	AWS Batch	Async job execution
Logging	Python Logging + CloudWatch	Structured logs
Integration	Requests	Chargebee API calls
Configuration	Pydantic	Settings management


⸻

11. Deployment Strategy

Component	Service	Notes
Application	Dockerized Python app	Packaged and deployed to ECR
Execution	AWS Batch Job	Triggered asynchronously via OA API
Storage	S3	Store models and output JSON
Monitoring	CloudWatch	Log aggregation and alerting
Versioning	GitHub + CI/CD	Automated build and deploy pipeline

Deployment flow:
	1.	Code push → GitHub Actions triggers image build.
	2.	Image pushed to AWS ECR.
	3.	AWS Batch job definition points to the latest image.
	4.	API Gateway → Lambda triggers Batch job asynchronously.

⸻

12. REST Endpoints

1️⃣ /audiences

Purpose: Generate audience recommendations for a merchant.
Method: POST

Request:

{
  "site_name": "acme-test",
  "api_key": "test_xxxxx",
  "intent": "free_to_paid",
  "website_url": "https://acme.com"
}

Response (async trigger):

{
  "job_id": "oa-20251006-abc123",
  "status": "processing",
  "result_s3_path": "s3://oa-results/acme-test/free_to_paid/audiences.json"
}


⸻

2️⃣ /offers (Future version)

Purpose: Suggest promotional offers for each audience.
Status: Placeholder, not part of v1 MVP.

⸻

13. Security & Privacy
	•	All Chargebee API requests use HTTPS and API key-based auth.
	•	Merchant API keys are ephemeral (not stored permanently).
	•	No personally identifiable subscriber data is persisted.
	•	Results stored under merchant-specific S3 prefixes.

⸻

14. Future Enhancements

Milestone	Description
Offer Recommendations	Extend /offers endpoint to suggest coupon or credit strategies based on audience behavior.
Intent Expansion	Add new intents (e.g., Retain Cancelling Subscribers, Upsell to Premium).
LLM-Driven Insights	Use a language model to translate ML outputs into human-readable marketing insights.
Feature Store Integration	Persist enriched subscriber data into DynamoDB/Redis for real-time reusability.
Self-Serve UI	Build a dashboard to trigger jobs, view audiences, and download outputs.


⸻

15. Summary

The Agentic Onboarder v1 provides an autonomous, data-driven onboarding system for Chargebee merchants, delivering immediate insights on subscriber segmentation for conversion optimization. It combines robust data ingestion, interpretable modeling, and scalable AWS deployment to minimize manual setup time and accelerate time-to-value.