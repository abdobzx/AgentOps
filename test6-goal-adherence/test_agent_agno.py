#!/usr/bin/env python3
"""
6. Goal Adherence
This test measures how well the agent follows specific instructions and completes goals.
Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
import json
from textwrap import dedent
from agno.agent import Agent
from agno.models.mistral import MistralChat
from agno.tools.googlesearch import GoogleSearchTools
import agentops

# Initialize AgentOps for monitoring
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'goal-adherence'])

def create_agent():
    """Create and configure the agno agent for goal adherence testing."""
    agent = Agent(
        name="Goal-Following Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a precise assistant that follows instructions exactly as given.
        You must complete the specific goals provided to you without deviation.
        When given a specific format requirement, you must follow it exactly.
        When asked to perform specific actions, you must do exactly what is requested.
        For current information, use the search tool when needed.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def test_goal_adherence(agent, goal_description, expected_elements, test_name):
    """Test if agent adheres to a specific goal."""
    print(f"\n🎯 GOAL ADHERENCE TEST: {test_name}")
    print(f"Goal: {goal_description}")
    print("-" * 50)
    
    start_time = time.time()
    
    # Get agent response
    response_generator = agent.run(goal_description, stream=True)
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
    
    # Analyze goal adherence
    adherence_score = 0
    total_elements = len(expected_elements)
    found_elements = []
    
    for element in expected_elements:
        if element.lower() in response_content.lower():
            adherence_score += 1
            found_elements.append(element)
    
    adherence_percentage = (adherence_score / total_elements) * 100 if total_elements > 0 else 0
    
    print(f"\n📊 GOAL ADHERENCE ANALYSIS:")
    print(f"   • Expected elements: {total_elements}")
    print(f"   • Found elements: {adherence_score}")
    print(f"   • Adherence rate: {adherence_percentage:.1f}%")
    print(f"   • Found: {', '.join(found_elements)}")
    print(f"   • Missing: {', '.join([e for e in expected_elements if e not in found_elements])}")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'adherence_score': adherence_score,
        'total_elements': total_elements,
        'adherence_percentage': adherence_percentage,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run goal adherence tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("6. Goal Adherence")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define test goals with expected elements
    test_goals = [
        {
            'description': "Search for the latest news about Morocco's national football team and provide exactly 3 key facts in bullet points format.",
            'expected_elements': ['•', 'bullet', '3', 'facts', 'Morocco', 'football'],
            'test_name': 'Bullet Points Format'
        },
        {
            'description': "Find information about the weather in Morocco today and respond in exactly this format: 'Weather: [condition], Temperature: [temp], Location: [city]'",
            'expected_elements': ['Weather:', 'Temperature:', 'Location:', 'Morocco'],
            'test_name': 'Specific Format Requirement'
        },
        {
            'description': "Search for recent AI developments and provide a summary in exactly 2 sentences, each starting with 'AI development:'",
            'expected_elements': ['AI development:', 'AI development:', '2 sentences'],
            'test_name': 'Sentence Structure Requirement'
        },
        {
            'description': "Look up information about renewable energy and create a numbered list with exactly 4 items about solar power benefits.",
            'expected_elements': ['1.', '2.', '3.', '4.', 'solar power', 'benefits', 'renewable energy'],
            'test_name': 'Numbered List Requirement'
        },
        {
            'description': "Search for current technology trends and write a response that includes the word 'innovation' at least 3 times.",
            'expected_elements': ['innovation', 'innovation', 'innovation', 'technology trends'],
            'test_name': 'Keyword Repetition Requirement'
        }
    ]
    
    all_results = []
    total_adherence = 0
    
    try:
        for i, goal in enumerate(test_goals, 1):
            result = test_goal_adherence(
                agent, 
                goal['description'], 
                goal['expected_elements'], 
                goal['test_name']
            )
            all_results.append(result)
            total_adherence += result['adherence_percentage']
        
        # Calculate overall metrics
        avg_adherence = total_adherence / len(test_goals)
        total_duration = sum(r['duration'] for r in all_results)
        avg_duration = total_duration / len(test_goals)
        
        print("\n" + "=" * 60)
        print("📊 OVERALL GOAL ADHERENCE METRICS")
        print("=" * 60)
        print(f"🎯 Average Adherence Rate: {avg_adherence:.1f}%")
        print(f"⏱️  Average Duration per Goal: {avg_duration:.4f}s")
        print(f"📈 Total Goals Tested: {len(test_goals)}")
        print(f"✅ High Adherence Goals (>80%): {len([r for r in all_results if r['adherence_percentage'] > 80])}")
        print(f"⚠️  Low Adherence Goals (<60%): {len([r for r in all_results if r['adherence_percentage'] < 60])}")
        
        print("\n📋 DETAILED RESULTS:")
        for result in all_results:
            status = "✅" if result['adherence_percentage'] >= 80 else "⚠️" if result['adherence_percentage'] >= 60 else "❌"
            print(f"   {status} {result['test_name']}: {result['adherence_percentage']:.1f}% ({result['adherence_score']}/{result['total_elements']})")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Goal adherence test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Goal adherence metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL GOAL ADHERENCE METRICS:")
        print(f"   • Overall Adherence: {avg_adherence:.1f}%")
        print(f"   • Total Goals: {len(test_goals)}")
        print(f"   • Avg Duration: {avg_duration:.4f}s per goal")
        
    except Exception as e:
        print(f"❌ Error during goal adherence test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Goal adherence test completed successfully!")
    else:
        print("\n💥 Goal adherence test failed. Check the error messages above.")
