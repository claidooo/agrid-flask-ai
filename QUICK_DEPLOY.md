# Quick Deployment Guide

## Option 1: Separate Directory (Recommended) ✅

```
/var/www/agrid-api/          # Your PHP API files
/var/www/agrid-ai/           # Your Python Flask AI service
```

Benefits:
- Clean separation
- Easy to manage
- Independent scaling

## Option 2: Same Server, Subdirectory

```
/var/www/agrid/
├── api/                     # PHP files
└── ai/                      # Flask service (rename flask_ai to ai)
```

## Upload Commands

### Option 1 (Recommended):
```bash
# Upload PHP files (if needed)
scp -r agrid-backend/*.php user@server:/var/www/agrid-api/

# Upload Python AI service
scp -r flask_ai/ user@server:/var/www/agrid-ai/
```

### Option 2 (Same directory):
```bash
# Upload flask_ai as 'ai' subdirectory
scp -r flask_ai user@server:/var/www/agrid/ai
```

## Then SSH and Run

```bash
ssh user@server
cd /var/www/agrid-ai  # or /var/www/agrid/ai
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
gunicorn -c gunicorn_config.py app:app
```

## Update PHP Config

In your PHP files (`get_searchResult.php`), ensure it points to:
```php
$flask_url = 'http://your-server-ip:5002/recommend';
// or
$flask_url = 'http://agridph.com:5002/recommend';
```

## Test

```bash
curl http://your-server:5002/health
```

Should return: `{"status": "healthy", ...}`

