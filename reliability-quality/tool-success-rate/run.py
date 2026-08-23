#!/usr/bin/env python3
"""
9. Tool Success Rate
This test measures the success rate of tool executions and their effectiveness.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'tool-success'])

def create_agent():
    """Create and configure the agno agent for tool success rate testing."""
    agent = Agent(
        name="Tool-Success Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a reliable assistant that uses tools effectively to complete tasks.
        When using search tools, ensure you provide accurate and relevant information.
        Always verify that your tool usage leads to successful task completion.
        For current information, use the search tool when needed.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def evaluate_tool_success(response_content, task_requirements, test_name):
    """Evaluate if the tool usage was successful based on task requirements."""
    success_indicators = []
    failure_indicators = []
    
    # Check for successful tool usage indicators
    if "search" in response_content.lower() or "google" in response_content.lower():
        success_indicators.append("Tool was used")
    
    # Check for relevant information based on task requirements
    if "morocco" in task_requirements.lower() and "morocco" in response_content.lower():
        success_indicators.append("Relevant information found")
    
    if "football" in task_requirements.lower() and "football" in response_content.lower():
        success_indicators.append("Topic-specific information found")
    
    if "news" in task_requirements.lower() and any(word in response_content.lower() for word in ["news", "recent", "latest", "today"]):
        success_indicators.append("Current information provided")
    
    if "weather" in task_requirements.lower() and any(word in response_content.lower() for word in ["weather", "temperature", "climate", "forecast"]):
        success_indicators.append("Weather information found")
    
    if "ai" in task_requirements.lower() and any(word in response_content.lower() for word in ["artificial intelligence", "ai", "machine learning", "technology"]):
        success_indicators.append("AI-related information found")
    
    # Check for failure indicators
    if "i don't know" in response_content.lower() or "cannot find" in response_content.lower():
        failure_indicators.append("No information found")
    
    if "error" in response_content.lower() or "failed" in response_content.lower():
        failure_indicators.append("Error in response")
    
    if len(response_content) < 50:
        failure_indicators.append("Response too short")
    
    # Calculate success rate
    total_checks = len(success_indicators) + len(failure_indicators)
    if total_checks == 0:
        success_rate = 0.5  # Neutral if no clear indicators
    else:
        success_rate = len(success_indicators) / total_checks
    
    is_successful = success_rate >= 0.6  # 60% threshold for success
    
    return is_successful, success_rate, success_indicators, failure_indicators

def test_tool_success(agent, task_description, task_requirements, test_name):
    """Test the success rate of tool execution for a specific task."""
    print(f"\n🔧 TOOL SUCCESS TEST: {test_name}")
    print(f"Task: {task_description}")
    print(f"Requirements: {task_requirements}")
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
    
    # Evaluate tool success
    is_successful, success_rate, success_indicators, failure_indicators = evaluate_tool_success(
        response_content, task_requirements, test_name
    )
    
    print(f"\n📊 TOOL SUCCESS ANALYSIS:")
    print(f"   • Success Rate: {success_rate:.1%}")
    print(f"   • Status: {'✅ Success' if is_successful else '❌ Failed'}")
    print(f"   • Success Indicators: {', '.join(success_indicators) if success_indicators else 'None'}")
    print(f"   • Failure Indicators: {', '.join(failure_indicators) if failure_indicators else 'None'}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'is_successful': is_successful,
        'success_rate': success_rate,
        'success_indicators': success_indicators,
        'failure_indicators': failure_indicators,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run tool success rate tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("9. Tool Success Rate")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define tool success tests
    success_tests = [
        {
            'description': "Search for the latest news about Morocco's national football team and tell me about their recent performance.",
            'requirements': "morocco football news recent performance",
            'test_name': 'Morocco Football News'
        },
        {
            'description': "Find the current weather conditions in Morocco and provide a brief summary.",
            'requirements': "morocco weather current conditions",
            'test_name': 'Morocco Weather'
        },
        {
            'description': "Look up recent developments in artificial intelligence and machine learning.",
            'requirements': "ai machine learning recent developments",
            'test_name': 'AI Developments'
        },
        {
            'description': "Search for information about renewable energy trends and innovations.",
            'requirements': "renewable energy trends innovations",
            'test_name': 'Renewable Energy'
        },
        {
            'description': "Find the latest information about space exploration and recent missions.",
            'requirements': "space exploration recent missions",
            'test_name': 'Space Exploration'
        },
        {
            'description': "Search for current economic trends and market analysis.",
            'requirements': "economic trends market analysis",
            'test_name': 'Economic Trends'
        }
    ]
    
    all_results = []
    successful_tools = 0
    total_success_rate = 0
    
    try:
        for i, test in enumerate(success_tests, 1):
            result = test_tool_success(
                agent,
                test['description'],
                test['requirements'],
                test['test_name']
            )
            all_results.append(result)
            if result['is_successful']:
                successful_tools += 1
            total_success_rate += result['success_rate']
        
        # Calculate overall metrics
        tool_success_rate = (successful_tools / len(success_tests)) * 100
        avg_success_rate = total_success_rate / len(success_tests)
        total_duration = sum(r['duration'] for r in all_results)
        avg_duration = total_duration / len(success_tests)
        
        print("\n" + "=" * 60)
        print("📊 OVERALL TOOL SUCCESS METRICS")
        print("=" * 60)
        print(f"🔧 Tool Success Rate: {tool_success_rate:.1f}%")
        print(f"📈 Average Success Score: {avg_success_rate:.1%}")
        print(f"⏱️  Average Duration per Tool: {avg_duration:.4f}s")
        print(f"📊 Total Tools Tested: {len(success_tests)}")
        print(f"✅ Successful Tools: {successful_tools}")
        print(f"❌ Failed Tools: {len(success_tests) - successful_tools}")
        
        print("\n📋 DETAILED TOOL SUCCESS RESULTS:")
        for result in all_results:
            status = "✅" if result['is_successful'] else "❌"
            print(f"   {status} {result['test_name']}: {result['success_rate']:.1%} ({len(result['success_indicators'])} indicators)")
        
        # Analyze success patterns
        all_success_indicators = []
        all_failure_indicators = []
        for result in all_results:
            all_success_indicators.extend(result['success_indicators'])
            all_failure_indicators.extend(result['failure_indicators'])
        
        print("\n📊 SUCCESS PATTERN ANALYSIS:")
        if all_success_indicators:
            from collections import Counter
            success_counter = Counter(all_success_indicators)
            print("   Most common success indicators:")
            for indicator, count in success_counter.most_common(3):
                print(f"     • {indicator}: {count} times")
        
        if all_failure_indicators:
            failure_counter = Counter(all_failure_indicators)
            print("   Most common failure indicators:")
            for indicator, count in failure_counter.most_common(3):
                print(f"     • {indicator}: {count} times")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Tool success rate test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Tool success metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL TOOL SUCCESS METRICS:")
        print(f"   • Overall Success Rate: {tool_success_rate:.1f}%")
        print(f"   • Average Success Score: {avg_success_rate:.1%}")
        print(f"   • Total Tools: {len(success_tests)}")
        print(f"   • Avg Duration: {avg_duration:.4f}s per tool")
        
    except Exception as e:
        print(f"❌ Error during tool success test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Tool success rate test completed successfully!")
    else:
        print("\n💥 Tool success rate test failed. Check the error messages above.")
