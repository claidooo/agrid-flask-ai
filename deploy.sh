#!/bin/bash

# Deployment script for AGRID AI Recommender Service
echo "🚀 Deploying AGRID AI Recommender Service..."

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Create systemd service file (for Linux)
cat > /tmp/agrid_ai.service << 'EOF'
[Unit]
Description=AGRID AI Recommender Service
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/path/to/your/flask_ai
Environment="PATH=/path/to/your/venv/bin"
ExecStart=/path/to/your/venv/bin/gunicorn -c gunicorn_config.py app:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF

echo ""
echo "📋 Deployment steps:"
echo "1. Upload the flask_ai folder to your production server"
echo "2. Install dependencies: pip install -r requirements.txt gunicorn"
echo "3. Run with: gunicorn -c gunicorn_config.py app:app"
echo "4. Update PHP backend to point to your production Flask service"
echo ""
echo "✅ Deployment configuration ready!"

