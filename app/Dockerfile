FROM python:3.12-slim

# WeasyPrint system dependencies
RUN apt-get update && apt-get install -y \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-xlib-2.0-0 \
    libffi-dev \
    libcairo2 \
    libharfbuzz0b \
    fonts-dejavu \
    fontconfig \
    unzip \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Download Amiri Arabic font
RUN mkdir -p /usr/share/fonts/amiri && \
    wget -q https://github.com/aliftype/amiri/releases/download/1.000/Amiri-1.000.zip -O /tmp/amiri.zip && \
    cd /tmp && unzip -q amiri.zip && \
    cp /tmp/Amiri-1.000/*.ttf /usr/share/fonts/amiri/ && \
    fc-cache -f -v && \
    rm -rf /tmp/amiri*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
