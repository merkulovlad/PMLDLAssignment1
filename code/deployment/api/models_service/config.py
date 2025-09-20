# Configuration for Python Model Service
import os

# Model Service Configuration
ARTIFACTS_DIR = os.getenv("ARTIFACTS_DIR", "../../models/artifacts")
GRPC_PORT = int(os.getenv("GRPC_PORT", "50051"))

# Ensure artifacts directory exists
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

print(f"Model Service Configuration:")
print(f"  ARTIFACTS_DIR: {ARTIFACTS_DIR}")
print(f"  GRPC_PORT: {GRPC_PORT}")
