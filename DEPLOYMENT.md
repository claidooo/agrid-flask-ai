# 🚀 AGRID AI Recommender - Deployment Guide

## What to Deploy

Upload the entire `flask_ai/` folder to your production server at:
- Server: Your production server (agridph.com)
- Directory: `/path/to/your/flask_ai` (choose your preferred location)

## Files to Deploy

```
flask_ai/
├── app.py                    # Main Flask application
├── requirements.txt          # Python dependencies
├── gunicorn_config.py        # Production server config
├── model/
│   ├── data.pkl             # AI model files
│   ├── hybrid_similarity.pkl
│   └── scaled_df.pkl
└── venv/                     # Virtual environment (optional)
```

## Deployment Steps

### Step 1: Upload Files
Upload the entire `flask_ai` folder to your server:
```bash
scp -r flask_ai/ user@agridph.com:/path/to/destination/
```

### Step 2: SSH into Server
```bash
ssh user@agridph.com
cd /path/to/flask_ai
```

### Step 3: Install Dependencies
```bash
# Create virtual environment (if not already uploaded)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Update Database Config (if needed)
Edit `app.py` and update database credentials if different on production:
```python
DB_CONFIG = {
    'host': 'your-production-db-host',
    'database': 'your-database',
    'user': 'your-user',
    'password': 'your-password'
}
```

### Step 5: Run with Gunicorn
```bash
# Make sure you're in the flask_ai directory
source venv/bin/activate

# Run with Gunicorn
gunicorn -c gunicorn_config.py app:app
```

### Step 6: Run as Background Service (Optional)
Create a systemd service or use screen/tmux:
```bash
# Using screen
screen -S agrid_ai
gunicorn -c gunicorn_config.py app:app
# Press Ctrl+A, then D to detach

# Or using nohup
nohup gunicorn -c gunicorn_config.py app:app > flask.log 2>&1 &
```

### Step 7: Update PHP Backend
Update `get_searchResult.php` to point to your Flask AI service:
```php
$flask_url = 'http://agridph.com:5002/recommend';
// Or use your server's IP if different
```

### Step 8: Test the Deployment
```bash
# Test health endpoint
curl http://agridph.com:5002/health

# Test recommendations
curl -X POST http://agridph.com:5002/recommend \
  -H "Content-Type: application/json" \
  -d '{"query":"test","products":[...],"limit":5}'
```

## Verifying It Works

1. **Check Health**: `curl http://agridph.com:5002/health`
   - Should return: `{"status": "healthy", "models_loaded": [...]}`

2. **Test from Browser**: Search in your Vue app
   - Console should show: "🤖 AI MODEL USED"
   
3. **Check Network Tab**: Look for responses with `"ai_enhanced": true`

## Troubleshooting

- **Can't connect**: Check firewall rules for port 5002
- **Models not loading**: Verify PKL files are in the `model/` folder
- **Database errors**: Check database credentials in `app.py`
- **Permission errors**: Ensure proper file permissions

## Production Security Notes

⚠️ **Important**:
- Use environment variables for sensitive data (database passwords)
- Set up firewall rules to restrict access
- Consider using HTTPS with SSL/TLS
- Monitor logs regularly
- Keep dependencies updated

