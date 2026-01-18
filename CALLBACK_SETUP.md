# 🔗 X API Callback Setup Guide

## 📋 What You Need to Do

### 1. Update X Developer Portal
Go to: https://developer.twitter.com/en/portal/dashboard

Select your app → Settings → Authentication settings

### 2. Set These Exact Values

**Callback URI / Redirect URL:**
```
https://x-agent-ym3d.onrender.com/callback
```

**Website URL:**
```
https://x-agent-ym3d.onrender.com
```

### 3. Important Notes

- **Callback URI** is for OAuth authentication
- **Website URL** is for app information
- Both must be **HTTPS** (Render provides this automatically)
- **No trailing slash** needed at the end

### 4. Test Your Setup

Once deployed, you can test:
```bash
# Test callback endpoint
curl https://x-agent-ym3d.onrender.com/callback

# Test main app
curl https://x-agent-ym3d.onrender.com/health
```

## 🚨 Common Issues

### Issue: "Invalid callback URL"
**Solution:** Make sure it's exactly:
```
https://x-agent-ym3d.onrender.com/callback
```
NOT:
```
http://x-agent-ym3d.onrender.com/callback
```

### Issue: "Website URL not accessible"
**Solution:** Deploy first, then verify the URL is live

## ✅ Verification Checklist

- [ ] App has "Read and write" permissions
- [ ] Callback URI set to `https://x-agent-ym3d.onrender.com/callback`
- [ ] Website URL set to `https://x-agent-ym3d.onrender.com`
- [ ] App is deployed to Render
- [ ] Health endpoint responds: `https://x-agent-ym3d.onrender.com/health`

## 🎯 Next Steps

1. **Update X Developer Portal** with the URLs above
2. **Deploy to Render** (if not already done)
3. **Test the callback** endpoint
4. **Verify full functionality**

## 📞 Need Help?

If you're still having trouble:
1. Check the exact URL spelling
2. Ensure HTTPS (not HTTP)
3. Make sure the app is deployed
4. Verify app permissions are correct

Your X Agent will work perfectly once these URLs are set! 🚀
