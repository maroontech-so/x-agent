# Deployment Guide

This guide walks you through deploying the X Automation Agent to production.

## Prerequisites

### Required Accounts

1. **X Developer Account** - Apply at https://developer.twitter.com/
2. **Google Cloud Project** - For Gemini API
3. **Firebase Project** - For database and functions
4. **Render Account** - For hosting (Free Tier)

### API Keys Needed

- X API v2 credentials (API key, secret, access token, access secret)
- Gemini API key
- Firebase Project ID

## Step 1: X Developer Setup

1. Apply for X Developer access
2. Create a new App in the Developer Portal
3. Set app permissions to "Read and Write"
4. Generate API credentials:
   - API Key & Secret
   - Access Token & Access Secret
5. Enable v2 API access
6. Note your App ID (needed for some endpoints)

## Step 2: Google Cloud & Gemini Setup

1. Create a new Google Cloud Project
2. Enable the Gemini API:
   ```
   gcloud services enable generativeai.googleapis.com
   ```
3. Create an API key:
   ```
   gcloud ai services api-keys create
   ```
4. Enable billing (Free tier should be sufficient)
5. Copy the API key

## Step 3: Firebase Setup

1. Create a new Firebase Project
2. Enable Firestore Database:
   - Start in test mode
   - Choose a location (closest to your users)
3. Set up Firestore rules (included in `firebase/firestore.rules`)
4. Create Firestore indexes (included in `firebase/firestore.indexes.json`)
5. Note your Project ID

## Step 4: Local Development Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd x-agent
```

2. Set up Python environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
X_API_KEY=your_x_api_key
X_API_SECRET=your_x_api_secret
X_ACCESS_TOKEN=your_x_access_token
X_ACCESS_SECRET=your_x_access_secret
GEMINI_API_KEY=your_gemini_api_key
FIREBASE_PROJECT_ID=your_firebase_project_id
```

4. Test locally:
```bash
python app.py
```

## Step 5: Firebase Functions Deployment

1. Install Firebase CLI:
```bash
npm install -g firebase-tools
```

2. Login to Firebase:
```bash
firebase login
```

3. Navigate to firebase directory:
```bash
cd firebase
```

4. Initialize Firebase:
```bash
firebase init functions
```
- Choose "Use an existing project"
- Select your Firebase project
- Choose JavaScript as language
- Use ESLint for code quality

5. Install dependencies:
```bash
cd functions
npm install
```

6. Deploy functions:
```bash
firebase deploy --only functions
```

7. Set environment variables for functions:
```bash
firebase functions:config:set render.url="https://your-app.onrender.com"
```

## Step 6: Render Deployment

### Option A: Using Render Dashboard (Recommended)

1. Sign up for Render account
2. Connect your GitHub repository
3. Create a new "Web Service"
4. Configure:
   - Name: `x-agent`
   - Runtime: Python 3
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python app.py`
   - Instance Type: Free

5. Add Environment Variables in Render dashboard:
   ```
   X_API_KEY=your_x_api_key
   X_API_SECRET=your_x_api_secret
   X_ACCESS_TOKEN=your_x_access_token
   X_ACCESS_SECRET=your_x_access_secret
   GEMINI_API_KEY=your_gemini_api_key
   FIREBASE_PROJECT_ID=your_firebase_project_id
   PORT=5000
   ```

6. Deploy the service

### Option B: Using Render YAML

1. Push the `render.yaml` file to your repository
2. Connect repository to Render
3. Render will auto-detect the service configuration

## Step 7: Post-Deployment Configuration

### Update Firebase Functions

1. After Render deployment, get your app URL
2. Update Firebase functions config:
```bash
firebase functions:config:set render.url="https://your-app-name.onrender.com"
```

### Test the Deployment

1. Health check:
```bash
curl https://your-app.onrender.com/health
```

2. Manual post test:
```bash
curl -X POST https://your-app.onrender.com/run \
  -H "Content-Type: application/json" \
  -d '{"action":"post"}'
```

3. Manual engagement test:
```bash
curl -X POST https://your-app.onrender.com/run \
  -H "Content-Type: application/json" \
  -d '{"action":"engage"}'
```

## Step 8: Monitoring and Maintenance

### Firebase Console

Monitor:
- Cloud Functions execution
- Firestore database usage
- Error logs and performance

### Render Dashboard

Monitor:
- Service health and uptime
- Resource usage
- Build and deployment logs

### Automated Checks

The system includes:
- Daily health checks
- Automatic data cleanup
- Error logging and recovery

## Troubleshooting

### Common Issues

1. **Authentication Failures**
   - Verify all API keys are correct
   - Check X Developer app permissions
   - Ensure Firebase project ID matches

2. **Firebase Connection Issues**
   - Check Firestore rules
   - Verify indexes are created
   - Check network connectivity

3. **Render Deployment Issues**
   - Review build logs
   - Check environment variables
   - Verify start command

4. **Rate Limiting**
   - Monitor X API usage
   - Check Gemini API quotas
   - Adjust posting frequency if needed

### Debug Commands

Check Firebase function logs:
```bash
firebase functions:log
```

Check Render logs:
- View in Render dashboard under "Logs"

Test individual components:
```bash
# Test X client
python -c "from agent.x_client import XClient; print(XClient())"

# Test Gemini
python -c "from agent.text_agent import TextAgent; print(TextAgent())"

# Test Firebase
python -c "from agent.memory import MemoryManager; print(MemoryManager())"
```

## Security Considerations

1. **API Key Management**
   - Never commit API keys to Git
   - Use environment variables
   - Rotate keys regularly

2. **Access Control**
   - Limit Firebase access to authenticated users
   - Use HTTPS for all communications
   - Monitor for unusual activity

3. **Data Privacy**
   - Regular cleanup of old data
   - Comply with platform terms
   - Don't store personal information

## Scaling

If you need to scale beyond free tiers:

1. **Render**: Upgrade to paid tier for more resources
2. **Firebase**: Upgrade to Blaze plan for higher limits
3. **X API**: Apply for elevated access
4. **Gemini**: Monitor usage and upgrade if needed

## Backup and Recovery

1. **Firebase**: Enable automatic backups
2. **Code**: Use Git version control
3. **Configuration**: Document all environment variables
4. **Monitoring**: Set up alerts for failures

---

Your X Automation Agent is now fully deployed and will run autonomously for 30 days without manual intervention!
