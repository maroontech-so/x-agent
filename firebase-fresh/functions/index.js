const functions = require('firebase-functions');
const admin = require('firebase-admin');
const axios = require('axios');

// Initialize Firebase Admin
admin.initializeApp();

const db = admin.firestore();
const RENDER_URL = process.env.RENDER_URL || 'https://your-app-name.onrender.com';

// Generate daily posting schedule
exports.generateDailySchedule = functions.pubsub
    .schedule('0 5 * * *')
    .timeZone('UTC')
    .onRun(async (context) => {
        try {
            console.log('Generating daily posting schedule...');
            
            const today = new Date().toISOString().split('T')[0];
            const schedule = [];
            
            // Posting windows (UTC)
            const windows = [
                { start: 7, end: 9 },   // 07:00-09:00
                { start: 11, end: 14 },  // 11:00-14:00
                { start: 18, end: 21 }   // 18:00-21:00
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
            
            // Schedule the actual posts
            for (let i = 0; i < schedule.length; i++) {
                const scheduledTime = new Date(schedule[i]);
                const now = new Date();
                const delayMs = scheduledTime.getTime() - now.getTime();
                
                if (delayMs > 0) {
                    setTimeout(async () => {
                        try {
                            console.log(`Triggering post ${i + 1} at ${schedule[i]}`);
                            await triggerPostAction();
                        } catch (error) {
                            console.error(`Error triggering post ${i + 1}:`, error);
                        }
                    }, delayMs);
                }
            }
            
            console.log(`Generated schedule for ${today}:`, schedule);
            return { success: true, schedule };
            
        } catch (error) {
            console.error('Error generating daily schedule:', error);
            return { success: false, error: error.message };
        }
    });

// Trigger engagement actions
exports.triggerEngagement = functions.pubsub
    .schedule('0 10,15,20 * * *')
    .timeZone('UTC')
    .onRun(async (context) => {
        try {
            console.log('Triggering engagement action...');
            
            // Randomly decide whether to run (70% chance)
            if (Math.random() < 0.7) {
                const result = await triggerEngagementAction();
                console.log('Engagement completed:', result);
                return result;
            } else {
                console.log('Skipping engagement (random choice)');
                return { success: true, action: 'skipped' };
            }
            
        } catch (error) {
            console.error('Error triggering engagement:', error);
            return { success: false, error: error.message };
        }
    });

// Manual post trigger
exports.manualPost = functions.https.onRequest(async (req, res) => {
    try {
        console.log('Manual post trigger received');
        
        const result = await triggerPostAction();
        res.status(200).json(result);
        
    } catch (error) {
        console.error('Error in manual post:', error);
        res.status(500).json({ success: false, error: error.message });
    }
});

// Manual engagement trigger
exports.manualEngagement = functions.https.onRequest(async (req, res) => {
    try {
        console.log('Manual engagement trigger received');
        
        const result = await triggerEngagementAction();
        res.status(200).json(result);
        
    } catch (error) {
        console.error('Error in manual engagement:', error);
        res.status(500).json({ success: false, error: error.message });
    }
});

// Cleanup old data (weekly)
exports.cleanupOldData = functions.pubsub
    .schedule('0 3 * * 0')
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
            
            // Clean up old engagement
            const oldEngagement = await db.collection('engagement')
                .where('date', '<', cutoffStr)
                .get();
            
            // Clean up old daily stats
            const oldStats = await db.collection('daily_stats')
                .where('date', '<', cutoffStr)
                .get();
            
            const batch = db.batch();
            let deletedCount = 0;
            
            oldPosts.forEach(doc => {
                batch.delete(doc.ref);
                deletedCount++;
            });
            
            oldEngagement.forEach(doc => {
                batch.delete(doc.ref);
                deletedCount++;
            });
            
            oldStats.forEach(doc => {
                batch.delete(doc.ref);
                deletedCount++;
            });
            
            await batch.commit();
            
            console.log(`Cleaned up ${deletedCount} documents older than ${cutoffStr}`);
            return { success: true, deletedCount };
            
        } catch (error) {
            console.error('Error during cleanup:', error);
            return { success: false, error: error.message };
        }
    });

// Health check endpoint
exports.healthCheck = functions.https.onRequest(async (req, res) => {
    try {
        console.log('Health check received');
        
        const healthDoc = await db.collection('health').doc('status').get();
        const health = healthDoc.exists ? healthDoc.data() : { status: 'unknown' };
        
        res.status(200).json({
            status: 'healthy',
            timestamp: new Date().toISOString(),
            health
        });
        
    } catch (error) {
        console.error('Error in health check:', error);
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
            timeout: 60000,
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Post action response:', response.data);
        return response.data;
        
    } catch (error) {
        console.error('Error triggering post action:', error);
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
            timeout: 300000, // 5 minutes for engagement
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        console.log('Engagement action response:', response.data);
        return response.data;
        
    } catch (error) {
        console.error('Error triggering engagement action:', error);
        throw error;
    }
}
