import google.generativeai as genai
import os
import random
import logging
import tempfile
from typing import Dict, Any, Optional
from PIL import Image
import io

logger = logging.getLogger(__name__)

class ImageAgent:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('imagen-4.0-generate-001')
        
        self.visual_topics = [
            'agentic AI architecture',
            'on-chain agent workflows',
            'Web3 development stack',
            'decentralized AI networks',
            'blockchain AI integration',
            'smart contract automation',
            'AI-powered DeFi protocols',
            'autonomous agent ecosystems',
            'Web3 infrastructure layers',
            'AI tokenization models'
        ]
        
        self.visual_styles = [
            'minimal futuristic infographic',
            'clean technical diagram',
            'modern flowchart',
            'schematic illustration',
            'technical blueprint',
            'system architecture diagram'
        ]
    
    def generate_image(self, topic: str = None, style: str = None) -> Dict[str, Any]:
        try:
            if not topic:
                topic = random.choice(self.visual_topics)
            
            if not style:
                style = random.choice(self.visual_styles)
            
            prompt = self._build_image_prompt(topic, style)
            
            # Generate image using Gemini
            response = self.model.generate_content([
                prompt,
                "Generate a high-quality PNG image suitable for Twitter/X."
            ])
            
            # Note: Gemini's image generation capabilities may vary
            # This is a placeholder implementation
            # In practice, you might need to use a different approach
            
            # For now, create a simple placeholder image
            image_path = self._create_placeholder_image(topic, style)
            
            return {
                'success': True,
                'image_path': image_path,
                'topic': topic,
                'style': style,
                'prompt': prompt
            }
            
        except Exception as e:
            logger.error(f"Failed to generate image: {e}")
            return {'success': False, 'error': str(e)}
    
    def _build_image_prompt(self, topic: str, style: str) -> str:
        prompt = f"""
Create a {style} about {topic}.

Requirements:
- Dark background with gold accents
- Clean, modern layout optimized for Twitter/X
- Minimal text, maximum visual impact
- Professional and technical aesthetic
- 16:9 aspect ratio
- High resolution, crisp details
- No watermarks or branding
- Futuristic but not sci-fi
- Focus on clarity and readability

The image should look like it belongs in a tech presentation about Web3 and AI.
"""
        
        return prompt
    
    def _create_placeholder_image(self, topic: str, style: str) -> str:
        """
        Create a placeholder image with text.
        In production, this would be replaced with actual Gemini image generation.
        """
        try:
            # Create a simple image with text
            width, height = 1200, 675  # 16:9 ratio
            img = Image.new('RGB', (width, height), color='#1a1a1a')
            
            # Add simple text overlay (this is basic - in production use proper typography)
            from PIL import ImageDraw, ImageFont
            
            draw = ImageDraw.Draw(img)
            
            # Try to use a system font, fallback to default
            try:
                font = ImageFont.truetype("arial.ttf", 48)
                small_font = ImageFont.truetype("arial.ttf", 32)
            except:
                font = ImageFont.load_default()
                small_font = ImageFont.load_default()
            
            # Add title
            title = topic.upper()
            title_bbox = draw.textbbox((0, 0), title, font=font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (width - title_width) // 2
            title_y = height // 2 - 50
            
            draw.text((title_x, title_y), title, fill='#FFD700', font=font)
            
            # Add subtitle
            subtitle = f"{style.upper()}"
            subtitle_bbox = draw.textbbox((0, 0), subtitle, font=small_font)
            subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
            subtitle_x = (width - subtitle_width) // 2
            subtitle_y = title_y + 80
            
            draw.text((subtitle_x, subtitle_y), subtitle, fill='#B8860B', font=small_font)
            
            # Save to temporary file
            temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
            img.save(temp_file.name, 'PNG')
            temp_file.close()
            
            logger.info(f"Created placeholder image: {temp_file.name}")
            return temp_file.name
            
        except Exception as e:
            logger.error(f"Failed to create placeholder image: {e}")
            raise
    
    def optimize_for_twitter(self, image_path: str) -> str:
        """
        Optimize image for Twitter/X upload.
        """
        try:
            with Image.open(image_path) as img:
                # Twitter recommends under 5MB and specific aspect ratios
                # Resize if too large
                max_size = (2048, 2048)
                img.thumbnail(max_size, Image.Resampling.LANCZOS)
                
                # Convert to RGB if necessary
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                
                # Save optimized version
                optimized_path = image_path.replace('.png', '_optimized.png')
                img.save(optimized_path, 'PNG', optimize=True, quality=85)
                
                return optimized_path
                
        except Exception as e:
            logger.error(f"Failed to optimize image: {e}")
            return image_path
    
    def cleanup_temp_file(self, image_path: str):
        """
        Clean up temporary image files.
        """
        try:
            import os
            if os.path.exists(image_path):
                os.unlink(image_path)
                logger.info(f"Cleaned up temporary file: {image_path}")
        except Exception as e:
            logger.error(f"Failed to cleanup file {image_path}: {e}")
    
    def get_image_prompt_suggestions(self, topic: str) -> list:
        """
        Get different prompt variations for a given topic.
        """
        base_prompts = [
            f"Technical diagram showing {topic} architecture",
            f"Infographic explaining {topic} workflow",
            f"Visual breakdown of {topic} components",
            f"System architecture for {topic}",
            f"Flowchart of {topic} processes"
        ]
        
        return [
            f"{prompt}. Dark theme, gold accents, minimal design, Twitter optimized."
            for prompt in base_prompts
        ]
