FROM python:3.12-slim
WORKDIR /app

COPY code/deployment/frontend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY code/deployment/frontend/ ./
COPY data/test.csv ./data/test.csv
COPY models/artifacts ./models/artifacts

EXPOSE 8501
CMD ["streamlit", "run", "strlit.py", "--server.port=8501", "--server.address=0.0.0.0"]
