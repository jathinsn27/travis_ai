# Ngrok Domain Configuration Guide

## Overview

All hardcoded ngrok domains have been replaced with the `NGROK_DOMAIN` environment variable. This makes it easy to switch between different ngrok domains without modifying code.

## Files Updated

### 1. **letta/api.py**
- Line 375: `slack_install()` endpoint now reads `NGROK_DOMAIN` from environment
- Lines 390-395: `start_server()` function uses environment variable for ngrok connection

### 2. **simple_api.py**
- Lines 406-411: `start_server()` function uses environment variable for ngrok connection

### 3. **slack/auth_middleware.py**
- Line 131: `auth_slack_install()` endpoint reads `NGROK_DOMAIN` from environment
- Lines 147-152: `start_auth_server()` function uses environment variable for ngrok connection

## Environment Variables

### .env File

Create a `.env` file in the project root with:

```bash
# Ngrok Configuration
NGROK_DOMAIN=your-static-domain.ngrok-free.dev

# Slack Configuration
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token-here
SLACK_SIGNING_SECRET=your-slack-signing-secret-here

# Letta Configuration
LETTA_API_KEY=your-letta-api-key-here
LETTA_API_URL=http://localhost:8090

# Server Configuration (Optional)
API_HOST=0.0.0.0
API_PORT=8000
AUTH_MIDDLEWARE_PORT=8001
```

### Getting a Ngrok Static Domain

1. Go to https://dashboard.ngrok.com
2. Sign up or log in to your ngrok account
3. Navigate to "Domains" section
4. Create a new domain (e.g., `your-static-domain.ngrok-free.dev`)
5. Copy the domain name and add it to your `.env` file as `NGROK_DOMAIN`

## Usage

### With Environment Variable Set

When `NGROK_DOMAIN` is set in your `.env` file:

```bash
uv run python simple_api.py --ngrok
# Output: 🌐 Ngrok tunnel created with static domain: https://your-static-domain.ngrok-free.dev
```

### Without Environment Variable

If `NGROK_DOMAIN` is not set:

```bash
uv run python simple_api.py --ngrok
# Output: ⚠️  NGROK_DOMAIN not set, using random domain
# Output: 🌐 Ngrok tunnel created: https://random-domain.ngrok-free.dev
```

The application automatically falls back to a random ngrok domain if the static domain is not available.

## Slack Configuration

When setting up your Slack app, use the URLs from the following endpoints:

- **Events URL**: `https://{NGROK_DOMAIN}/conversation`
- **Install URL**: `https://{NGROK_DOMAIN}/slack/install`

These URLs will automatically use the `NGROK_DOMAIN` value from your `.env` file.

## Benefits

✅ **Easy Domain Switching**: Change your ngrok domain without code changes  
✅ **Environment-Specific Config**: Different domains for dev/staging/prod  
✅ **Secure**: No hardcoded domains in version control  
✅ **Flexible**: Works with or without static domains  

## Troubleshooting

### "NGROK_DOMAIN not set" Warning

- Check that `.env` file exists in the project root
- Verify `NGROK_DOMAIN` is properly set in `.env`
- Check that the variable is not commented out with `#`

### Ngrok Connection Error

If you get an error like "Invalid domain":
1. Verify the domain exists on ngrok dashboard
2. Check that your ngrok authtoken is set: `ngrok config check`
3. Make sure the domain is available (not already in use)

### .env File Not Being Loaded

The application uses `python-dotenv` to load `.env` files. If variables aren't loading:
1. Ensure `from dotenv import load_dotenv` is called early in the file
2. Check that `load_dotenv()` is called before accessing environment variables
3. Restart the application after changing `.env`
