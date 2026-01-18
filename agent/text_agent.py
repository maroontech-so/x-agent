import google.generativeai as genai
import os
import random
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

class TextAgent:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-3-flash-preview')
        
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
    
    def generate_post(self, content_type: str = None, topic: str = None) -> Dict[str, Any]:
        try:
            if not content_type:
                content_type = random.choice(self.content_types)
            
            if not topic:
                topic = random.choice(self.topics)
            
            prompt = self._build_prompt(content_type, topic)
            
            response = self.model.generate_content(prompt)
            
            if response.text:
                text = self._clean_text(response.text)
                
                # Validate length
                if len(text) > 280:
                    text = text[:277] + "..."
                
                return {
                    'success': True,
                    'text': text,
                    'content_type': content_type,
                    'topic': topic,
                    'character_count': len(text)
                }
            else:
                return {'success': False, 'error': 'No text generated'}
                
        except Exception as e:
            logger.error(f"Failed to generate text: {e}")
            return {'success': False, 'error': str(e)}
    
    def generate_reply(self, original_tweet: str) -> Dict[str, Any]:
        try:
            prompt = f"""
You are an AI/Web3 builder replying to this tweet: "{original_tweet}"

Reply guidelines:
- Add new insight or contrarian take
- 1-2 sentences maximum
- No hashtags
- Confident, concise tone
- Stay within AI/Web3 domain

Reply:
"""
            
            response = self.model.generate_content(prompt)
            
            if response.text:
                text = self._clean_text(response.text)
                
                # Ensure reply length is reasonable
                if len(text) > 200:
                    text = text[:197] + "..."
                
                return {
                    'success': True,
                    'text': text,
                    'character_count': len(text)
                }
            else:
                return {'success': False, 'error': 'No reply generated'}
                
        except Exception as e:
            logger.error(f"Failed to generate reply: {e}")
            return {'success': False, 'error': str(e)}
    
    def _build_prompt(self, content_type: str, topic: str) -> str:
        base_prompt = """
You are a leading AI + Web3 analyst in 2026.
Audience: builders and developers.
Tone: confident, concise, insightful.
Under 220 characters.
Strong opinion or prediction.
End with a soft CTA.
No motivational content.
No greetings (gm/hi).
Maximum 2 hashtags.
"""
        
        type_specific = {
            'prediction': f"Make a bold prediction about {topic}. Be specific and time-bound.",
            'visual_breakdown': f"Break down a complex aspect of {topic} in simple terms. Hint at visual potential.",
            'tool_insight': f"Share an insider insight about {topic} tools or development.",
            'opinion_cta': f"Share a strong opinion about {topic} and what builders should do next."
        }
        
        return base_prompt + "\n\n" + type_specific.get(content_type, f"Share insight about {topic}.")
    
    def _clean_text(self, text: str) -> str:
        # Remove extra whitespace and clean up
        text = text.strip()
        
        # Remove quotes if model wraps response in quotes
        if text.startswith('"') and text.endswith('"'):
            text = text[1:-1]
        
        # Ensure it doesn't start with @ (avoid accidental mentions)
        if text.startswith('@'):
            text = text[1:].strip()
        
        return text
    
    def validate_content(self, text: str) -> Dict[str, Any]:
        issues = []
        
        # Length check
        if len(text) > 280:
            issues.append(f"Too long: {len(text)} characters")
        
        # Forbidden content
        forbidden = ['gm', 'gn', 'good morning', 'good night', 'hi ', 'hello ']
        if any(word in text.lower() for word in forbidden):
            issues.append("Contains greetings")
        
        # Hashtag count
        hashtag_count = text.count('#')
        if hashtag_count > 2:
            issues.append(f"Too many hashtags: {hashtag_count}")
        
        # Motivational content
        motivational = ['you can', 'believe', 'inspire', 'motivate', 'dream']
        if any(word in text.lower() for word in motivational):
            issues.append("Contains motivational content")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'character_count': len(text)
        }
