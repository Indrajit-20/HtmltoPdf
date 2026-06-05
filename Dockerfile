# Official Playwright image — Chromium + all system deps already included
FROM mcr.microsoft.com/playwright/python:v1.48.0-jammy

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Chromium browser
RUN python -m playwright install chromium

# Copy app
COPY . .

# Render injects PORT at runtime; default 5000 for local Docker
EXPOSE 5000

CMD ["python", "app.py"]
