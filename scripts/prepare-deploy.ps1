# PowerShell Script: Prepare Project for Deployment
# Usage: .\scripts\prepare-deploy.ps1 -Platform render

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet("render", "railway", "docker", "vps")]
    [string]$Platform
)

Write-Host "🚀 Preparing Thailand Intel Monitor for $Platform deployment..." -ForegroundColor Cyan

# Check current directory
$backendDir = "..\backend"
$frontendDir = "..\frontend"

if (!(Test-Path $backendDir)) {
    Write-Error "Cannot find backend directory. Please run from scripts folder."
    exit 1
}

switch ($Platform) {
    "render" {
        Write-Host "📦 Setting up for Render.com..." -ForegroundColor Green
        
        # Check if render.yaml exists
        if (!(Test-Path "..\render.yaml")) {
            Write-Host "Creating render.yaml..." -ForegroundColor Yellow
            @"
services:
  - type: web
    name: thailand-intel-monitor
    runtime: python
    buildCommand: |
      pip install -r requirements.txt
      playwright install chromium
      playwright install-deps chromium
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port `$PORT
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: DATABASE_URL
        fromDatabase:
          name: thai-intel-db
          property: connectionString
      - key: DEBUG
        value: "false"
      - key: CRAWLER_INTERVAL_MINUTES
        value: "15"
      - key: GEMINI_API_KEY
        sync: false
      - key: FACEBOOK_ACCESS_TOKEN
        sync: false
    autoDeploy: true

databases:
  - name: thai-intel-db
    databaseName: thai_intel
    user: thai_intel
"@ | Out-File -FilePath "..\render.yaml" -Encoding UTF8
        }

        # Create Procfile
        "web: uvicorn app.main:app --host 0.0.0.0 --port `$PORT" | Out-File -FilePath "..\backend\Procfile" -Encoding UTF8
        
        Write-Host "✅ Render setup complete!" -ForegroundColor Green
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Push to GitHub" -ForegroundColor White
        Write-Host "2. Go to https://dashboard.render.com/blueprint" -ForegroundColor White
        Write-Host "3. Connect your GitHub repo" -ForegroundColor White
        Write-Host "4. Add environment variables in dashboard" -ForegroundColor White
    }
    
    "railway" {
        Write-Host "📦 Setting up for Railway.app..." -ForegroundColor Green
        
        # Create railway.json
        @"
{
  "`$schema": "https://railway.app/railway.schema.json",
  "build": {
    "builder": "NIXPACKS",
    "buildCommand": "pip install -r requirements.txt && playwright install chromium"
  },
  "deploy": {
    "startCommand": "uvicorn app.main:app --host 0.0.0.0 --port `$PORT",
    "restartPolicyType": "ON_FAILURE",
    "restartPolicyMaxRetries": 10
  }
}
"@ | Out-File -FilePath "..\railway.json" -Encoding UTF8
        
        Write-Host "✅ Railway setup complete!" -ForegroundColor Green
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Install Railway CLI: npm install -g @railway/cli" -ForegroundColor White
        Write-Host "2. Login: railway login" -ForegroundColor White
        Write-Host "3. Init: railway init" -ForegroundColor White
        Write-Host "4. Add PostgreSQL: railway add --database" -ForegroundColor White
        Write-Host "5. Deploy: railway up" -ForegroundColor White
    }
    
    "docker" {
        Write-Host "📦 Setting up for Docker..." -ForegroundColor Green
        
        # Create Dockerfile
        @"
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for Playwright
RUN apt-get update && apt-get install -y \\
    wget gnupg libgconf-2-4 libatk1.0-0 libatk-bridge2.0-0 \\
    libgdk-pixbuf2.0-0 libgtk-3-0 libgbm1 libnss3 libxss1 libasound2 \\
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium
RUN playwright install-deps chromium

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
"@ | Out-File -FilePath "..\backend\Dockerfile" -Encoding UTF8

        # Create docker-compose.yml
        @"
version: '3.8'

services:
  app:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/thai_intel
      - DEBUG=false
      - CRAWLER_INTERVAL_MINUTES=15
    depends_on:
      - db
    volumes:
      - ./logs:/tmp/logs
    restart: unless-stopped

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=thai_intel
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./frontend:/usr/share/nginx/html:ro
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - app
    restart: unless-stopped

volumes:
  postgres_data:
"@ | Out-File -FilePath "..\docker-compose.yml" -Encoding UTF8

        # Create nginx.conf
        @"
events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    server {
        listen 80;
        server_name _;

        location / {
            root /usr/share/nginx/html;
            index index.html;
            try_files `$uri `$uri/ /index.html;
        }

        location /api/ {
            proxy_pass http://app:8000/api/;
            proxy_http_version 1.1;
            proxy_set_header Host `$host;
            proxy_set_header X-Real-IP `$remote_addr;
            proxy_set_header X-Forwarded-For `$proxy_add_x_forwarded_for;
        }
    }
}
"@ | Out-File -FilePath "..\nginx.conf" -Encoding UTF8
        
        Write-Host "✅ Docker setup complete!" -ForegroundColor Green
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Install Docker and Docker Compose" -ForegroundColor White
        Write-Host "2. Create .env file with your API keys" -ForegroundColor White
        Write-Host "3. Run: docker-compose up -d" -ForegroundColor White
    }
    
    "vps" {
        Write-Host "📦 Setting up for VPS deployment..." -ForegroundColor Green
        
        # Create deploy script
        @"
#!/bin/bash
# Deploy script for VPS

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker `$USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-\$(uname -s)-\$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone repo
git clone <YOUR_REPO_URL> thai-intel
cd thai-intel

# Create .env
cat > .env << EOL
GEMINI_API_KEY=your_key_here
FACEBOOK_ACCESS_TOKEN=your_token_here
YOUTUBE_API_KEY=your_key_here
EOL

# Deploy
docker-compose up -d

echo "Deployment complete! Access at http://\$(curl -s ifconfig.me)"
"@ | Out-File -FilePath "..\deploy-vps.sh" -Encoding UTF8
        
        Write-Host "✅ VPS setup complete!" -ForegroundColor Green
        Write-Host "Next steps:" -ForegroundColor Cyan
        Write-Host "1. Choose a VPS provider (DigitalOcean, Linode, AWS)" -ForegroundColor White
        Write-Host "2. Create Ubuntu 22.04 droplet" -ForegroundColor White
        Write-Host "3. Upload deploy-vps.sh to server" -ForegroundColor White
        Write-Host "4. Run: chmod +x deploy-vps.sh && ./deploy-vps.sh" -ForegroundColor White
    }
}

Write-Host "`n📋 Checklist before deployment:" -ForegroundColor Magenta
Write-Host "[ ] Update DATABASE_URL in config.py" -ForegroundColor White
Write-Host "[ ] Set DEBUG = false" -ForegroundColor White
Write-Host "[ ] Add psycopg2-binary to requirements.txt" -ForegroundColor White
Write-Host "[ ] Update CORS_ORIGINS with your domain" -ForegroundColor White
Write-Host "[ ] Prepare API keys (GEMINI_API_KEY, etc.)" -ForegroundColor White
Write-Host "[ ] Push code to GitHub (for Render/Railway)" -ForegroundColor White