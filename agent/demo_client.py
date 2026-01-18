import os
from typing import Optional, Dict, Any
import logging
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class DemoXClient:
    """Demo mode X client - simulates all functionality without API calls"""
    
    def __init__(self):
        self.demo_posts = []
        self.demo_engagement = []
        self.demo_mode = True
        logger.info("Demo X Client initialized - simulating all X functionality")
    
    def post_tweet(self, text: str, media_path: Optional[str] = None) -> Dict[str, Any]:
        """Simulate posting a tweet"""
        try:
            # Simulate post creation
            post_id = f"demo_{len(self.demo_posts) + 1}_{datetime.now().strftime('%H%M%S')}"
            
            post_data = {
                'success': True,
                'tweet_id': post_id,
                'text': text,
                'created_at': datetime.now().isoformat(),
                'platform': 'demo_x',
                'has_media': media_path is not None,
                'character_count': len(text),
                'hashtags': len([tag for tag in text.split() if tag.startswith('#')])
            }
            
            # Store in demo memory
            self.demo_posts.append(post_data)
            
            # Log the simulated post
            logger.info(f"🐦 DEMO POST CREATED:")
            logger.info(f"   ID: {post_id}")
            logger.info(f"   Text: {text[:100]}{'...' if len(text) > 100 else ''}")
            if media_path:
                logger.info(f"   Media: {media_path}")
            logger.info(f"   Time: {post_data['created_at']}")
            
            return post_data
            
        except Exception as e:
            logger.error(f"Failed to create demo post: {e}")
            return {'success': False, 'error': str(e)}
    
    def search_tweets(self, query: str, count: int = 20) -> list:
        """Simulate searching for tweets"""
        try:
            # Generate demo search results
            demo_results = []
            
            for i in range(min(count, 5)):  # Limit to 5 for demo
                result = {
                    'id': f"demo_search_{i+1}",
                    'text': f"Demo tweet about {query} - result #{i+1}",
                    'user': {
                        'screen_name': f"demo_user_{i+1}",
                        'name': f"Demo User {i+1}",
                        'followers_count': 1000 * (i + 1)
                    },
                    'created_at': datetime.now().isoformat(),
                    'retweet_count': i * 10,
                    'favorite_count': i * 25,
                    'reply_count': i * 5
                }
                demo_results.append(result)
            
            logger.info(f"🔍 DEMO SEARCH: Found {len(demo_results)} results for '{query}'")
            return demo_results
            
        except Exception as e:
            logger.error(f"Failed to search demo tweets: {e}")
            return []
    
    def reply_to_tweet(self, tweet_id: str, text: str) -> Dict[str, Any]:
        """Simulate replying to a tweet"""
        try:
            reply_id = f"demo_reply_{len(self.demo_engagement) + 1}_{datetime.now().strftime('%H%M%S')}"
            
            reply_data = {
                'success': True,
                'reply_id': reply_id,
                'parent_tweet_id': tweet_id,
                'text': text,
                'created_at': datetime.now().isoformat(),
                'platform': 'demo_x',
                'action': 'reply'
            }
            
            self.demo_engagement.append(reply_data)
            
            logger.info(f"💬 DEMO REPLY CREATED:")
            logger.info(f"   Reply ID: {reply_id}")
            logger.info(f"   To: {tweet_id}")
            logger.info(f"   Text: {text[:100]}{'...' if len(text) > 100 else ''}")
            
            return reply_data
            
        except Exception as e:
            logger.error(f"Failed to create demo reply: {e}")
            return {'success': False, 'error': str(e)}
    
    def like_tweet(self, tweet_id: str) -> Dict[str, Any]:
        """Simulate liking a tweet"""
        try:
            like_data = {
                'success': True,
                'tweet_id': tweet_id,
                'created_at': datetime.now().isoformat(),
                'platform': 'demo_x',
                'action': 'like'
            }
            
            self.demo_engagement.append(like_data)
            
            logger.info(f"❤️  DEMO LIKE: Liked tweet {tweet_id}")
            
            return like_data
            
        except Exception as e:
            logger.error(f"Failed to create demo like: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_demo_stats(self) -> Dict[str, Any]:
        """Get demo statistics"""
        return {
            'total_posts': len(self.demo_posts),
            'total_engagement': len(self.demo_engagement),
            'platform': 'demo_x',
            'mode': 'simulation',
            'last_activity': datetime.now().isoformat(),
            'posts_with_media': len([p for p in self.demo_posts if p.get('has_media')]),
            'total_replies': len([e for e in self.demo_engagement if e.get('action') == 'reply']),
            'total_likes': len([e for e in self.demo_engagement if e.get('action') == 'like'])
        }
    
    def print_demo_summary(self):
        """Print a summary of all demo activity"""
        stats = self.get_demo_stats()
        
        print("\n" + "="*60)
        print("🐦 DEMO X AGENT SUMMARY")
        print("="*60)
        print(f"📊 Total Posts: {stats['total_posts']}")
        print(f"💬 Total Replies: {stats['total_replies']}")
        print(f"❤️  Total Likes: {stats['total_likes']}")
        print(f"🖼️  Posts with Media: {stats['posts_with_media']}")
        print(f"🕐 Last Activity: {stats['last_activity']}")
        print(f"🎯 Mode: {stats['mode']}")
        
        if self.demo_posts:
            print("\n📝 Recent Posts:")
            for i, post in enumerate(self.demo_posts[-3:], 1):
                print(f"   {i}. {post['text'][:60]}...")
        
        print("="*60)
