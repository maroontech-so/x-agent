# 🐘 Mastodon Setup Guide (100% Free Alternative)

## Step 1: Create Mastodon Account
1. Go to https://mastodon.social
2. Create a free account
3. Verify your email

## Step 2: Create App Access Token
1. Go to: https://mastodon.social/settings/applications
2. Click "New Application"
3. Fill in:
   - Application name: "X Agent"
   - Website: "https://your-render-app.onrender.com"
   - Scopes: `read write follow`
4. Click "Submit"
5. Copy your "Access token"

## Step 3: Update Environment
Add to your `.env` file:
```
MASTODON_ACCESS_TOKEN=your_access_token_here
```

## Step 4: Update Code
Replace XClient with MastodonClient in app.py:
```python
# from agent.x_client import XClient
from agent.mastodon_client import MastodonClient
x_client = MastodonClient()
```

## Step 5: Test
```bash
curl -X POST http://localhost:5000/run -d '{"action":"post"}'
```

## Benefits
- ✅ 100% free posting
- ✅ Similar API to X
- ✅ Growing user base
- ✅ No API limits for basic usage
- ✅ Full automation support
