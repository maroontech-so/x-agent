import tweepy
import os
from typing import Optional, Dict, Any
import logging
import requests
import json

logger = logging.getLogger(__name__)

class XClient:
    def __init__(self):
        self.api_key = os.getenv('X_API_KEY')
        self.api_secret = os.getenv('X_API_SECRET')
        self.access_token = os.getenv('X_ACCESS_TOKEN')
        self.access_token_secret = os.getenv('X_ACCESS_SECRET')
        self.bearer_token = os.getenv('X_BEARER_TOKEN')
        
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            raise ValueError("Missing X API credentials")
        
        self.client = self._authenticate()
        self.v2_client = self._authenticate_v2()
    
    def _authenticate(self):
        try:
            auth = tweepy.OAuthHandler(self.api_key, self.api_secret)
            auth.set_access_token(self.access_token, self.access_token_secret)
            api = tweepy.API(auth, wait_on_rate_limit=True)
            
            # Test authentication
            api.verify_credentials()
            logger.info("X API authentication successful")
            return api
        except Exception as e:
            logger.error(f"X API authentication failed: {e}")
            raise
    
    def _authenticate_v2(self):
        """Initialize v2 client with bearer token"""
        try:
            if self.bearer_token:
                return tweepy.Client(bearer_token=self.bearer_token)
            else:
                logger.warning("No Bearer token found, v2 features limited")
                return None
        except Exception as e:
            logger.error(f"X API v2 authentication failed: {e}")
            return None
    
    def post_tweet(self, text: str, media_path: Optional[str] = None) -> Dict[str, Any]:
        """Try v2 API first, fallback to v1.1"""
        try:
            # Try v2 API first (better for free tier)
            if self.v2_client and self.access_token and self.access_token_secret:
                try:
                    # Create client with OAuth 1.0a for posting
                    v2_client = tweepy.Client(
                        consumer_key=self.api_key,
                        consumer_secret=self.api_secret,
                        access_token=self.access_token,
                        access_token_secret=self.access_token_secret
                    )
                    
                    if media_path:
                        # Upload media first
                        media = self.client.media_upload(media_path)
                        response = v2_client.create_tweet(
                            text=text,
                            media_ids=[media.media_id]
                        )
                    else:
                        response = v2_client.create_tweet(text=text)
                    
                    return {
                        'success': True,
                        'tweet_id': response.data['id'],
                        'text': text,
                        'created_at': response.data.get('created_at', 'unknown')
                    }
                except Exception as v2_error:
                    logger.warning(f"v2 API failed, trying v1.1: {v2_error}")
            
            # Fallback to v1.1 API
            if media_path:
                media = self.client.media_upload(media_path)
                tweet = self.client.update_status(text, media_ids=[media.media_id])
            else:
                tweet = self.client.update_status(text)
            
            return {
                'success': True,
                'tweet_id': tweet.id,
                'text': tweet.text,
                'created_at': tweet.created_at
            }
            
        except Exception as e:
            logger.error(f"Failed to post tweet: {e}")
            return {'success': False, 'error': str(e)}
    
    def search_tweets(self, query: str, count: int = 20) -> list:
        try:
            tweets = tweepy.Cursor(
                self.client.search_tweets,
                q=query,
                result_type='recent',
                tweet_mode='extended',
                lang='en'
            ).items(count)
            
            return [
                {
                    'id': tweet.id,
                    'text': tweet.full_text,
                    'author': tweet.user.screen_name,
                    'created_at': tweet.created_at
                }
                for tweet in tweets
            ]
        except Exception as e:
            logger.error(f"Failed to search tweets: {e}")
            return []
    
    def reply_to_tweet(self, tweet_id: int, text: str) -> Dict[str, Any]:
        try:
            tweet = self.client.update_status(
                text,
                in_reply_to_status_id=tweet_id,
                auto_populate_reply_metadata=True
            )
            
            return {
                'success': True,
                'tweet_id': tweet.id,
                'text': tweet.text,
                'reply_to': tweet_id
            }
        except Exception as e:
            logger.error(f"Failed to reply to tweet {tweet_id}: {e}")
            return {'success': False, 'error': str(e)}
    
    def like_tweet(self, tweet_id: int) -> Dict[str, Any]:
        try:
            self.client.create_favorite(tweet_id)
            return {'success': True, 'tweet_id': tweet_id}
        except Exception as e:
            logger.error(f"Failed to like tweet {tweet_id}: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_user_timeline(self, count: int = 10) -> list:
        try:
            tweets = self.client.home_timeline(count=count, tweet_mode='extended')
            return [
                {
                    'id': tweet.id,
                    'text': tweet.full_text,
                    'author': tweet.user.screen_name,
                    'created_at': tweet.created_at
                }
                for tweet in tweets
            ]
        except Exception as e:
            logger.error(f"Failed to get user timeline: {e}")
            return []
