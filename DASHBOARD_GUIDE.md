# 🎛️ X Agent Dashboard Guide

## 🚀 Access Your Dashboard

### Local Development
Open your browser and navigate to:
```
http://localhost:5000
```

### After Deployment
Once deployed to Render, access at:
```
https://your-app-name.onrender.com
```

## 📊 Dashboard Features

### 1. **Real-Time Status**
- **System Health**: Online/Offline status indicator
- **Live Metrics**: Auto-refreshes every 30 seconds
- **Connection Status**: Shows API connectivity

### 2. **Key Metrics Cards**
- **Daily Posts**: Number of posts created today
- **Daily Likes**: Total likes given today
- **Daily Replies**: Total replies made today
- **Weekly Total**: Combined weekly activity

### 3. **Interactive Charts**
- **Activity Overview**: Weekly posting and engagement trends
- **Content Distribution**: Breakdown of content types posted
- **Real-time Updates**: Charts update automatically

### 4. **Recent Posts Feed**
- **Latest Content**: Shows most recent posts
- **Content Type Labels**: Visual indicators for post types
- **Timestamps**: When each post was created
- **Image Indicators**: Shows which posts include images

### 5. **System Actions Panel**
- **Create Post**: Manually trigger a new post
- **Run Engagement**: Start engagement activities
- **Generate Schedule**: Create daily posting schedule
- **Cleanup Data**: Remove old data

### 6. **System Logs**
- **Real-time Logging**: Shows system activities
- **Timestamped Entries**: When each action occurred
- **Success/Error Indicators**: Visual status of operations
- **Auto-scrolling**: Latest logs appear at top

## 🎮 Using the Dashboard

### **Manual Actions**
1. **Create Post**: Click to generate and post content immediately
2. **Run Engagement**: Trigger likes and replies
3. **Generate Schedule**: Create automated posting times
4. **Cleanup Data**: Remove old data (keeps last 30 days)

### **Monitoring**
- **Auto-refresh**: Dashboard updates every 30 seconds
- **Manual Refresh**: Click refresh button for immediate update
- **Status Indicators**: Green (online), Yellow (initializing), Red (offline)

### **Data Visualization**
- **Line Charts**: Track activity over time
- **Doughnut Charts**: See content type distribution
- **Responsive Design**: Works on desktop and mobile

## 🔧 Technical Details

### **API Endpoints Used**
- `GET /` - Dashboard HTML
- `GET /health` - System health status
- `GET /stats` - Detailed statistics
- `POST /run` - Execute actions
- `GET /logs` - System logs

### **Frontend Technologies**
- **Tailwind CSS**: Modern styling framework
- **Chart.js**: Interactive data visualization
- **Lucide Icons**: Beautiful icon set
- **Vanilla JavaScript**: No heavy frameworks

### **Real-time Features**
- **Auto-refresh**: 30-second intervals
- **Live Updates**: Instant feedback on actions
- **Toast Notifications**: Action confirmations
- **Status Indicators**: Real-time system health

## 🚨 Troubleshooting

### **Dashboard Not Loading**
- Check if Flask app is running
- Verify port 5000 is available
- Check browser console for errors

### **Data Not Updating**
- Click manual refresh button
- Check API endpoints are responding
- Verify system health status

### **Actions Not Working**
- Check X API authentication
- Verify environment variables
- Review system logs for errors

## 📱 Mobile Access

The dashboard is fully responsive and works on:
- **Desktop browsers**
- **Tablets**
- **Mobile phones**

## 🔐 Security Notes

- **No sensitive data** displayed on dashboard
- **API keys** stored securely on server
- **Read-only access** to most data
- **Action buttons** require manual confirmation

## 🎯 Next Steps

1. **Access Dashboard**: Open `http://localhost:5000`
2. **Test Actions**: Try creating a post
3. **Monitor Activity**: Watch real-time updates
4. **Deploy**: Access from anywhere after Render deployment

Your X Agent Dashboard is now ready for monitoring! 🎉
