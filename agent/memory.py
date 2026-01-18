import firebase_admin
from firebase_admin import credentials, firestore
import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import hashlib

logger = logging.getLogger(__name__)

class MemoryManager:
    def __init__(self):
        self.project_id = os.getenv('FIREBASE_PROJECT_ID')
        if not self.project_id:
            raise ValueError("FIREBASE_PROJECT_ID environment variable is required")
        
        try:
            # Initialize Firebase Admin SDK
            if not firebase_admin._apps:
                # Try to initialize with default credentials first
                try:
                    firebase_admin.initialize_app(
                        options={'projectId': self.project_id}
                    )
                except Exception:
                    # If that fails, try with application default credentials
                    cred = credentials.ApplicationDefault()
                    firebase_admin.initialize_app(
                        credential=cred,
                        options={'projectId': self.project_id}
                    )
            
            self.db = firestore.client()
            logger.info("Firebase Firestore initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Firebase: {e}")
            # Don't raise error, allow app to continue in test mode
            self.db = None
    
    def store_post(self, post_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store a posted tweet in memory.
        """
        if not self.db:
            logger.warning("Firebase not available, skipping post storage")
            return {'success': True, 'message': 'Firebase not available'}
            
        try:
            # Create document ID from tweet ID
            tweet_id = post_data.get('tweet_id')
            if not tweet_id:
                return {'success': False, 'error': 'Missing tweet_id'}
            
            # Add metadata
            post_data['created_at'] = firestore.SERVER_TIMESTAMP
            post_data['date'] = datetime.now().strftime('%Y-%m-%d')
            
            # Create content hash for duplicate detection
            content_hash = self._create_content_hash(post_data.get('text', ''))
            post_data['content_hash'] = content_hash
            
            # Store in posts collection
            doc_ref = self.db.collection('posts').document(str(tweet_id))
            doc_ref.set(post_data)
            
            # Update daily stats
            self._update_daily_stats('posts', 1)
            
            logger.info(f"Stored post {tweet_id} in memory")
            return {'success': True, 'tweet_id': tweet_id}
            
        except Exception as e:
            logger.error(f"Failed to store post: {e}")
            return {'success': False, 'error': str(e)}
    
    def store_engagement(self, engagement_type: str, engagement_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store engagement action (reply or like) in memory.
        """
        try:
            engagement_data['type'] = engagement_type
            engagement_data['created_at'] = firestore.SERVER_TIMESTAMP
            engagement_data['date'] = datetime.now().strftime('%Y-%m-%d')
            
            # Store in engagement collection
            doc_ref = self.db.collection('engagement').add(engagement_data)
            
            # Update daily stats
            self._update_daily_stats(engagement_type, 1)
            
            logger.info(f"Stored {engagement_type} engagement")
            return {'success': True, 'doc_id': doc_ref[1].id}
            
        except Exception as e:
            logger.error(f"Failed to store engagement: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_recent_posts(self, limit: int = 30) -> List[Dict[str, Any]]:
        """
        Get recent posts for content strategy decisions.
        """
        try:
            posts_ref = self.db.collection('posts').order_by(
                'created_at', direction=firestore.DESCENDING
            ).limit(limit)
            
            posts = []
            for doc in posts_ref.stream():
                post_data = doc.to_dict()
                post_data['id'] = doc.id
                posts.append(post_data)
            
            return posts
            
        except Exception as e:
            logger.error(f"Failed to get recent posts: {e}")
            return []
    
    def get_recent_engagement(self, engagement_type: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent engagement actions.
        """
        try:
            query = self.db.collection('engagement').order_by(
                'created_at', direction=firestore.DESCENDING
            ).limit(limit)
            
            if engagement_type:
                query = query.where('type', '==', engagement_type)
            
            engagements = []
            for doc in query.stream():
                engagement_data = doc.to_dict()
                engagement_data['id'] = doc.id
                engagements.append(engagement_data)
            
            return engagements
            
        except Exception as e:
            logger.error(f"Failed to get recent engagement: {e}")
            return []
    
    def get_daily_stats(self, date: str = None) -> Dict[str, Any]:
        """
        Get daily statistics for given date.
        """
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
            
            doc_ref = self.db.collection('daily_stats').document(date)
            doc = doc_ref.get()
            
            if doc.exists:
                return doc.to_dict()
            else:
                return {
                    'date': date,
                    'posts': 0,
                    'replies': 0,
                    'likes': 0,
                    'created_at': firestore.SERVER_TIMESTAMP
                }
                
        except Exception as e:
            logger.error(f"Failed to get daily stats: {e}")
            return {}
    
    def get_memory_data(self) -> Dict[str, Any]:
        """
        Get comprehensive memory data for strategy decisions.
        """
        if not self.db:
            return {
                'recent_posts': [],
                'replied_tweets': [],
                'liked_tweets': [],
                'daily_stats': {},
                'content_hashes': []
            }
            
        try:
            return {
                'recent_posts': self.get_recent_posts(30),
                'replied_tweets': [e['target_tweet_id'] for e in self.get_recent_engagement('replies', 50)],
                'liked_tweets': [e['target_tweet_id'] for e in self.get_recent_engagement('likes', 100)],
                'daily_stats': self.get_daily_stats(),
                'content_hashes': [p.get('content_hash', '') for p in self.get_recent_posts(30)]
            }
            
        except Exception as e:
            logger.error(f"Failed to get memory data: {e}")
            return {}
    
    def is_duplicate_content(self, text: str) -> bool:
        """
        Check if content is duplicate of recent posts.
        """
        try:
            content_hash = self._create_content_hash(text)
            recent_posts = self.get_recent_posts(30)
            
            recent_hashes = [p.get('content_hash', '') for p in recent_posts]
            return content_hash in recent_hashes
            
        except Exception as e:
            logger.error(f"Failed to check duplicate content: {e}")
            return False
    
    def has_replied_to_tweet(self, tweet_id: int) -> bool:
        """
        Check if we've already replied to a specific tweet.
        """
        try:
            replies = self.get_recent_engagement('replies', 100)
            replied_ids = [r.get('target_tweet_id') for r in replies]
            return tweet_id in replied_ids
            
        except Exception as e:
            logger.error(f"Failed to check replied tweets: {e}")
            return False
    
    def has_liked_tweet(self, tweet_id: int) -> bool:
        """
        Check if we've already liked a specific tweet.
        """
        try:
            likes = self.get_recent_engagement('likes', 100)
            liked_ids = [l.get('target_tweet_id') for l in likes]
            return tweet_id in liked_ids
            
        except Exception as e:
            logger.error(f"Failed to check liked tweets: {e}")
            return False
    
    def store_schedule(self, date: str, schedule: List[datetime]) -> Dict[str, Any]:
        """
        Store posting schedule for a given date.
        """
        try:
            schedule_data = {
                'date': date,
                'timestamps': [ts.isoformat() for ts in schedule],
                'created_at': firestore.SERVER_TIMESTAMP
            }
            
            doc_ref = self.db.collection('schedules').document(date)
            doc_ref.set(schedule_data)
            
            return {'success': True, 'date': date}
            
        except Exception as e:
            logger.error(f"Failed to store schedule: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_schedule(self, date: str = None) -> List[datetime]:
        """
        Get posting schedule for given date.
        """
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
            
            doc_ref = self.db.collection('schedules').document(date)
            doc = doc_ref.get()
            
            if doc.exists:
                schedule_data = doc.to_dict()
                timestamps = schedule_data.get('timestamps', [])
                
                # Convert ISO strings back to datetime objects
                return [datetime.fromisoformat(ts.replace('Z', '+00:00')) for ts in timestamps]
            else:
                return []
                
        except Exception as e:
            logger.error(f"Failed to get schedule: {e}")
            return []
    
    def cleanup_old_data(self, days_to_keep: int = 30):
        """
        Clean up old data to save storage and costs.
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days_to_keep)
            cutoff_str = cutoff_date.strftime('%Y-%m-%d')
            
            # Clean up old posts
            old_posts = self.db.collection('posts').where(
                'date', '<', cutoff_str
            ).get()
            
            for doc in old_posts:
                doc.reference.delete()
            
            # Clean up old engagement
            old_engagement = self.db.collection('engagement').where(
                'date', '<', cutoff_str
            ).get()
            
            for doc in old_engagement:
                doc.reference.delete()
            
            # Clean up old daily stats
            old_stats = self.db.collection('daily_stats').where(
                'date', '<', cutoff_str
            ).get()
            
            for doc in old_stats:
                doc.reference.delete()
            
            logger.info(f"Cleaned up data older than {days_to_keep} days")
            return {'success': True}
            
        except Exception as e:
            logger.error(f"Failed to cleanup old data: {e}")
            return {'success': False, 'error': str(e)}
    
    def _update_daily_stats(self, action_type: str, increment: int = 1):
        """
        Update daily statistics.
        """
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            doc_ref = self.db.collection('daily_stats').document(today)
            
            # Use transaction to safely increment
            transaction = self.db.transaction()
            
            @firestore.transactional
            def update_stats(transaction, doc_ref):
                doc = doc_ref.get(transaction=transaction)
                
                if doc.exists:
                    data = doc.to_dict()
                else:
                    data = {
                        'date': today,
                        'posts': 0,
                        'replies': 0,
                        'likes': 0,
                        'created_at': firestore.SERVER_TIMESTAMP
                    }
                
                data[action_type] = data.get(action_type, 0) + increment
                transaction.set(doc_ref, data)
            
            update_stats(transaction, doc_ref)
            
        except Exception as e:
            logger.error(f"Failed to update daily stats: {e}")
    
    def _create_content_hash(self, text: str) -> str:
        """
        Create hash of text content for duplicate detection.
        """
        # Normalize text (remove extra whitespace, lowercase)
        normalized = ' '.join(text.lower().split())
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def get_system_health(self) -> Dict[str, Any]:
        """
        Get system health metrics.
        """
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            daily_stats = self.get_daily_stats(today)
            
            # Get recent activity
            recent_posts = len(self.get_recent_posts(7))
            recent_engagement = len(self.get_recent_engagement(limit=200))
            
            return {
                'daily_posts': daily_stats.get('posts', 0),
                'daily_replies': daily_stats.get('replies', 0),
                'daily_likes': daily_stats.get('likes', 0),
                'weekly_posts': recent_posts,
                'weekly_engagement': recent_engagement,
                'last_updated': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get system health: {e}")
            return {'error': str(e)}
