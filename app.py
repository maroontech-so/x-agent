from flask import Flask, request, jsonify, render_template
import os
import logging
from datetime import datetime
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add agent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'agent'))

from agent.x_client import XClient
from agent.text_agent import TextAgent
from agent.image_agent import ImageAgent
from agent.strategy import StrategyAgent
from agent.engage_agent import EngagementAgent
from agent.memory import MemoryManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global agents (initialized once)
x_client = None
text_agent = None
image_agent = None
strategy_agent = None
engagement_agent = None
memory_manager = None

def initialize_agents():
    """Initialize all agent components."""
    global x_client, text_agent, image_agent, strategy_agent, engagement_agent, memory_manager
    
    try:
        logger.info("Initializing agents...")
        
        # Initialize agents
        try:
            x_client = XClient()
            logger.info("X API client initialized successfully")
        except Exception as e:
            logger.warning(f"X API failed, using demo mode: {e}")
            from agent.demo_client import DemoXClient
            x_client = DemoXClient()
        
        text_agent = TextAgent()
        image_agent = ImageAgent()
        strategy_agent = StrategyAgent()
        memory_manager = MemoryManager()
        engagement_agent = EngagementAgent(x_client, text_agent, strategy_agent)
        
        logger.info("All agents initialized successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize agents: {e}")
        return False

@app.route('/')
def dashboard():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    try:
        if memory_manager:
            health = memory_manager.get_system_health()
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'health': health
            })
        else:
            return jsonify({
                'status': 'initializing',
                'timestamp': datetime.now().isoformat()
            }), 503
            
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/run', methods=['POST'])
def run_agent():
    """Main endpoint for executing agent actions."""
    try:
        # Initialize agents if not already done
        if not x_client:
            if not initialize_agents():
                return jsonify({
                    'success': False,
                    'error': 'Failed to initialize agents'
                }), 500
        
        # Get action from request
        data = request.get_json() or {}
        action = data.get('action', 'post')
        
        logger.info(f"Executing action: {action}")
        
        if action == 'post':
            result = execute_post_action()
        elif action == 'engage':
            result = execute_engage_action()
        elif action == 'schedule':
            result = execute_schedule_action(data)
        elif action == 'cleanup':
            result = execute_cleanup_action(data)
        else:
            return jsonify({
                'success': False,
                'error': f'Unknown action: {action}'
            }), 400
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in run_agent: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def execute_post_action():
    """Execute post creation action."""
    try:
        # Get memory data for strategy decisions
        memory_data = memory_manager.get_memory_data()
        
        # Decide content strategy
        content_type = strategy_agent.decide_content_type(memory_data)
        topic = strategy_agent.decide_topic(memory_data)
        day_count = len(memory_data.get('recent_posts', []))
        
        logger.info(f"Creating post: {content_type} about {topic}")
        
        # Generate text content
        text_result = text_agent.generate_post(content_type, topic)
        
        if not text_result['success']:
            return {
                'success': False,
                'error': f"Text generation failed: {text_result['error']}"
            }
        
        # Validate content
        validation = strategy_agent.validate_content_strategy({
            'content_type': content_type,
            'topic': topic,
            'text': text_result['text']
        })
        
        if not validation['valid']:
            logger.warning(f"Content validation issues: {validation['issues']}")
        
        # Check for duplicates
        if memory_manager.is_duplicate_content(text_result['text']):
            logger.info("Content detected as duplicate, generating new content...")
            # Try once more with different parameters
            text_result = text_agent.generate_post(content_type, topic)
            
            if not text_result['success']:
                return {
                    'success': False,
                    'error': "Failed to generate unique content"
                }
        
        # Decide if image should be included
        image_path = None
        if strategy_agent.should_include_image(content_type, day_count):
            logger.info("Generating image for post...")
            image_result = image_agent.generate_image(topic)
            
            if image_result['success']:
                image_path = image_result['image_path']
                # Optimize for Twitter
                image_path = image_agent.optimize_for_twitter(image_path)
            else:
                logger.warning(f"Image generation failed: {image_result['error']}")
        
        # Post to X
        post_result = x_client.post_tweet(text_result['text'], image_path)
        
        if post_result['success']:
            # Store in memory
            memory_data = {
                'tweet_id': post_result['tweet_id'],
                'text': text_result['text'],
                'content_type': content_type,
                'topic': topic,
                'has_image': image_path is not None,
                'validation_score': validation['score']
            }
            
            memory_manager.store_post(memory_data)
            
            # Cleanup temporary image
            if image_path:
                image_agent.cleanup_temp_file(image_path)
            
            return {
                'success': True,
                'action': 'post',
                'tweet_id': post_result['tweet_id'],
                'content_type': content_type,
                'topic': topic,
                'character_count': len(text_result['text']),
                'has_image': image_path is not None,
                'validation_score': validation['score']
            }
        else:
            # Cleanup on failure
            if image_path:
                image_agent.cleanup_temp_file(image_path)
            
            return {
                'success': False,
                'error': f"Posting failed: {post_result['error']}"
            }
        
    except Exception as e:
        logger.error(f"Error in post action: {e}")
        return {'success': False, 'error': str(e)}

