#!/usr/bin/env python3
"""
Test component coordination without network calls
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add agent directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'agent'))

def test_strategy_coordination():
    """Test strategy agent coordination"""
    print("🔍 Testing Strategy Coordination...")
    try:
        from agent.strategy import StrategyAgent
        strategy = StrategyAgent()
        
        # Test content decisions
        content_type = strategy.decide_content_type()
        topic = strategy.decide_topic()
        should_image = strategy.should_include_image(content_type, 1)
        
        print(f"✅ Content type: {content_type}")
        print(f"✅ Topic: {topic}")
        print(f"✅ Include image: {should_image}")
        
        # Test validation
        test_content = {
            'content_type': content_type,
            'topic': topic,
            'text': 'AI and Web3 are transforming the future #AI #Web3'
        }
        
        validation = strategy.validate_content_strategy(test_content)
        print(f"✅ Validation score: {validation['score']}")
        
        return True
    except Exception as e:
        print(f"❌ Strategy coordination error: {e}")
        return False

def test_text_generation_coordination():
    """Test text generation coordination"""
    print("\n🔍 Testing Text Generation Coordination...")
    try:
        from agent.text_agent import TextAgent
        text_agent = TextAgent()
        
        # Test different content types
        content_types = ['prediction', 'visual_breakdown', 'tool_insight', 'opinion_cta']
        
        for content_type in content_types:
            result = text_agent.generate_post(content_type, 'AI agents')
            if result['success']:
                print(f"✅ {content_type}: {result['text'][:50]}...")
                print(f"   Length: {result['character_count']} chars")
                
                # Validate
                validation = text_agent.validate_content(result['text'])
                if validation['valid']:
                    print(f"   ✅ Content validation passed")
                else:
                    print(f"   ⚠️  Content issues: {validation['issues']}")
            else:
                print(f"❌ {content_type} failed: {result['error']}")
                return False
        
        return True
    except Exception as e:
        print(f"❌ Text generation coordination error: {e}")
        return False

def test_image_generation_coordination():
    """Test image generation coordination"""
    print("\n🔍 Testing Image Generation Coordination...")
    try:
        from agent.image_agent import ImageAgent
        image_agent = ImageAgent()
        
        # Test image generation
        result = image_agent.generate_image('decentralized AI', 'minimal infographic')
        if result['success']:
            print(f"✅ Image generated: {result['image_path']}")
            
            # Test optimization
            optimized = image_agent.optimize_for_twitter(result['image_path'])
            print(f"✅ Image optimized: {optimized}")
            
            # Cleanup
            image_agent.cleanup_temp_file(result['image_path'])
            print("✅ Cleanup successful")
            
            return True
        else:
            print(f"❌ Image generation failed: {result['error']}")
            return False
    except Exception as e:
        print(f"❌ Image generation coordination error: {e}")
        return False

def test_memory_coordination():
    """Test memory coordination"""
    print("\n🔍 Testing Memory Coordination...")
    try:
        from agent.memory import MemoryManager
        memory = MemoryManager()
        
        # Test memory operations (without Firebase)
        data = memory.get_memory_data()
        print(f"✅ Memory data retrieved: {len(data)} keys")
        
        # Test duplicate detection
        is_dup1 = memory.is_duplicate_content("Test content 1")
        is_dup2 = memory.is_duplicate_content("Test content 1")  # Same content
        is_dup3 = memory.is_duplicate_content("Test content 2")  # Different content
        
        print(f"✅ Duplicate check 1: {is_dup1}")
        print(f"✅ Duplicate check 2: {is_dup2}")
        print(f"✅ Duplicate check 3: {is_dup3}")
        
        return True
    except Exception as e:
        print(f"❌ Memory coordination error: {e}")
        return False

def test_full_pipeline():
    """Test full content creation pipeline"""
    print("\n🔍 Testing Full Content Pipeline...")
    try:
        from agent.strategy import StrategyAgent
        from agent.text_agent import TextAgent
        from agent.image_agent import ImageAgent
        from agent.memory import MemoryManager
        
        # Initialize components
        strategy = StrategyAgent()
        text_agent = TextAgent()
        image_agent = ImageAgent()
        memory = MemoryManager()
        
        print("✅ All components initialized")
        
        # Step 1: Strategy decisions
        memory_data = memory.get_memory_data()
        content_type = strategy.decide_content_type(memory_data)
        topic = strategy.decide_topic(memory_data)
        should_image = strategy.should_include_image(content_type, 1)
        
        print(f"✅ Strategy: {content_type} about {topic}, image: {should_image}")
        
        # Step 2: Text generation
        text_result = text_agent.generate_post(content_type, topic)
        if not text_result['success']:
            print(f"❌ Text generation failed: {text_result['error']}")
            return False
        
        print(f"✅ Text generated: {text_result['text'][:50]}...")
        
        # Step 3: Content validation
        validation = strategy.validate_content_strategy({
            'content_type': content_type,
            'topic': topic,
            'text': text_result['text']
        })
        
        if not validation['valid']:
            print(f"❌ Content validation failed: {validation['issues']}")
            return False
        
        print(f"✅ Content validation passed (score: {validation['score']})")
        
        # Step 4: Image generation (if needed)
        if should_image:
            image_result = image_agent.generate_image(topic)
            if image_result['success']:
                print(f"✅ Image generated: {image_result['image_path']}")
                image_agent.cleanup_temp_file(image_result['image_path'])
            else:
                print(f"⚠️  Image generation failed: {image_result['error']}")
        
        # Step 5: Memory check
        is_duplicate = memory.is_duplicate_content(text_result['text'])
        if is_duplicate:
            print("⚠️  Content detected as duplicate")
        else:
            print("✅ Content is unique")
        
        print("✅ Full pipeline completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Pipeline error: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints coordination"""
    print("\n🔍 Testing API Endpoints...")
    try:
        import requests
        import json
        
        base_url = "http://127.0.0.1:5000"
        
        # Test health endpoint
        try:
            response = requests.get(f"{base_url}/health", timeout=5)
            if response.status_code == 200:
                health_data = response.json()
                print(f"✅ Health endpoint: {health_data['status']}")
            else:
                print(f"❌ Health endpoint failed: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Health endpoint error: {e}")
            return False
        
        # Test stats endpoint
        try:
            response = requests.get(f"{base_url}/stats", timeout=5)
            if response.status_code == 200:
                stats_data = response.json()
                print(f"✅ Stats endpoint: {len(stats_data)} keys returned")
            else:
                print(f"❌ Stats endpoint failed: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Stats endpoint error: {e}")
            return False
        
        return True
    except Exception as e:
        print(f"❌ API endpoints error: {e}")
        return False

def main():
    """Run coordination tests"""
    print("🚀 Starting X Agent Coordination Tests\n")
    
    tests = [
        ("Strategy Coordination", test_strategy_coordination),
        ("Text Generation Coordination", test_text_generation_coordination),
        ("Image Generation Coordination", test_image_generation_coordination),
        ("Memory Coordination", test_memory_coordination),
        ("Full Content Pipeline", test_full_pipeline),
        ("API Endpoints", test_api_endpoints)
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
    print("\n" + "="*60)
    print("📊 COORDINATION TEST SUMMARY")
    print("="*60)
    
    passed = 0
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Results: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All components coordinating perfectly!")
        print("🚀 System ready for autonomous operation!")
    else:
        print("⚠️  Some coordination issues detected")
    
    print("\n📋 Next Steps:")
    print("1. If all tests pass, deploy to production")
    print("2. If some fail, check the specific component")
    print("3. Test with real API calls when ready")

if __name__ == "__main__":
    main()
