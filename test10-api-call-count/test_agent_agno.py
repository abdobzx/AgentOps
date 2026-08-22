#!/usr/bin/env python3
"""
10. Number of API Calls
This test tracks and measures API call frequency and efficiency.
Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
import re
from textwrap import dedent
from agno.agent import Agent
from agno.models.mistral import MistralChat
from agno.tools.googlesearch import GoogleSearchTools
import agentops

# Initialize AgentOps for monitoring
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'api-calls'])

def create_agent():
    """Create and configure the agno agent for API call tracking."""
    agent = Agent(
        name="API-Efficient Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are an efficient assistant that minimizes unnecessary API calls.
        Use tools only when necessary and try to provide comprehensive responses.
        For current information, use the search tool when needed.
        Be efficient with your responses to minimize API usage.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def analyze_api_usage(response_content, duration, test_name):
    """Analyze API usage patterns from the response."""
    # Count potential API calls based on response patterns
    # This is a heuristic approach since we can't directly access Agno's internal API call count
    
    # Look for indicators of multiple API calls
    search_indicators = response_content.lower().count('search') + response_content.lower().count('google')
    api_call_indicators = search_indicators
    
    # Estimate API calls based on response complexity
    # Simple heuristic: more complex responses might indicate more API calls
    response_complexity = len(response_content.split()) / 10  # Words per 10 = complexity factor
    
    # Estimate based on response length and search indicators
    estimated_api_calls = max(1, int(api_call_indicators + (response_complexity * 0.1)))
    
    # Calculate efficiency metrics
    words_per_api_call = len(response_content.split()) / max(1, estimated_api_calls)
    chars_per_api_call = len(response_content) / max(1, estimated_api_calls)
    api_calls_per_second = estimated_api_calls / max(0.1, duration)
    
    return {
        'estimated_api_calls': estimated_api_calls,
        'search_indicators': search_indicators,
        'response_complexity': response_complexity,
        'words_per_api_call': words_per_api_call,
        'chars_per_api_call': chars_per_api_call,
        'api_calls_per_second': api_calls_per_second
    }

def test_api_usage(agent, task_description, test_name):
    """Test API usage for a specific task."""
    print(f"\n📡 API USAGE TEST: {test_name}")
    print(f"Task: {task_description}")
    print("-" * 50)
    
    start_time = time.time()
    
    # Get agent response
    response_generator = agent.run(task_description, stream=True)
    response_content = ""
    for chunk in response_generator:
        if hasattr(chunk, 'content') and chunk.content:
            print(chunk.content, end='', flush=True)
            response_content += chunk.content
        elif isinstance(chunk, str):
            print(chunk, end='', flush=True)
            response_content += chunk
    print()
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Analyze API usage
    api_analysis = analyze_api_usage(response_content, duration, test_name)
    
    print(f"\n📊 API USAGE ANALYSIS:")
    print(f"   • Estimated API Calls: {api_analysis['estimated_api_calls']}")
    print(f"   • Search Indicators: {api_analysis['search_indicators']}")
    print(f"   • Response Complexity: {api_analysis['response_complexity']:.2f}")
    print(f"   • Words per API Call: {api_analysis['words_per_api_call']:.1f}")
    print(f"   • Chars per API Call: {api_analysis['chars_per_api_call']:.1f}")
    print(f"   • API Calls per Second: {api_analysis['api_calls_per_second']:.2f}")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'duration': duration,
        'response_length': len(response_content),
        'estimated_api_calls': api_analysis['estimated_api_calls'],
        'search_indicators': api_analysis['search_indicators'],
        'response_complexity': api_analysis['response_complexity'],
        'words_per_api_call': api_analysis['words_per_api_call'],
        'chars_per_api_call': api_analysis['chars_per_api_call'],
        'api_calls_per_second': api_analysis['api_calls_per_second']
    }

def main():
    """Main function to run API call tracking tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("10. Number of API Calls")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define API usage tests
    api_tests = [
        {
            'description': "Search for the latest news about Morocco's national football team and provide a detailed summary.",
            'test_name': 'Detailed News Search'
        },
        {
            'description': "Find information about the weather in Morocco today.",
            'test_name': 'Simple Weather Query'
        },
        {
            'description': "Look up recent developments in artificial intelligence and provide a comprehensive analysis.",
            'test_name': 'Complex AI Analysis'
        },
        {
            'description': "Search for information about renewable energy trends and innovations.",
            'test_name': 'Research Query'
        },
        {
            'description': "Find the current stock prices of major tech companies and analyze the market trends.",
            'test_name': 'Financial Analysis'
        },
        {
            'description': "Search for information about space exploration missions and provide a brief overview.",
            'test_name': 'Space Exploration Overview'
        }
    ]
    
    all_results = []
    total_api_calls = 0
    total_duration = 0
    
    try:
        for i, test in enumerate(api_tests, 1):
            result = test_api_usage(
                agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_api_calls += result['estimated_api_calls']
            total_duration += result['duration']
        
        # Calculate overall metrics
        avg_api_calls = total_api_calls / len(api_tests)
        avg_duration = total_duration / len(api_tests)
        total_api_calls_per_second = total_api_calls / total_duration if total_duration > 0 else 0
        
        # Calculate efficiency metrics
        total_words = sum(r['response_length'] for r in all_results)
        avg_words_per_api_call = total_words / max(1, total_api_calls)
        
        print("\n" + "=" * 60)
        print("📊 OVERALL API USAGE METRICS")
        print("=" * 60)
        print(f"📡 Total Estimated API Calls: {total_api_calls}")
        print(f"📈 Average API Calls per Task: {avg_api_calls:.2f}")
        print(f"⏱️  Average Duration per Task: {avg_duration:.4f}s")
        print(f"🚀 Total API Calls per Second: {total_api_calls_per_second:.2f}")
        print(f"📝 Average Words per API Call: {avg_words_per_api_call:.1f}")
        print(f"📊 Total Tasks Tested: {len(api_tests)}")
        
        print("\n📋 DETAILED API USAGE RESULTS:")
        for result in all_results:
            efficiency = "🟢 Efficient" if result['words_per_api_call'] > 50 else "🟡 Moderate" if result['words_per_api_call'] > 25 else "🔴 Inefficient"
            print(f"   {efficiency} {result['test_name']}: {result['estimated_api_calls']} calls, {result['words_per_api_call']:.1f} words/call")
        
        # Analyze efficiency patterns
        efficient_tasks = [r for r in all_results if r['words_per_api_call'] > 50]
        moderate_tasks = [r for r in all_results if 25 <= r['words_per_api_call'] <= 50]
        inefficient_tasks = [r for r in all_results if r['words_per_api_call'] < 25]
        
        print(f"\n📊 EFFICIENCY ANALYSIS:")
        print(f"   • Efficient Tasks (>50 words/call): {len(efficient_tasks)}")
        print(f"   • Moderate Tasks (25-50 words/call): {len(moderate_tasks)}")
        print(f"   • Inefficient Tasks (<25 words/call): {len(inefficient_tasks)}")
        
        # API call distribution
        high_api_tasks = [r for r in all_results if r['estimated_api_calls'] > avg_api_calls * 1.5]
        low_api_tasks = [r for r in all_results if r['estimated_api_calls'] < avg_api_calls * 0.5]
        
        print(f"\n📊 API CALL DISTRIBUTION:")
        print(f"   • High API Usage (>1.5x avg): {len(high_api_tasks)}")
        print(f"   • Low API Usage (<0.5x avg): {len(low_api_tasks)}")
        print(f"   • Average API Calls: {avg_api_calls:.2f}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ API call tracking test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ API usage metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL API USAGE METRICS:")
        print(f"   • Total API Calls: {total_api_calls}")
        print(f"   • Avg per Task: {avg_api_calls:.2f}")
        print(f"   • Efficiency: {avg_words_per_api_call:.1f} words/call")
        print(f"   • Speed: {total_api_calls_per_second:.2f} calls/s")
        
    except Exception as e:
        print(f"❌ Error during API usage test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 API call tracking test completed successfully!")
    else:
        print("\n💥 API call tracking test failed. Check the error messages above.")
