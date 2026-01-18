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
        
        # OAuth 2.0 credentials
        self.oauth2_client_id = os.getenv('OAUTH2_CLIENT_ID')
        self.oauth2_client_secret = os.getenv('OAUTH2_CLIENT_SECRET')
        
        if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
            raise ValueError("Missing X API credentials")
        
        # Try OAuth 2.0 first, fallback to OAuth 1.0a
        self.client = self._authenticate_oauth2() or self._authenticate_oauth1a()
        
    def _authenticate_oauth2(self):
        """Try OAuth 2.0 authentication first"""
        try:
            if self.oauth2_client_id and self.oauth2_client_secret:
                client = tweepy.Client(
                    bearer_token=self.bearer_token,
                    consumer_key=self.oauth2_client_id,
                    consumer_secret=self.oauth2_client_secret,
                    access_token=self.access_token,
                    access_token_secret=self.access_token_secret
                )
                # Test authentication
                try:
                    client.get_me()
                    logger.info("X API OAuth 2.0 authentication successful")
                    return client
                except:
                    logger.warning("OAuth 2.0 authentication failed, trying OAuth 1.0a")
                    return None
        except Exception as e:
            logger.warning(f"OAuth 2.0 setup failed: {e}")
            return None
    
    def _authenticate_oauth1a(self):
        """Fallback to OAuth 1.0a authentication"""
        try:
            auth = tweepy.OAuthHandler(self.api_key, self.api_secret)
            auth.set_access_token(self.access_token, self.access_token_secret)
            api = tweepy.API(auth, wait_on_rate_limit=True)
            
            # Test authentication
            api.verify_credentials()
            logger.info("X API OAuth 1.0a authentication successful")
            return api
        except Exception as e:
            logger.error(f"X API authentication failed: {e}")
            raise
    
    def post_tweet(self, text: str, media_path: Optional[str] = None) -> Dict[str, Any]:
        """Post tweet using available API"""
        try:
            # Try v2 API first (better for free tier)
            if hasattr(self.client, 'create_tweet'):
                try:
                    if media_path:
                        # Upload media first
                        media = self.client.media_upload(media_path)
                        response = self.client.create_tweet(
                            text=text,
                            media_ids=[media.media_id]
                        )
                    else:
                        response = self.client.create_tweet(text=text)
                    
                    return {
                        'success': True,
                        'tweet_id': response.data['id'],
                        'text': text,
                        'created_at': response.data.get('created_at', 'unknown'),
                        'api_version': 'v2'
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
                'created_at': tweet.created_at,
                'api_version': 'v1.1'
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
