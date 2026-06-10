FROM python:3.11-slim

WORKDIR /app
COPY . /app
RUN python -m pip install --no-cache-dir .

EXPOSE 8128
CMD ["python", "-m", "contract_harbor", "serve", "--host", "0.0.0.0", "--port", "8128"]

