const functions = require('firebase-functions');
const admin = require('firebase-admin');
const axios = require('axios');

// Initialize Firebase Admin
admin.initializeApp();

const db = admin.firestore();
const RENDER_URL = process.env.RENDER_URL || 'https://your-app.onrender.com';

// Generate daily posting schedule
exports.generateDailySchedule = functions.pubsub
    .schedule('0 5 * * *')  // Every day at 00:05 UTC
    .timeZone('UTC')
    .onRun(async (context) => {
        try {
            console.log('Generating daily posting schedule...');
            
            const today = new Date().toISOString().split('T')[0];
            const schedule = [];
            
            // Posting windows (UTC times)
            const windows = [
                { start: 7, end: 9 },   // 07:00-09:00 UTC
                { start: 11, end: 14 },  // 11:00-14:00 UTC
                { start: 18, end: 21 }   // 18:00-21:00 UTC
            ];
            
            // Generate 4 random timestamps
            for (let i = 0; i < 4; i++) {
                const window = windows[i % windows.length];
                const hour = Math.floor(Math.random() * (window.end - window.start)) + window.start;
                const minute = Math.floor(Math.random() * 60);
                
                const timestamp = new Date();
                timestamp.setUTCHours(hour, minute, 0, 0);
                
                schedule.push(timestamp.toISOString());
            }
            
            // Sort chronologically
            schedule.sort();
            
            // Store in Firestore
            await db.collection('schedules').doc(today).set({
                date: today,
                timestamps: schedule,
                created_at: admin.firestore.FieldValue.serverTimestamp()
            });
            
            console.log(`Generated schedule for ${today}:`, schedule);
            
            // Schedule the actual posts
            schedule.forEach((timestamp, index) => {
                const scheduledTime = new Date(timestamp);
                const now = new Date();
                const delayMs = scheduledTime.getTime() - now.getTime();
                
                if (delayMs > 0) {
                    setTimeout(async () => {
                        try {
                            console.log(`Triggering post ${index + 1} at ${timestamp}`);
                            await triggerPostAction();
                        } catch (error) {
                            console.error(`Error triggering post ${index + 1}:`, error);
                        }
                    }, delayMs);
                }
            });
            
            return { success: true, schedule };
            
        } catch (error) {
            console.error('Error generating daily schedule:', error);
            throw error;
        }
    });

// Trigger engagement actions 2-3 times per day
exports.triggerEngagement = functions.pubsub
    .schedule('0 10,15,20 * * *')  // 10:00, 15:00, 20:00 UTC
    .timeZone('UTC')
    .onRun(async (context) => {
        try {
            console.log('Triggering engagement action...');
            
            // Randomly decide whether to run engagement (70% chance)
            if (Math.random() < 0.7) {
                await triggerEngagementAction();
                return { success: true, action: 'engagement' };
            } else {
                console.log('Skipping engagement (random choice)');
                return { success: true, action: 'skipped' };
            }
            
        } catch (error) {
            console.error('Error triggering engagement:', error);
            throw error;
        }
    });

// Manual trigger for posting
exports.manualPost = functions.https.onRequest(async (req, res) => {
    try {
        const result = await triggerPostAction();
        res.json(result);
    } catch (error) {
        console.error('Error in manual post:', error);
        res.status(500).json({ error: error.message });
    }
});

// Manual trigger for engagement
exports.manualEngagement = functions.https.onRequest(async (req, res) => {
    try {
        const result = await triggerEngagementAction();
        res.json(result);
    } catch (error) {
        console.error('Error in manual engagement:', error);
        res.status(500).json({ error: error.message });
    }
});

// Cleanup old data (weekly)
exports.cleanupOldData = functions.pubsub
    .schedule('0 3 * * 0')  // Every Sunday at 03:00 UTC
    .timeZone('UTC')
    .onRun(async (context) => {
        try {
            console.log('Starting weekly data cleanup...');
            
            const cutoffDate = new Date();
            cutoffDate.setDate(cutoffDate.getDate() - 30); // Keep 30 days
            const cutoffStr = cutoffDate.toISOString().split('T')[0];
            
            // Clean up old posts
            const oldPosts = await db.collection('posts')
                .where('date', '<', cutoffStr)
                .get();
            
            const batch = db.batch();
            oldPosts.forEach(doc => {
                batch.delete(doc.ref);
            });
            
            // Clean up old engagement
            const oldEngagement = await db.collection('engagement')
                .where('date', '<', cutoffStr)
                .get();
            
            oldEngagement.forEach(doc => {
                batch.delete(doc.ref);
            });
            
            // Clean up old daily stats
            const oldStats = await db.collection('daily_stats')
                .where('date', '<', cutoffStr)
                .get();
            
            oldStats.forEach(doc => {
                batch.delete(doc.ref);
            });
            
            await batch.commit();
            
            console.log(`Cleaned up data older than ${cutoffStr}`);
            return { success: true, deletedDocuments: oldPosts.size + oldEngagement.size + oldStats.size };
            
        } catch (error) {
            console.error('Error during cleanup:', error);
            throw error;
        }
    });

// Health check endpoint
exports.healthCheck = functions.https.onRequest(async (req, res) => {
    try {
        const healthDoc = await db.collection('health').doc('status').get();
        const health = healthDoc.exists ? healthDoc.data() : { status: 'unknown' };
        
        res.json({
            status: 'healthy',
            timestamp: new Date().toISOString(),
            health
        });
    } catch (error) {
        console.error('Health check failed:', error);
        res.status(500).json({ 
            status: 'unhealthy', 
            error: error.message,
            timestamp: new Date().toISOString()
        });
    }
});

// Helper function to trigger post action
async function triggerPostAction() {
    try {
        console.log('Sending post request to Render service...');
        
        const response = await axios.post(`${RENDER_URL}/run`, {
            action: 'post'
        }, {
            timeout: 60000, // 60 second timeout
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Post action completed:', response.data);
        return response.data;
        
    } catch (error) {
        console.error('Error triggering post action:', error);
        
        if (error.response) {
            console.error('Response data:', error.response.data);
            console.error('Response status:', error.response.status);
        }
        
        throw error;
    }
}

// Helper function to trigger engagement action
async function triggerEngagementAction() {
    try {
        console.log('Sending engagement request to Render service...');
        
        const response = await axios.post(`${RENDER_URL}/run`, {
            action: 'engage'
        }, {
            timeout: 300000, // 5 minute timeout for engagement
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Engagement action completed:', response.data);
        return response.data;
        
    } catch (error) {
        console.error('Error triggering engagement action:', error);
        
        if (error.response) {
            console.error('Response data:', error.response.data);
            console.error('Response status:', error.response.status);
        }
        
        throw error;
    }
}

// Error handling for all functions
exports.errorHandler = functions.runWith({
    timeoutSeconds: 540,
    memory: '256MB'
}).https.onRequest((req, res) => {
    res.status(404).json({ error: 'Function not found' });
});
