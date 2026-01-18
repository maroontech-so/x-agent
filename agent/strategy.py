import random
import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class StrategyAgent:
    def __init__(self):
        self.content_types = [
            'prediction',
            'visual_breakdown', 
            'tool_insight',
            'opinion_cta'
        ]
        
        self.topics = [
            'agentic AI systems',
            'on-chain AI agents', 
            'Web3 development tools',
            'decentralized AI',
            'blockchain AI integration',
            'smart contract automation',
            'AI-powered DeFi',
            'autonomous agents',
            'Web3 infrastructure',
            'AI tokenization'
        ]
        
        self.posting_windows = [
            (7, 9),   # 07:00-09:00
            (11, 14),  # 11:00-14:00  
            (18, 21)   # 18:00-21:00
        ]
        
        # Track recent content to avoid repetition
        self.recent_content = []
        self.max_history = 30  # Keep track of last 30 days
    
    def decide_content_type(self, memory_data: Dict[str, Any] = None) -> str:
        """
        Decide what type of content to generate based on history and strategy.
        """
        try:
            # Get recent content history from memory if available
            if memory_data and 'recent_posts' in memory_data:
                recent_posts = memory_data['recent_posts'][-10:]  # Last 10 posts
                content_counts = {}
                
                for post in recent_posts:
                    content_type = post.get('content_type', 'unknown')
                    content_counts[content_type] = content_counts.get(content_type, 0) + 1
                
                # Find least used content type
                available_types = self.content_types.copy()
                
                # Remove types that were used too recently
                for content_type, count in content_counts.items():
                    if count >= 3:  # If used 3+ times in last 10 posts
                        if content_type in available_types:
                            available_types.remove(content_type)
                
                if available_types:
                    return random.choice(available_types)
            
            # Fallback to weighted random choice
            weights = {
                'prediction': 0.3,
                'visual_breakdown': 0.25,
                'tool_insight': 0.25,
                'opinion_cta': 0.2
            }
            
            return random.choices(
                self.content_types,
                weights=[weights[t] for t in self.content_types]
            )[0]
            
        except Exception as e:
            logger.error(f"Error deciding content type: {e}")
            return random.choice(self.content_types)
    
    def decide_topic(self, memory_data: Dict[str, Any] = None) -> str:
        """
        Decide what topic to focus on, avoiding recent repetition.
        """
        try:
            # Get recent topics from memory
            if memory_data and 'recent_posts' in memory_data:
                recent_posts = memory_data['recent_posts'][-5:]  # Last 5 posts
                recent_topics = [post.get('topic', '') for post in recent_posts]
                
                # Filter out recently used topics
                available_topics = [t for t in self.topics if t not in recent_topics]
                
                if available_topics:
                    return random.choice(available_topics)
            
            # Fallback to random choice
            return random.choice(self.topics)
            
        except Exception as e:
            logger.error(f"Error deciding topic: {e}")
            return random.choice(self.topics)
    
    def should_include_image(self, content_type: str, day_count: int) -> bool:
        """
        Decide if this post should include an image.
        At least 1 post per day should have an image.
        """
        try:
            # Visual breakdowns almost always have images
            if content_type == 'visual_breakdown':
                return True
            
            # 30% chance for other content types
            if random.random() < 0.3:
                return True
            
            # Ensure at least one image per day (this should be tracked at higher level)
            return False
            
        except Exception as e:
            logger.error(f"Error deciding image inclusion: {e}")
            return False
    
    def get_posting_schedule(self, date: datetime = None) -> List[datetime]:
        """
        Generate 4 random timestamps for posting on given date within posting windows.
        """
        try:
            if date is None:
                date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            
            schedule = []
            
            # Generate one post per window, plus one extra random
            windows = self.posting_windows.copy()
            random.shuffle(windows)
            
            for i, (start_hour, end_hour) in enumerate(windows[:3]):
                # Random time within window
                hour = random.randint(start_hour, end_hour - 1)
                minute = random.randint(0, 59)
                
                post_time = date.replace(hour=hour, minute=minute)
                schedule.append(post_time)
            
            # Fourth post in a random window
            extra_window = random.choice(self.posting_windows)
            hour = random.randint(extra_window[0], extra_window[1] - 1)
            minute = random.randint(0, 59)
            
            post_time = date.replace(hour=hour, minute=minute)
            schedule.append(post_time)
            
            # Sort chronologically
            schedule.sort()
            
            return schedule
            
        except Exception as e:
            logger.error(f"Error generating posting schedule: {e}")
            # Fallback to default times
            return [
                date.replace(hour=8, minute=30),
                date.replace(hour=12, minute=15),
                date.replace(hour=19, minute=45),
                date.replace(hour=20, minute=30)
            ]
    
    def validate_content_strategy(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate that content follows strategy guidelines.
        """
        issues = []
        
        # Check content type
        content_type = content_data.get('content_type', '')
        if content_type not in self.content_types:
            issues.append(f"Invalid content type: {content_type}")
        
        # Check topic
        topic = content_data.get('topic', '')
        if not any(keyword in topic.lower() for keyword in ['ai', 'web3', 'blockchain', 'decentralized']):
            issues.append("Topic not in AI/Web3 domain")
        
        # Check text content
        text = content_data.get('text', '')
        if len(text) > 280:
            issues.append(f"Text too long: {len(text)} characters")
        
        if len(text) < 50:
            issues.append(f"Text too short: {len(text)} characters")
        
        # Check for forbidden content
        forbidden = ['gm', 'gn', 'good morning', 'good night', 'motivational', 'inspire']
        if any(word in text.lower() for word in forbidden):
            issues.append("Contains forbidden content")
        
        # Check hashtag count
        hashtag_count = text.count('#')
        if hashtag_count > 2:
            issues.append(f"Too many hashtags: {hashtag_count}")
        
        # Check for CTA in opinion posts
        if content_type == 'opinion_cta' and not any(word in text.lower() for word in ['what', 'how', 'should', 'think', 'consider']):
            issues.append("Opinion CTA post missing call to action")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'score': max(0, 100 - len(issues) * 10)
        }
    
    def get_engagement_targets(self) -> Dict[str, int]:
        """
        Get daily engagement targets.
        """
        return {
            'replies_min': 20,
            'replies_max': 25,
            'likes_min': 80,
            'likes_max': 100
        }
    
    def get_search_query(self) -> str:
        """
        Get search query for finding engagement targets.
        """
        queries = [
            "(agentic AI OR on-chain agents OR Web3 tools) -is:retweet",
            "(decentralized AI OR blockchain AI) -is:retweet lang:en",
            "(AI DeFi OR autonomous agents) -is:retweet lang:en",
            "(Web3 development OR smart contract AI) -is:retweet lang:en"
        ]
        
        return random.choice(queries)
    
    def should_delay_action(self) -> int:
        """
        Get random delay between actions (45-180 seconds).
        """
        return random.randint(45, 180)
    
    def is_within_posting_window(self, current_time: datetime = None) -> bool:
        """
        Check if current time is within a posting window.
        """
        if current_time is None:
            current_time = datetime.now()
        
        current_hour = current_time.hour
        
        for start_hour, end_hour in self.posting_windows:
            if start_hour <= current_hour < end_hour:
                return True
        
        return False
