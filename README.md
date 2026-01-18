# Custom X (Twitter) Automation Agent

A fully autonomous AI-powered agent that creates and posts AI/Web3 content to X (Twitter) with zero manual intervention.

## Features

- **4 Daily Posts**: Automatically generates and posts 4 original AI/Web3 posts per day
- **Smart Scheduling**: Posts within optimal time windows (07:00-09:00, 11:00-14:00, 18:00-21:00 UTC)
- **Content Variety**: Generates predictions, visual breakdowns, tool insights, and opinion/CTA posts
- **Image Generation**: Creates custom images using Gemini API for visual posts
- **Intelligent Engagement**: Performs 20-25 replies and 80-100 likes daily on relevant content
- **Memory System**: Uses Firestore to avoid duplicates and track engagement history
- **Human-like Behavior**: Random delays, varied content, and compliance-focused approach

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Firebase Cloud  │───▶│ Render Web       │───▶│ X API v2        │
│ Functions       │    │ Service          │    │                 │
│                 │    │                  │    │                 │
│ • Scheduler     │    │ • Strategy Agent │    │ • Post Tweets   │
│ • Triggers      │    │ • Text Agent     │    │ • Replies       │
│ • Cleanup       │    │ • Image Agent    │    │ • Likes         │
└─────────────────┘    │ • Memory Manager │    └─────────────────┘
                       └──────────────────┘
                                │
                       ┌──────────────────┐
                       │ Gemini API       │
                       │                  │
                       │ • Text Gen       │
                       │ • Image Gen      │
                       └──────────────────┘
```

## Quick Start

### 1. Prerequisites

- X Developer Account with API access
- Google Cloud Project with Gemini API enabled
- Firebase Project
- Render Account (Free Tier)

### 2. Environment Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd x-agent
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

Required environment variables:
```
X_API_KEY=your_x_api_key
X_API_SECRET=your_x_api_secret  
X_ACCESS_TOKEN=your_x_access_token
X_ACCESS_SECRET=your_x_access_secret
GEMINI_API_KEY=your_gemini_api_key
FIREBASE_PROJECT_ID=your_firebase_project_id
```

### 3. Firebase Setup

1. Install Firebase CLI:
```bash
npm install -g firebase-tools
```

2. Login to Firebase:
```bash
firebase login
```

3. Initialize Firebase in the project:
```bash
cd firebase
firebase init functions
```

4. Deploy Cloud Functions:
```bash
firebase deploy --only functions
```

5. Set the Render URL in Firebase functions environment:
```bash
firebase functions:config:set render.url="https://your-app.onrender.com"
```

### 4. Render Deployment

1. Create a new Web Service on Render
2. Connect your GitHub repository
3. Set environment variables in Render dashboard
4. Deploy the service

### 5. Testing

Test the agent locally:
```bash
python app.py
```

Test endpoints:
```bash
# Health check
curl http://localhost:5000/health

# Manual post
curl -X POST http://localhost:5000/run -H "Content-Type: application/json" -d '{"action":"post"}'

# Manual engagement
curl -X POST http://localhost:5000/run -H "Content-Type: application/json" -d '{"action":"engage"}'
```

## Configuration

### Posting Windows

The agent posts during these UTC time windows:
- 07:00-09:00
- 11:00-14:00  
- 18:00-21:00

### Content Types

- **Prediction**: Bold predictions about AI/Web3 trends
- **Visual Breakdown**: Technical explanations (with images)
- **Tool Insight**: Insider knowledge about development tools
- **Opinion/CTA**: Strong opinions with calls to action

### Engagement Targets

- **Replies**: 20-25 per day
- **Likes**: 80-100 per day
- **Search Query**: `(agentic AI OR on-chain agents OR Web3 tools) -is:retweet`

## Monitoring

### Health Check

Monitor agent health:
```bash
curl https://your-app.onrender.com/health
```

### Statistics

View daily statistics:
```bash
curl https://your-app.onrender.com/stats
```

### Firebase Console

Monitor:
- Daily posting schedule
- Engagement metrics
- System health
- Error logs

## Safety Features

### Rate Limiting

- Random delays (45-180 seconds) between actions
- Daily limits enforcement
- Automatic abort on errors

### Content Quality

- Duplicate detection using content hashing
- Validation against spam indicators
- Human-like timing patterns

### Compliance

- No motivational or greeting content
- Maximum 2 hashtags per post
- AI/Web3 niche enforcement
- Respect for X API terms

## Troubleshooting

### Common Issues

1. **X API Authentication Errors**
   - Verify API credentials in environment variables
   - Check X Developer dashboard for rate limits

2. **Firebase Connection Issues**
   - Ensure FIREBASE_PROJECT_ID is correct
   - Verify Firebase rules allow access

3. **Gemini API Errors**
   - Check API key validity
   - Verify billing is enabled

4. **Render Deployment Issues**
   - Check all environment variables are set
   - Review build logs for errors

### Logs

View Firebase Function logs:
```bash
firebase functions:log
```

View Render logs:
- Check Render dashboard for service logs

## Maintenance

### Automated Cleanup

The system automatically:
- Cleans up data older than 30 days (weekly)
- Rotates engagement history
- Maintains performance metrics

### Manual Operations

Generate daily schedule manually:
```bash
curl -X POST https://your-app.onrender.com/run -H "Content-Type: application/json" -d '{"action":"schedule"}'
```

Cleanup old data manually:
```bash
curl -X POST https://your-app.onrender.com/run -H "Content-Type: application/json" -d '{"action":"cleanup","days_to_keep":30}'
```

## Cost Analysis

### Free Tier Usage

- **Render**: Free tier (750 hours/month)
- **Firebase**: Free tier (1GB storage, 50k reads/day)
- **Gemini API**: Free tier (15 requests/minute)
- **X API**: Free tier (500,000 tweets/month)

### Estimated Monthly Costs

With free tiers, this system should cost **$0/month** for normal operation.

## API Endpoints

### Main Service

- `GET /health` - Health check
- `POST /run` - Execute agent actions
- `GET /stats` - System statistics

### Firebase Functions

- `generateDailySchedule` - Creates daily posting schedule
- `triggerEngagement` - Runs engagement actions
- `manualPost` - Manual post trigger
- `manualEngagement` - Manual engagement trigger
- `cleanupOldData` - Data cleanup
- `healthCheck` - System health

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review Firebase and Render logs
3. Create an issue in the repository

---

**⚠️ Important**: This agent is designed for authority-first, quality content. It prioritizes consistency over virality and follows all platform guidelines. Use responsibly and in compliance with X's terms of service.
