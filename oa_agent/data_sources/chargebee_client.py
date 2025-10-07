# oa_agent/data_sources/chargebee_client.py
import requests
import os
from concurrent.futures import ThreadPoolExecutor

API_KEY = os.getenv("CHARGEBEE_API_KEY")

def _fetch(url, params=None):
    resp = requests.get(url, auth=(API_KEY, ""), params=params)
    resp.raise_for_status()
    return resp.json()

def fetch_subscriptions(site: str, limit: int = 2000):
    base_url = f"https://{site}.chargebee.com/api/v2/subscriptions"
    results, offset = [], None

    while len(results) < limit:
        params = {"limit": min(100, limit - len(results))}
        if offset:
            params["offset"] = offset
        data = _fetch(base_url, params)
        results.extend(data.get("list", []))
        offset = data.get("next_offset")
        if not offset:
            break
    return results


def fetch_customers(site: str, customer_ids):
    base_url = f"https://{site}.chargebee.com/api/v2/customers"
    results = []
    for cid in customer_ids:
        url = f"{base_url}/{cid}"
        try:
            data = _fetch(url)
            results.append(data["customer"])
        except Exception as e:
            print(f"⚠️ Failed to fetch customer {cid}: {e}")
    return results


def fetch_invoices(site: str, subscription_ids):
    base_url = f"https://{site}.chargebee.com/api/v2/invoices"
    results = []
    for sid in subscription_ids:
        params = {"subscription_id[is]": sid, "limit": 10}
        try:
            data = _fetch(base_url, params)
            results.extend(data.get("list", []))
        except Exception as e:
            print(f"⚠️ Failed to fetch invoices for {sid}: {e}")
    return results


def fetch_transactions(site: str, subscription_ids):
    base_url = f"https://{site}.chargebee.com/api/v2/transactions"
    results = []
    for sid in subscription_ids:
        params = {"subscription_id[is]": sid, "limit": 10}
        try:
            data = _fetch(base_url, params)
            results.extend(data.get("list", []))
        except Exception as e:
            print(f"⚠️ Failed to fetch transactions for {sid}: {e}")
    return results


def fetch_usage_events(site: str, subscription_ids):
    base_url = f"https://{site}.chargebee.com/api/v2/usage"
    results = []
    for sid in subscription_ids:
        params = {"subscription_id[is]": sid, "limit": 10}
        try:
            data = _fetch(base_url, params)
            results.extend(data.get("list", []))
        except Exception as e:
            print(f"⚠️ Failed to fetch usage for {sid}: {e}")
    return results


def fetch_coupons(site: str):
    base_url = f"https://{site}.chargebee.com/api/v2/coupons"
    return _fetch(base_url, {"limit": 100}).get("list", [])


def fetch_promotional_credits(site: str, customer_ids):
    base_url = f"https://{site}.chargebee.com/api/v2/promotional_credits"
    results = []
    for cid in customer_ids:
        params = {"customer_id[is]": cid}
        try:
            data = _fetch(base_url, params)
            results.extend(data.get("list", []))
        except Exception as e:
            print(f"⚠️ Failed to fetch credits for {cid}: {e}")
    return results


def fetch_orders(site: str, subscription_ids):
    base_url = f"https://{site}.chargebee.com/api/v2/orders"
    results = []
    for sid in subscription_ids:
        params = {"subscription_id[is]": sid}
        try:
            data = _fetch(base_url, params)
            results.extend(data.get("list", []))
        except Exception as e:
            print(f"⚠️ Failed to fetch orders for {sid}: {e}")
    return results


def fetch_sample_data(site: str, limit: int = 2000):
    """
    Wrapper function to fetch all required entities in parallel.
    """
    subs = fetch_subscriptions(site, limit)
    sub_ids = [s["subscription"]["id"] for s in subs]
    customer_ids = [s["subscription"]["customer_id"] for s in subs]

    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = {
            "customers": pool.submit(fetch_customers, site, customer_ids),
            "invoices": pool.submit(fetch_invoices, site, sub_ids),
            "transactions": pool.submit(fetch_transactions, site, sub_ids),
            "usage": pool.submit(fetch_usage_events, site, sub_ids),
            "credits": pool.submit(fetch_promotional_credits, site, customer_ids),
            "orders": pool.submit(fetch_orders, site, sub_ids),
        }
        results = {k: f.result() for k, f in futures.items()}

    return {"subscriptions": subs, **results}