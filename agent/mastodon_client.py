import requests
import os
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class MastodonClient:
    """Free alternative to X API - Mastodon integration"""
    
    def __init__(self):
        # Using a public Mastodon instance (mastodon.social)
        self.instance_url = "https://mastodon.social"
        self.access_token = os.getenv('MASTODON_ACCESS_TOKEN')
        
        if not self.access_token:
            # Create a simple access token for testing
            logger.warning("No Mastodon token found, using demo mode")
            self.access_token = None
    
    def authenticate(self) -> bool:
        """Test Mastodon authentication"""
        if not self.access_token:
            logger.info("Mastodon running in demo mode")
            return True
        
        try:
            response = requests.get(
                f"{self.instance_url}/api/v1/accounts/verify_credentials",
                headers={"Authorization": f"Bearer {self.access_token}"}
            )
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Mastodon auth failed: {e}")
            return False
    
    def post_toot(self, text: str, media_path: Optional[str] = None) -> Dict[str, Any]:
        """Post a toot (Mastodon equivalent of tweet)"""
        try:
            if not self.access_token:
                # Demo mode - simulate successful post
                logger.info(f"DEMO: Would post toot: {text[:50]}...")
                return {
                    'success': True,
                    'post_id': 'demo_' + str(hash(text))[:8],
                    'text': text,
                    'platform': 'mastodon_demo',
                    'created_at': 'demo_timestamp'
                }
            
            headers = {"Authorization": f"Bearer {self.access_token}"}
            
            # Upload media if provided
            media_id = None
            if media_path:
                with open(media_path, 'rb') as media_file:
                    media_response = requests.post(
                        f"{self.instance_url}/api/v2/media",
                        headers=headers,
                        files={"file": media_file}
                    )
                    if media_response.status_code == 200:
                        media_id = media_response.json()['id']
            
            # Create toot
            data = {"status": text}
            if media_id:
                data["media_ids[]"] = media_id
            
            response = requests.post(
                f"{self.instance_url}/api/v1/statuses",
                headers=headers,
                data=data
            )
            
            if response.status_code == 200:
                toot_data = response.json()
                return {
                    'success': True,
                    'post_id': toot_data['id'],
                    'text': toot_data['content'],
                    'platform': 'mastodon',
                    'created_at': toot_data['created_at']
                }
            else:
                return {
                    'success': False,
                    'error': f"Mastodon API error: {response.status_code}"
                }
                
        except Exception as e:
            logger.error(f"Failed to post toot: {e}")
            return {'success': False, 'error': str(e)}
    
    def search_toots(self, query: str, count: int = 20) -> list:
        """Search for toots"""
        try:
            if not self.access_token:
                # Demo mode - return mock results
                return [
                    {
                        'id': 'demo_1',
                        'content': f'Demo toot about {query}',
                        'account': {'username': 'demo_user'},
                        'created_at': '2024-01-01T00:00:00Z'
                    }
                ]
            
            response = requests.get(
                f"{self.instance_url}/api/v2/search",
                headers={"Authorization": f"Bearer {self.access_token}"},
                params={"q": query, "type": "statuses", "limit": count}
            )
            
            if response.status_code == 200:
                return response.json().get('statuses', [])
            else:
                return []
                
        except Exception as e:
            logger.error(f"Failed to search toots: {e}")
            return []
    
    def like_toot(self, toot_id: str) -> Dict[str, Any]:
        """Like a toot"""
        try:
            if not self.access_token:
                # Demo mode
                return {'success': True, 'action': 'like_demo'}
            
            response = requests.post(
                f"{self.instance_url}/api/v1/statuses/{toot_id}/favourite",
                headers={"Authorization": f"Bearer {self.access_token}"}
            )
            
            return {
                'success': response.status_code == 200,
                'action': 'like',
                'toot_id': toot_id
            }
            
        except Exception as e:
            logger.error(f"Failed to like toot: {e}")
            return {'success': False, 'error': str(e)}
