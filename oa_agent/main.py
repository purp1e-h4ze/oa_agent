import argparse
from oa_agent.orchestrator import run_job

def main():
    parser = argparse.ArgumentParser(description="Onboarding Agent Job Runner")
    parser.add_argument("--site_name", required=True, help="Chargebee site name")
    parser.add_argument("--intent", required=True, help="Intent, e.g. free_to_paid")
    args = parser.parse_args()

    run_job(site_name=args.site_name, intent=args.intent)

if __name__ == "__main__":
    main()