# Dockerfile "naïf" (phase 1) - sera durci en phase 3
FROM python:3.12
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
EXPOSE 5000
CMD ["python", "-m", "app.app"]
