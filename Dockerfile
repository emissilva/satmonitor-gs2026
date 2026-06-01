# Build para linux/amd64 (compatível com Azure Container Instances):
# docker buildx build --platform linux/amd64 -t satellite-monitor:amd64 --load .
FROM python:3.11-slim

RUN useradd -m satuser

WORKDIR /app

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ .
RUN chown -R satuser:satuser /app

USER satuser

EXPOSE 8080

CMD ["python", "app.py"]
