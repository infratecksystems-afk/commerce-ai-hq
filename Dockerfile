FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY commerce_hq ./commerce_hq
COPY scripts ./scripts
ENV COMMERCE_HQ_DB=/data/commerce_hq.db
VOLUME ["/data"]
# Run the API by default; run the worker with: docker run ... python -m commerce_hq worker
CMD ["python", "-m", "commerce_hq", "serve", "--host", "0.0.0.0", "--port", "8040"]
