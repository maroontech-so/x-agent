#!/usr/bin/env python3
"""
Comprehensive test suite for X Agent components
"""

import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add agent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'agent'))

def test_x_client():
    """Test X API client"""
    print("🔍 Testing X API Client...")
    try:
        from agent.x_client import XClient
        client = XClient()
        
        # Test authentication
        user = client.client.verify_credentials()
        print(f"✅ X API Authenticated: @{user.screen_name}")
        
        # Test search
        tweets = client.search_tweets("AI Web3", count=5)
        print(f"✅ Search working: Found {len(tweets)} tweets")
        
        return True
    except Exception as e:
        print(f"❌ X Client Error: {e}")
        return False

def test_text_agent():
    """Test Gemini text generation"""
    print("\n🔍 Testing Text Agent...")
    try:
        from agent.text_agent import TextAgent
        agent = TextAgent()
        
        # Test post generation
        result = agent.generate_post('prediction', 'agentic AI')
        if result['success']:
            print(f"✅ Text generated: {result['text'][:50]}...")
            print(f"   Length: {result['character_count']} chars")
        else:
            print(f"❌ Text generation failed: {result['error']}")
            return False
        
        # Test reply generation
        reply_result = agent.generate_reply("AI is the future of Web3")
        if reply_result['success']:
            print(f"✅ Reply generated: {reply_result['text']}")
        else:
            print(f"❌ Reply generation failed: {reply_result['error']}")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Text Agent Error: {e}")
        return False

def test_image_agent():
    """Test image generation"""
    print("\n🔍 Testing Image Agent...")
    try:
        from agent.image_agent import ImageAgent
        agent = ImageAgent()
        
        # Test image generation
        result = agent.generate_image('decentralized AI', 'minimal infographic')
        if result['success']:
            print(f"✅ Image generated: {result['image_path']}")
            
            # Cleanup
            agent.cleanup_temp_file(result['image_path'])
            print("✅ Image cleanup successful")
        else:
            print(f"❌ Image generation failed: {result['error']}")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Image Agent Error: {e}")
        return False

def test_strategy_agent():
    """Test strategy agent"""
    print("\n🔍 Testing Strategy Agent...")
    try:
        from agent.strategy import StrategyAgent
        agent = StrategyAgent()
        
        # Test content type decision
        content_type = agent.decide_content_type()
        print(f"✅ Content type decided: {content_type}")
        
        # Test topic decision
        topic = agent.decide_topic()
        print(f"✅ Topic decided: {topic}")
        
        # Test schedule generation
        from datetime import datetime
        schedule = agent.get_posting_schedule()
        print(f"✅ Schedule generated: {len(schedule)} posts")
        
        # Test validation
        validation = agent.validate_content_strategy({
            'content_type': content_type,
            'topic': topic,
            'text': 'AI and Web3 will transform the future #AI #Web3'
        })
        print(f"✅ Validation score: {validation['score']}")
        
        return True
    except Exception as e:
        print(f"❌ Strategy Agent Error: {e}")
        return False

def test_memory_manager():
    """Test memory manager"""
    print("\n🔍 Testing Memory Manager...")
    try:
        from agent.memory import MemoryManager
        memory = MemoryManager()
        
        # Test memory data retrieval
        data = memory.get_memory_data()
        print(f"✅ Memory data retrieved: {len(data)} keys")
        
        # Test duplicate check
        is_dup = memory.is_duplicate_content("Test content")
        print(f"✅ Duplicate check working: {is_dup}")
        
        return True
    except Exception as e:
        print(f"❌ Memory Manager Error: {e}")
        return False

def test_integration():
    """Test full integration"""
    print("\n🔍 Testing Full Integration...")
    try:
        from agent.x_client import XClient
        from agent.text_agent import TextAgent
        from agent.strategy import StrategyAgent
        from agent.memory import MemoryManager
        from agent.engage_agent import EngagementAgent
        
        # Initialize all components
        x_client = XClient()
        text_agent = TextAgent()
        strategy_agent = StrategyAgent()
        memory_manager = MemoryManager()
        engagement_agent = EngagementAgent(x_client, text_agent, strategy_agent)
        
        print("✅ All components initialized")
        
        # Test content creation pipeline
        memory_data = memory_manager.get_memory_data()
        content_type = strategy_agent.decide_content_type(memory_data)
        topic = strategy_agent.decide_topic(memory_data)
        
        print(f"✅ Pipeline: {content_type} about {topic}")
        
        # Generate content
        text_result = text_agent.generate_post(content_type, topic)
        if text_result['success']:
            print(f"✅ Content generated successfully")
            
            # Validate
            validation = strategy_agent.validate_content_strategy({
                'content_type': content_type,
                'topic': topic,
                'text': text_result['text']
            })
            
            if validation['valid']:
                print("✅ Content validation passed")
                return True
            else:
                print(f"❌ Content validation failed: {validation['issues']}")
                return False
        else:
            print(f"❌ Content generation failed: {text_result['error']}")
            return False
            
    except Exception as e:
        print(f"❌ Integration Error: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting X Agent Component Tests\n")
    
    tests = [
        ("X API Client", test_x_client),
        ("Text Agent", test_text_agent),
        ("Image Agent", test_image_agent),
        ("Strategy Agent", test_strategy_agent),
        ("Memory Manager", test_memory_manager),
        ("Full Integration", test_integration)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*50)
    print("📊 TEST SUMMARY")
    print("="*50)
    
    passed = 0
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All components working perfectly!")
    else:
        print("⚠️  Some components need attention")

if __name__ == "__main__":
    main()
