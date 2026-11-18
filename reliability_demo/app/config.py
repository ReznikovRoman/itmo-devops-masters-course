import os

DATABASE_URL = os.environ.get(
    "DATABASE_URL", "postgresql://user:password@localhost:5439/reliability_demo"
)
PAYMENT_API_URL = os.environ.get("PAYMENT_API_URL", "http://localhost:9000/charge")
