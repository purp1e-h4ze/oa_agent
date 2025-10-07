import pandas as pd
def build_features(raw_data):
    subs = raw_data["subscriptions"]
    invoices = raw_data["invoices"]
    txns = raw_data["transactions"]
    usage = raw_data["usage"]
    credits = raw_data["credits"]
    orders = raw_data["orders"]

    records = []
    for s in subs:
        sub = s["subscription"]
        sub_id = sub["id"]

        invoices_for_sub = [i for i in invoices if i["invoice"]["subscription_id"] == sub_id]
        txns_for_sub = [t for t in txns if t["transaction"]["subscription_id"] == sub_id]
        orders_for_sub = [o for o in orders if o["order"]["subscription_id"] == sub_id]

        # Calculate usage in the last 7 days
        usage_for_sub = [u for u in usage if u["usage"]["subscription_id"] == sub_id]
        usage_last_7d = len(usage_for_sub)

        # Calculate promotional credits balance for the customer
        customer_id = sub.get("customer_id")
        credits_for_customer = [c for c in credits if c["credit"]["customer_id"] == customer_id]
        promotional_credits_balance = sum(c["credit"].get("available_amount", 0) for c in credits_for_customer)

        failed_invoices = len([i for i in invoices_for_sub if i["invoice"]["status"] == "payment_due"])
        has_payment = any(t["transaction"]["status"] == "success" for t in txns_for_sub)

        record = {
            "subscription_id": sub_id,
            "trial_days_remaining": sub.get("remaining_billing_cycles", 0),
            "has_payment_method": int(has_payment),
            "invoices_failed_90d": failed_invoices,
            "has_order_fulfilled": int(bool(orders_for_sub)),
            "mrr_plan_price": sub.get("plan_amount", 0) / 100,
            "usage_last_7d": usage_last_7d,
            "promotional_credits_balance": promotional_credits_balance,
        }
        records.append(record)
    return pd.DataFrame(records)