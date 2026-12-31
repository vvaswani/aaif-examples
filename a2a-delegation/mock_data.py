"""Mock catalog and invoice data shared by the specialists."""

CATALOG = {
    "starter": {
        "price": 0,
        "seats": 3,
        "sso": False,
        "audit_logs": False,
        "api_rate_limit": "60/min",
    },
    "pro": {
        "price": 49,
        "seats": 25,
        "sso": True,
        "audit_logs": False,
        "api_rate_limit": "600/min",
    },
    "enterprise": {
        "price": None,
        "seats": "unlimited",
        "sso": True,
        "audit_logs": True,
        "api_rate_limit": "custom",
    },
}

INVOICES = {
    "INV-1001": {
        "customer": "acme",
        "amount": 49.00,
        "plan": "Pro",
        "date": "2026-11-01",
        "status": "paid",
        "subscription_status": "active",
    },
    "INV-1002": {
        "customer": "acme",
        "amount": 49.00,
        "plan": "Pro",
        "date": "2026-11-01",
        "status": "paid",
        "subscription_status": "active",
    },
    "INV-0950": {
        "customer": "acme",
        "amount": 49.00,
        "plan": "Pro",
        "date": "2026-10-01",
        "status": "paid",
    },
}
