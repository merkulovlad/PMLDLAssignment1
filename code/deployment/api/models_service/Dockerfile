FROM python:3.12-slim

WORKDIR /app

COPY code/deployment/api/models_service/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY code/__init__.py /app/code/__init__.py
COPY code/deployment/__init__.py /app/code/deployment/__init__.py
COPY code/deployment/api/models_service /app/code/deployment/api/models_service
COPY code/deployment/api/.env /app/code/deployment/api/.env
COPY code/models /app/code/models

ENV PYTHONPATH=/app
ENV ARTIFACTS_DIR=/models/artifacts
ENV GRPC_PORT=50051

EXPOSE 50051
CMD ["python", "-m", "code.deployment.api.models_service.server"]