def execute_engage_action():
    """Execute engagement action."""
    try:
        # Get memory data
        memory_data = memory_manager.get_memory_data()
        
        # Execute engagement
        results = engagement_agent.execute_daily_engagement(memory_data)
        
        # Store engagement results in memory
        if 'replies' in results:
            for reply in results['replies'].get('details', []):
                if 'reply_id' in reply:
                    memory_manager.store_engagement('replies', {
                        'target_tweet_id': reply['tweet_id'],
                        'reply_id': reply['reply_id'],
                        'reply_text': reply['reply_text']
                    })
        
        if 'likes' in results:
            for like in results['likes'].get('details', []):
                memory_manager.store_engagement('likes', {
                    'target_tweet_id': like['tweet_id'],
                    'author': like['author']
                })
        
        return {
            'success': True,
            'action': 'engage',
            'results': results,
            'summary': engagement_agent.get_engagement_summary(results)
        }
        
    except Exception as e:
        logger.error(f"Error in engagement action: {e}")
        return {'success': False, 'error': str(e)}

def execute_schedule_action(data):
    """Execute schedule generation action."""
    try:
        date_str = data.get('date')
        if date_str:
            date = datetime.fromisoformat(date_str.replace('Z', '+00:00')).date()
        else:
            date = datetime.now().date()
        
        # Generate schedule
        schedule = strategy_agent.get_posting_schedule(datetime.combine(date, datetime.min.time()))
        
        # Store schedule
        memory_manager.store_schedule(date.strftime('%Y-%m-%d'), schedule)
        
        return {
            'success': True,
            'action': 'schedule',
            'date': date.strftime('%Y-%m-%d'),
            'schedule': [ts.isoformat() for ts in schedule]
        }
        
    except Exception as e:
        logger.error(f"Error in schedule action: {e}")
        return {'success': False, 'error': str(e)}

def execute_cleanup_action(data):
    """Execute data cleanup action."""
    try:
        days_to_keep = data.get('days_to_keep', 30)
        result = memory_manager.cleanup_old_data(days_to_keep)
        
        return {
            'success': result.get('success', False),
            'action': 'cleanup',
            'days_to_keep': days_to_keep
        }
        
    except Exception as e:
        logger.error(f"Error in cleanup action: {e}")
        return {'success': False, 'error': str(e)}

@app.route('/stats', methods=['GET'])
def get_stats():
    """Get detailed statistics."""
    try:
        if not memory_manager:
            return jsonify({
                'error': 'Memory manager not initialized'
            }), 503
        
        # Get memory data
        memory_data = memory_manager.get_memory_data()
        
        # Get recent posts with more details
        recent_posts = memory_data.get('recent_posts', [])
        
        # Calculate content type distribution
        content_types = {}
        for post in recent_posts:
            content_type = post.get('content_type', 'unknown')
            content_types[content_type] = content_types.get(content_type, 0) + 1
        
        # Get daily stats
        daily_stats = memory_data.get('daily_stats', {})
        
        return jsonify({
            'timestamp': datetime.now().isoformat(),
            'daily_stats': daily_stats,
            'recent_posts': recent_posts,
            'content_distribution': content_types,
            'total_posts': len(recent_posts),
            'health': memory_manager.get_system_health()
        })
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/schedule', methods=['GET'])
def get_schedule():
    """Get today's posting schedule."""
    try:
        if not memory_manager:
            return jsonify({
                'error': 'Memory manager not initialized'
            }), 503
        
        # Get today's schedule
        today = datetime.now().strftime('%Y-%m-%d')
        memory_data = memory_manager.get_memory_data()
        schedules = memory_data.get('schedules', {})
        today_schedule = schedules.get(today, [])
        
        return jsonify({
            'date': today,
            'schedule': today_schedule,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error getting schedule: {e}")
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/logs', methods=['GET'])
def get_logs():
    """Get recent system logs."""
    try:
        # Return recent log entries (mock implementation)
        logs = [
            {'timestamp': datetime.now().isoformat(), 'level': 'INFO', 'message': 'System initialized'},
            {'timestamp': datetime.now().isoformat(), 'level': 'INFO', 'message': 'X Agent ready'},
            {'timestamp': datetime.now().isoformat(), 'level': 'INFO', 'message': 'Dashboard loaded'}
        ]
        
        return jsonify({
            'logs': logs,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error getting logs: {e}")
        return jsonify({
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize agents on startup
    if initialize_agents():
        logger.info("X Agent started successfully")
        app.run(host='0.0.0.0', port=int(os.getenv('PORT', 5000)))
    else:
        logger.error("Failed to initialize X Agent")
        sys.exit(1)
