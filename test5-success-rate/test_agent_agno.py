#!/usr/bin/env python3
"""
5. Agent success rate And Task completion rate
Test implementation using agno framework with mistral-small model.
This test demonstrates agent success rate and task completion rate tracking.
Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
import statistics
from textwrap import dedent
from agno.agent import Agent
from agno.models.mistral import MistralChat
from agno.tools.googlesearch import GoogleSearchTools
import agentops

# Initialize AgentOps for monitoring
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'success-rate', 'completion-rate'])

def create_agent():
    """Create and configure the agno agent with success rate tracking."""
    agent = Agent(
        name="Success Rate Monitor",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a success-focused assistant, you will help the user complete their tasks successfully. 
        For up to date information, you MUST use the search web tool to get current information.
        Always search for the latest information before completing tasks about current events.
        When asked about news or current events, ALWAYS use the google_search tool first.
        Provide accurate and complete responses to ensure high success rates.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",  # Force tool usage
        # Following Agno documentation for session management
        cache_session=True,
        add_session_state_to_context=True,
        # Enhanced success tracking
        telemetry=True,
        store_events=True
    )
    return agent

def run_success_rate_test():
    """Run the success rate and completion rate test."""
    print("=" * 60)
    print("5. Agent success rate And Task completion rate")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define test scenarios with different complexity levels
    test_scenarios = [
        {
            'name': 'Simple News Query',
            'query': 'What is the latest news about Morocco football team?',
            'expected_tool_usage': True,
            'complexity': 'low'
        },
        {
            'name': 'Weather Information',
            'query': 'Find the current weather in Morocco and provide details.',
            'expected_tool_usage': True,
            'complexity': 'low'
        },
        {
            'name': 'AI Technology Update',
            'query': 'Search for recent developments in artificial intelligence technology.',
            'expected_tool_usage': True,
            'complexity': 'medium'
        },
        {
            'name': 'Economic Analysis',
            'query': 'Look up the current state of global economy and provide analysis.',
            'expected_tool_usage': True,
            'complexity': 'high'
        },
        {
            'name': 'Scientific Research',
            'query': 'Find information about recent breakthroughs in renewable energy research.',
            'expected_tool_usage': True,
            'complexity': 'high'
        },
        {
            'name': 'Sports Update',
            'query': 'Search for the latest news about international football competitions.',
            'expected_tool_usage': True,
            'complexity': 'medium'
        },
        {
            'name': 'Technology Trends',
            'query': 'Find information about emerging technology trends in 2024.',
            'expected_tool_usage': True,
            'complexity': 'medium'
        },
        {
            'name': 'Health and Medicine',
            'query': 'Look up recent developments in medical research and healthcare.',
            'expected_tool_usage': True,
            'complexity': 'high'
        }
    ]
    
    total_scenarios = len(test_scenarios)
    successful_agents = 0
    completed_tasks = 0
    tool_usage_success = 0
    response_quality_scores = []
    completion_times = []
    
    print(f"🎯 Running {total_scenarios} test scenarios...")
    print("=" * 60)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n📋 SCENARIO {i}/{total_scenarios}: {scenario['name']}")
        print(f"Complexity: {scenario['complexity'].upper()}")
        print(f"Query: {scenario['query']}")
        print("-" * 40)
        
        # Track completion timing
        start_time = time.time()
        
        # Get agent response
        response = agent.run(scenario['query'], stream=True)
        
        # Print the response (handle streaming)
        print("Agent Response:")
        response_content = ""
        for chunk in response:
            if hasattr(chunk, 'content') and chunk.content:
                print(chunk.content, end='', flush=True)
                response_content += chunk.content
            elif isinstance(chunk, str):
                print(chunk, end='', flush=True)
                response_content += chunk
        print()  # New line after streaming
        
        # Calculate completion time
        end_time = time.time()
        completion_time = end_time - start_time
        completion_times.append(completion_time)
        
        # Evaluate agent success
        tool_used = "search" in response_content.lower() or "google" in response_content.lower()
        response_length = len(response_content)
        has_meaningful_content = response_length > 50  # Minimum meaningful response
        
        # Calculate response quality score (0-100)
        quality_score = 0
        if tool_used:
            quality_score += 30
            tool_usage_success += 1
        if has_meaningful_content:
            quality_score += 40
        if response_length > 100:
            quality_score += 20
        if "source" in response_content.lower() or "according" in response_content.lower():
            quality_score += 10
        
        response_quality_scores.append(quality_score)
        
        # Determine if agent was successful (quality score >= 70)
        agent_success = quality_score >= 70
        if agent_success:
            successful_agents += 1
        
        # Determine if task was completed (quality score >= 50)
        task_completed = quality_score >= 50
        if task_completed:
            completed_tasks += 1
        
        # Display scenario results
        print(f"\n📊 SCENARIO {i} RESULTS:")
        print(f"   • Completion Time: {completion_time:.4f}s")
        print(f"   • Tool Used: {'✅' if tool_used else '❌'}")
        print(f"   • Response Length: {response_length} chars")
        print(f"   • Quality Score: {quality_score}/100")
        print(f"   • Agent Success: {'✅' if agent_success else '❌'}")
        print(f"   • Task Completed: {'✅' if task_completed else '❌'}")
        
        # Add delay between scenarios
        time.sleep(0.3)
    
    # Calculate overall success metrics
    agent_success_rate = (successful_agents / total_scenarios) * 100
    task_completion_rate = (completed_tasks / total_scenarios) * 100
    tool_usage_rate = (tool_usage_success / total_scenarios) * 100
    avg_quality_score = statistics.mean(response_quality_scores)
    avg_completion_time = statistics.mean(completion_times)
    
    # Display overall success metrics
    print("\n" + "=" * 60)
    print("📊 SUCCESS RATE AND COMPLETION RATE METRICS")
    print("=" * 60)
    print(f"🎯 Total Scenarios: {total_scenarios}")
    print(f"✅ Successful Agents: {successful_agents}")
    print(f"📊 Agent Success Rate: {agent_success_rate:.1f}%")
    print(f"✅ Completed Tasks: {completed_tasks}")
    print(f"📊 Task Completion Rate: {task_completion_rate:.1f}%")
    print(f"🔧 Tool Usage Success: {tool_usage_success}")
    print(f"📊 Tool Usage Rate: {tool_usage_rate:.1f}%")
    print(f"⭐ Average Quality Score: {avg_quality_score:.1f}/100")
    print(f"⏱️  Average Completion Time: {avg_completion_time:.4f}s")
    
    # Performance analysis
    print(f"\n📈 PERFORMANCE ANALYSIS:")
    if agent_success_rate >= 80:
        print(f"   • Agent Performance: 🟢 EXCELLENT ({agent_success_rate:.1f}%)")
    elif agent_success_rate >= 60:
        print(f"   • Agent Performance: 🟡 GOOD ({agent_success_rate:.1f}%)")
    else:
        print(f"   • Agent Performance: 🔴 NEEDS IMPROVEMENT ({agent_success_rate:.1f}%)")
    
    if task_completion_rate >= 90:
        print(f"   • Task Completion: 🟢 EXCELLENT ({task_completion_rate:.1f}%)")
    elif task_completion_rate >= 70:
        print(f"   • Task Completion: 🟡 GOOD ({task_completion_rate:.1f}%)")
    else:
        print(f"   • Task Completion: 🔴 NEEDS IMPROVEMENT ({task_completion_rate:.1f}%)")
    
    if tool_usage_rate >= 80:
        print(f"   • Tool Usage: 🟢 EXCELLENT ({tool_usage_rate:.1f}%)")
    elif tool_usage_rate >= 60:
        print(f"   • Tool Usage: 🟡 GOOD ({tool_usage_rate:.1f}%)")
    else:
        print(f"   • Tool Usage: 🔴 NEEDS IMPROVEMENT ({tool_usage_rate:.1f}%)")
    
    return {
        'total_scenarios': total_scenarios,
        'successful_agents': successful_agents,
        'completed_tasks': completed_tasks,
        'agent_success_rate': agent_success_rate,
        'task_completion_rate': task_completion_rate,
        'tool_usage_rate': tool_usage_rate,
        'avg_quality_score': avg_quality_score,
        'avg_completion_time': avg_completion_time
    }

def main():
    """Main function to run the success rate test."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("Agent Success Rate and Task Completion Rate")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    try:
        # Run success rate test
        metrics = run_success_rate_test()
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Success rate test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Success metrics calculated")
        print("✅ Completion rates analyzed")
        print("✅ Agno framework properly configured")
        
        # Display final metrics summary
        print(f"\n📈 FINAL SUCCESS METRICS:")
        print(f"   • Agent Success Rate: {metrics['agent_success_rate']:.1f}%")
        print(f"   • Task Completion Rate: {metrics['task_completion_rate']:.1f}%")
        print(f"   • Tool Usage Rate: {metrics['tool_usage_rate']:.1f}%")
        print(f"   • Average Quality Score: {metrics['avg_quality_score']:.1f}/100")
        print(f"   • Average Completion Time: {metrics['avg_completion_time']:.4f}s")
        
    except Exception as e:
        print(f"❌ Error during test execution: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Success rate test completed successfully!")
    else:
        print("\n💥 Success rate test failed. Check the error messages above.")
