import random
import time
import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta

from .x_client import XClient
from .text_agent import TextAgent
from .strategy import StrategyAgent

logger = logging.getLogger(__name__)

class EngagementAgent:
    def __init__(self, x_client: XClient, text_agent: TextAgent, strategy: StrategyAgent):
        self.x_client = x_client
        self.text_agent = text_agent
        self.strategy = strategy
        
        self.daily_targets = self.strategy.get_engagement_targets()
        
    def execute_daily_engagement(self, memory_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute daily engagement routine: replies and likes.
        """
        try:
            results = {
                'replies': {'attempted': 0, 'successful': 0, 'failed': 0, 'details': []},
                'likes': {'attempted': 0, 'successful': 0, 'failed': 0, 'details': []},
                'total_time': 0
            }
            
            start_time = time.time()
            
            # Check daily limits from memory
            if memory_data:
                daily_stats = memory_data.get('daily_stats', {})
                today = datetime.now().strftime('%Y-%m-%d')
                
                if daily_stats.get('date') == today:
                    # Already did some engagement today, adjust targets
                    replies_done = daily_stats.get('replies', 0)
                    likes_done = daily_stats.get('likes', 0)
                    
                    self.daily_targets['replies_min'] = max(0, self.daily_targets['replies_min'] - replies_done)
                    self.daily_targets['replies_max'] = max(0, self.daily_targets['replies_max'] - replies_done)
                    self.daily_targets['likes_min'] = max(0, self.daily_targets['likes_min'] - likes_done)
                    self.daily_targets['likes_max'] = max(0, self.daily_targets['likes_max'] - likes_done)
            
            # Execute replies
            reply_target = random.randint(self.daily_targets['replies_min'], self.daily_targets['replies_max'])
            if reply_target > 0:
                reply_results = self._execute_replies(reply_target, memory_data)
                results['replies'] = reply_results
            
            # Random delay between reply and like sessions
            delay = self.strategy.should_delay_action()
            time.sleep(delay)
            
            # Execute likes
            like_target = random.randint(self.daily_targets['likes_min'], self.daily_targets['likes_max'])
            if like_target > 0:
                like_results = self._execute_likes(like_target, memory_data)
                results['likes'] = like_results
            
            results['total_time'] = time.time() - start_time
            
            logger.info(f"Engagement completed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error in daily engagement: {e}")
            return {'success': False, 'error': str(e)}
    
    def _execute_replies(self, target_count: int, memory_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute reply engagement.
        """
        results = {'attempted': 0, 'successful': 0, 'failed': 0, 'details': []}
        
        try:
            # Get tweets to reply to
            search_query = self.strategy.get_search_query()
            tweets = self.x_client.search_tweets(search_query, count=target_count * 2)  # Get more to filter
            
            # Filter out already replied tweets
            if memory_data and 'replied_tweets' in memory_data:
                replied_ids = set(memory_data['replied_tweets'][-50:])  # Last 50 replied tweets
                tweets = [t for t in tweets if t['id'] not in replied_ids]
            
            # Filter out own tweets
            tweets = [t for t in tweets if t['author'] != self._get_own_username()]
            
            # Limit to target count
            tweets = tweets[:target_count]
            
            for tweet in tweets:
                try:
                    results['attempted'] += 1
                    
                    # Generate reply
                    reply_result = self.text_agent.generate_reply(tweet['text'])
                    
                    if not reply_result['success']:
                        results['failed'] += 1
                        results['details'].append({
                            'tweet_id': tweet['id'],
                            'error': 'Failed to generate reply'
                        })
                        continue
                    
                    # Post reply
                    post_result = self.x_client.reply_to_tweet(tweet['id'], reply_result['text'])
                    
                    if post_result['success']:
                        results['successful'] += 1
                        results['details'].append({
                            'tweet_id': tweet['id'],
                            'reply_id': post_result['tweet_id'],
                            'reply_text': reply_result['text']
                        })
                        
                        # Random delay between replies
                        delay = self.strategy.should_delay_action()
                        time.sleep(delay)
                    else:
                        results['failed'] += 1
                        results['details'].append({
                            'tweet_id': tweet['id'],
                            'error': post_result.get('error', 'Unknown error')
                        })
                
                except Exception as e:
                    results['failed'] += 1
                    results['details'].append({
                        'tweet_id': tweet.get('id', 'unknown'),
                        'error': str(e)
                    })
                    
                    # Continue with next tweet
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error in reply execution: {e}")
            results['error'] = str(e)
            return results
    
    def _execute_likes(self, target_count: int, memory_data: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Execute like engagement.
        """
        results = {'attempted': 0, 'successful': 0, 'failed': 0, 'details': []}
        
        try:
            # Get tweets to like
            search_query = self.strategy.get_search_query()
            tweets = self.x_client.search_tweets(search_query, count=target_count * 2)
            
            # Filter out already liked tweets
            if memory_data and 'liked_tweets' in memory_data:
                liked_ids = set(memory_data['liked_tweets'][-100:])  # Last 100 liked tweets
                tweets = [t for t in tweets if t['id'] not in liked_ids]
            
            # Filter out own tweets
            tweets = [t for t in tweets if t['author'] != self._get_own_username()]
            
            # Limit to target count
            tweets = tweets[:target_count]
            
            for tweet in tweets:
                try:
                    results['attempted'] += 1
                    
                    # Like tweet
                    like_result = self.x_client.like_tweet(tweet['id'])
                    
                    if like_result['success']:
                        results['successful'] += 1
                        results['details'].append({
                            'tweet_id': tweet['id'],
                            'author': tweet['author']
                        })
                        
                        # Random delay between likes
                        delay = self.strategy.should_delay_action()
                        time.sleep(delay)
                    else:
                        results['failed'] += 1
                        results['details'].append({
                            'tweet_id': tweet['id'],
                            'error': like_result.get('error', 'Unknown error')
                        })
                
                except Exception as e:
                    results['failed'] += 1
                    results['details'].append({
                        'tweet_id': tweet.get('id', 'unknown'),
                        'error': str(e)
                    })
                    
                    continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error in like execution: {e}")
            results['error'] = str(e)
            return results
    
    def _get_own_username(self) -> str:
        """
        Get own Twitter username to avoid self-engagement.
        """
        try:
            # This would need to be implemented based on X API
            # For now, return a placeholder
            return "own_username"
        except Exception:
            return "own_username"
    
    def should_skip_tweet(self, tweet: Dict[str, Any], memory_data: Dict[str, Any] = None) -> bool:
        """
        Decide if a tweet should be skipped for engagement.
        """
        try:
            # Skip if already engaged
            if memory_data:
                replied_ids = set(memory_data.get('replied_tweets', []))
                liked_ids = set(memory_data.get('liked_tweets', []))
                
                if tweet['id'] in replied_ids or tweet['id'] in liked_ids:
                    return True
            
            # Skip if it's a reply (to avoid deep threads)
            if tweet['text'].startswith('@'):
                return True
            
            # Skip if it contains spam indicators
            spam_indicators = ['follow me', 'click here', 'link in bio', '🚀', 'moon']
            text_lower = tweet['text'].lower()
            
            if any(indicator in text_lower for indicator in spam_indicators):
                return True
            
            # Skip if account looks like a bot
            if self._is_likely_bot(tweet):
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking tweet: {e}")
            return True  # Skip on error
    
    def _is_likely_bot(self, tweet: Dict[str, Any]) -> bool:
        """
        Simple heuristic to detect likely bot accounts.
        """
        try:
            text = tweet['text'].lower()
            
            # Check for bot-like patterns
            bot_patterns = [
                'daily digest',
                'automated',
                'bot posting',
                'scheduled',
                '🤖'
            ]
            
            return any(pattern in text for pattern in bot_patterns)
            
        except Exception:
            return False
    
    def get_engagement_summary(self, results: Dict[str, Any]) -> str:
        """
        Generate a summary of engagement results.
        """
        try:
            summary = []
            
            if 'replies' in results:
                reply_data = results['replies']
                summary.append(f"Replies: {reply_data['successful']}/{reply_data['attempted']} successful")
            
            if 'likes' in results:
                like_data = results['likes']
                summary.append(f"Likes: {like_data['successful']}/{like_data['attempted']} successful")
            
            if 'total_time' in results:
                summary.append(f"Total time: {results['total_time']:.1f}s")
            
            return " | ".join(summary)
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return "Engagement completed"
