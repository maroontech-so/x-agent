# 🔄 X Agent - Fresh Setup Guide

## 🎯 **Complete Redo - Clean Start**

### **Step 1: Fresh Environment Setup**

Create new `.env` file with your credentials:
```bash
# X API Credentials (OAuth 1.0a for posting)
X_API_KEY=VEX1fFyNz7MJTw4FlIQipx6eg
X_API_SECRET=Stb5RUQfLA3NfyobVM04YyoYFrfaOujLqw2dtLFipYAhWfnbtU
X_ACCESS_TOKEN=1892693724716568576-8j0GactZOfdtPZty6cZ73BnNeINhMF
X_ACCESS_SECRET=t8V205Xlcer4j1zacLntl1adxDMv3xpYusVsH0uCHU2hU

# X API Bearer Token (for v2 features)
X_BEARER_TOKEN=AAAAAAAAAAAAAAAAAAAAAPJl7AEAAAAAN6%2BV%2BiuezTtmTx128vtmjDKJcz0%3D5PokQa62R4g2hMLmClszmxycjSPelTWLF1cJytVdxwTKNNHxQx

# OAuth 2.0 Credentials (for enhanced features)
OAUTH2_CLIENT_ID=Y2dnUG9ISmlveDVvQWREbFM3TUY6MTpjaQ
OAUTH2_CLIENT_SECRET=NfGD3eZ69r3yTQpym01u55F_a3Ws_AHPs5Siq_NHImkRWrfP-z

# Gemini AI (NEEDS NEW KEY)
GEMINI_API_KEY=YOUR_NEW_GEMINI_KEY_HERE

# Firebase
FIREBASE_PROJECT_ID=studio-1492438080-66915
```

### **Step 2: Get New Gemini API Key**

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Select project: `studio-1492438080-66915`
3. Create new API key with restrictions:
   - Domain: `https://x-agent-ym3d.onrender.com`
   - API: `Generative AI API`
4. Replace `YOUR_NEW_GEMINI_KEY_HERE` in `.env`

### **Step 3: Clean Restart**

```bash
# Stop current app
taskkill /F /IM python.exe

# Update environment
copy .env.example .env

# Restart fresh
python app.py
```

### **Step 4: Test System**

```bash
# Test health
curl http://localhost:5000/health

# Test dashboard
curl http://localhost:5000/

# Test posting
curl -X POST http://localhost:5000/run -d '{"action":"post"}'
```

### **Step 5: Deploy to Render**

1. Push to GitHub
2. Connect to Render
3. Set environment variables
4. Deploy

## 🎯 **What You'll Have**

✅ **Real-time Dashboard** - Monitor posts, engagement, schedules
✅ **OAuth 1.0a + 2.0** - Full X API compatibility
✅ **Autonomous Posting** - AI-generated content
✅ **Smart Engagement** - Automated likes/replies
✅ **Firebase Integration** - Data persistence
✅ **30-Day Operation** - Fully autonomous

## 🚀 **Final URLs**

**X Developer Portal Setup:**
- Callback URI: `https://x-agent-ym3d.onrender.com/callback`
- Website URL: `https://x-agent-ym3d.onrender.com`

**Live Dashboard:**
- Local: `http://localhost:5000`
- Production: `https://x-agent-ym3d.onrender.com`

## 📋 **Quick Checklist**

- [ ] New Gemini API key created
- [ ] .env file updated
- [ ] Flask app restarted
- [ ] All tests passing
- [ ] X Developer Portal updated
- [ ] Deployed to Render

**Your X Agent will be fully operational!** 🎉
