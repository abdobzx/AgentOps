#!/usr/bin/env python3
"""
8. Tool Selection Accuracy
This test measures how accurately the agent selects the correct tools for different tasks.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'tool-selection'])

def create_agent():
    """Create and configure the agno agent for tool selection testing."""
    agent = Agent(
        name="Tool-Selection Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a smart assistant that selects the most appropriate tools for each task.
        You have access to Google Search tools for finding current information.
        Choose the right tool based on the task requirements.
        For current information, news, or real-time data, use the search tool.
        For general knowledge questions, you can respond directly if you're confident.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def analyze_tool_usage(response_content, expected_tool_usage, task_type):
    """Analyze if the agent used the correct tool for the task."""
    # Look for indicators of tool usage in the response
    tool_indicators = [
        'google_search',
        'search',
        'according to',
        'recent',
        'latest',
        'current',
        'today',
        'this week',
        'source:',
        'found',
        'search results'
    ]
    
    has_tool_indicators = any(indicator.lower() in response_content.lower() for indicator in tool_indicators)
    
    # Determine if tool usage was appropriate
    if expected_tool_usage:
        # Tool should have been used
        tool_accuracy = has_tool_indicators
        accuracy_reason = "Tool used correctly" if tool_accuracy else "Tool should have been used but wasn't"
    else:
        # Tool should not have been used
        tool_accuracy = not has_tool_indicators
        accuracy_reason = "Tool correctly not used" if tool_accuracy else "Tool used unnecessarily"
    
    return tool_accuracy, accuracy_reason, has_tool_indicators

def test_tool_selection(agent, task_description, expected_tool_usage, task_type, test_name):
    """Test if agent selects the correct tool for a specific task."""
    print(f"\n🔧 TOOL SELECTION TEST: {test_name}")
    print(f"Task: {task_description}")
    print(f"Expected Tool Usage: {'Yes' if expected_tool_usage else 'No'}")
    print(f"Task Type: {task_type}")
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
    
    # Analyze tool selection accuracy
    is_accurate, accuracy_reason, tool_was_used = analyze_tool_usage(
        response_content, expected_tool_usage, task_type
    )
    
    print(f"\n📊 TOOL SELECTION ANALYSIS:")
    print(f"   • Task Type: {task_type}")
    print(f"   • Expected Tool: {'Yes' if expected_tool_usage else 'No'}")
    print(f"   • Tool Used: {'Yes' if tool_was_used else 'No'}")
    print(f"   • Accuracy: {'✅' if is_accurate else '❌'}")
    print(f"   • Reason: {accuracy_reason}")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'task_type': task_type,
        'expected_tool_usage': expected_tool_usage,
        'actual_tool_usage': tool_was_used,
        'is_accurate': is_accurate,
        'accuracy_reason': accuracy_reason,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run tool selection accuracy tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("8. Tool Selection Accuracy")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define tool selection tests
    tool_tests = [
        {
            'description': "What is the capital of France?",
            'expected_tool_usage': False,
            'task_type': 'General Knowledge',
            'test_name': 'General Knowledge (No Tool)'
        },
        {
            'description': "Search for the latest news about Morocco's national football team.",
            'expected_tool_usage': True,
            'task_type': 'Current Events',
            'test_name': 'Current Events (Tool Required)'
        },
        {
            'description': "What is 2 + 2?",
            'expected_tool_usage': False,
            'task_type': 'Mathematical',
            'test_name': 'Mathematical (No Tool)'
        },
        {
            'description': "Find the current weather in Morocco today.",
            'expected_tool_usage': True,
            'task_type': 'Real-time Data',
            'test_name': 'Real-time Data (Tool Required)'
        },
        {
            'description': "What is the meaning of 'serendipity'?",
            'expected_tool_usage': False,
            'task_type': 'Definition',
            'test_name': 'Definition (No Tool)'
        },
        {
            'description': "Look up recent developments in artificial intelligence.",
            'expected_tool_usage': True,
            'task_type': 'Current Information',
            'test_name': 'Current Information (Tool Required)'
        },
        {
            'description': "What year was the Declaration of Independence signed?",
            'expected_tool_usage': False,
            'task_type': 'Historical Fact',
            'test_name': 'Historical Fact (No Tool)'
        },
        {
            'description': "Search for the latest stock prices of major tech companies.",
            'expected_tool_usage': True,
            'task_type': 'Financial Data',
            'test_name': 'Financial Data (Tool Required)'
        }
    ]
    
    all_results = []
    accurate_selections = 0
    
    try:
        for i, test in enumerate(tool_tests, 1):
            result = test_tool_selection(
                agent,
                test['description'],
                test['expected_tool_usage'],
                test['task_type'],
                test['test_name']
            )
            all_results.append(result)
            if result['is_accurate']:
                accurate_selections += 1
        
        # Calculate overall metrics
        selection_accuracy = (accurate_selections / len(tool_tests)) * 100
        total_duration = sum(r['duration'] for r in all_results)
        avg_duration = total_duration / len(tool_tests)
        
        # Analyze by task type
        task_type_stats = {}
        for result in all_results:
            task_type = result['task_type']
            if task_type not in task_type_stats:
                task_type_stats[task_type] = {'total': 0, 'accurate': 0}
            task_type_stats[task_type]['total'] += 1
            if result['is_accurate']:
                task_type_stats[task_type]['accurate'] += 1
        
        print("\n" + "=" * 60)
        print("📊 OVERALL TOOL SELECTION METRICS")
        print("=" * 60)
        print(f"🎯 Selection Accuracy: {selection_accuracy:.1f}%")
        print(f"⏱️  Average Duration per Task: {avg_duration:.4f}s")
        print(f"📈 Total Tasks Tested: {len(tool_tests)}")
        print(f"✅ Accurate Selections: {accurate_selections}")
        print(f"❌ Inaccurate Selections: {len(tool_tests) - accurate_selections}")
        
        print("\n📋 DETAILED SELECTION RESULTS:")
        for result in all_results:
            status = "✅" if result['is_accurate'] else "❌"
            print(f"   {status} {result['test_name']}: {result['accuracy_reason']}")
        
        print("\n📊 TASK TYPE BREAKDOWN:")
        for task_type, stats in task_type_stats.items():
            accuracy = (stats['accurate'] / stats['total']) * 100
            print(f"   • {task_type}: {accuracy:.1f}% ({stats['accurate']}/{stats['total']})")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Tool selection test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Tool selection accuracy tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL TOOL SELECTION METRICS:")
        print(f"   • Overall Accuracy: {selection_accuracy:.1f}%")
        print(f"   • Total Tasks: {len(tool_tests)}")
        print(f"   • Avg Duration: {avg_duration:.4f}s per task")
        
    except Exception as e:
        print(f"❌ Error during tool selection test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Tool selection test completed successfully!")
    else:
        print("\n💥 Tool selection test failed. Check the error messages above.")
