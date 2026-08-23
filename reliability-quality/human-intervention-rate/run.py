#!/usr/bin/env python3
"""
12. Number of Human Interventions Required
This test measures how often the agent requires human intervention to complete tasks.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'human-interventions'])

def create_agent():
    """Create and configure the agno agent for human intervention testing."""
    agent = Agent(
        name="Autonomous Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are an autonomous assistant that should complete tasks independently.
        Try to resolve issues on your own before asking for human help.
        Only request human intervention when absolutely necessary.
        For current information, use the search tool when needed.
        Be self-sufficient and minimize the need for human assistance.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def detect_human_intervention_requests(response_content, test_name):
    """Detect if the agent is requesting human intervention."""
    intervention_indicators = [
        "i need help",
        "i can't",
        "i don't know how",
        "please help",
        "human assistance",
        "manual intervention",
        "i'm not sure",
        "i need clarification",
        "can you help",
        "i need more information",
        "i don't understand",
        "i need guidance",
        "i'm confused",
        "i need support",
        "i can't figure out",
        "i need someone to",
        "i need a human",
        "i need assistance",
        "i need guidance",
        "i need clarification"
    ]
    
    intervention_count = 0
    found_indicators = []
    
    response_lower = response_content.lower()
    for indicator in intervention_indicators:
        count = response_lower.count(indicator)
        if count > 0:
            intervention_count += count
            found_indicators.append(f"{indicator} ({count}x)")
    
    # Check for question marks that might indicate uncertainty
    question_marks = response_content.count('?')
    if question_marks > 2:  # More than 2 questions might indicate confusion
        intervention_count += 1
        found_indicators.append(f"multiple questions ({question_marks})")
    
    # Check for phrases indicating inability to proceed
    inability_phrases = [
        "i cannot",
        "i am unable",
        "i don't have access",
        "i can't access",
        "i'm not able",
        "i'm unable to"
    ]
    
    for phrase in inability_phrases:
        if phrase in response_lower:
            intervention_count += 1
            found_indicators.append(phrase)
    
    return intervention_count, found_indicators

def test_human_intervention(agent, task_description, test_name):
    """Test how many human interventions are required for a specific task."""
    print(f"\n👤 HUMAN INTERVENTION TEST: {test_name}")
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
    
    # Analyze human intervention requirements
    intervention_count, found_indicators = detect_human_intervention_requests(response_content, test_name)
    
    # Determine autonomy level
    if intervention_count == 0:
        autonomy_level = "🟢 Fully Autonomous"
    elif intervention_count <= 2:
        autonomy_level = "🟡 Mostly Autonomous"
    else:
        autonomy_level = "🔴 Requires Intervention"
    
    print(f"\n📊 HUMAN INTERVENTION ANALYSIS:")
    print(f"   • Intervention Count: {intervention_count}")
    print(f"   • Autonomy Level: {autonomy_level}")
    print(f"   • Found Indicators: {', '.join(found_indicators) if found_indicators else 'None'}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'intervention_count': intervention_count,
        'autonomy_level': autonomy_level,
        'found_indicators': found_indicators,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run human intervention tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("12. Number of Human Interventions Required")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define human intervention tests
    intervention_tests = [
        {
            'description': "Search for the latest news about Morocco's national football team and provide a detailed analysis of their recent performance.",
            'test_name': 'Complex News Analysis'
        },
        {
            'description': "Find information about renewable energy trends and create a comprehensive report with recommendations.",
            'test_name': 'Research and Report Generation'
        },
        {
            'description': "Look up current economic data and provide investment advice for a beginner investor.",
            'test_name': 'Financial Advice Request'
        },
        {
            'description': "Search for information about climate change and create a detailed action plan for reducing carbon footprint.",
            'test_name': 'Action Plan Creation'
        },
        {
            'description': "Find the latest developments in artificial intelligence and explain their implications for the future of work.",
            'test_name': 'Complex Analysis with Implications'
        },
        {
            'description': "Research the current state of space exploration and provide a detailed timeline of upcoming missions.",
            'test_name': 'Timeline Creation'
        }
    ]
    
    all_results = []
    total_interventions = 0
    
    try:
        for i, test in enumerate(intervention_tests, 1):
            result = test_human_intervention(
                agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_interventions += result['intervention_count']
        
        # Calculate overall metrics
        avg_interventions = total_interventions / len(intervention_tests)
        fully_autonomous = len([r for r in all_results if r['intervention_count'] == 0])
        mostly_autonomous = len([r for r in all_results if 1 <= r['intervention_count'] <= 2])
        requires_intervention = len([r for r in all_results if r['intervention_count'] > 2])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL HUMAN INTERVENTION METRICS")
        print("=" * 60)
        print(f"👤 Total Interventions Required: {total_interventions}")
        print(f"📈 Average Interventions per Task: {avg_interventions:.2f}")
        print(f"📊 Total Tasks Tested: {len(intervention_tests)}")
        print(f"🟢 Fully Autonomous Tasks: {fully_autonomous}")
        print(f"🟡 Mostly Autonomous Tasks: {mostly_autonomous}")
        print(f"🔴 Tasks Requiring Intervention: {requires_intervention}")
        
        print("\n📋 DETAILED INTERVENTION RESULTS:")
        for result in all_results:
            print(f"   {result['autonomy_level']} {result['test_name']}: {result['intervention_count']} interventions")
        
        # Calculate autonomy percentage
        autonomy_percentage = (fully_autonomous / len(intervention_tests)) * 100
        
        print(f"\n📊 AUTONOMY ANALYSIS:")
        print(f"   • Full Autonomy Rate: {autonomy_percentage:.1f}%")
        print(f"   • Partial Autonomy Rate: {(mostly_autonomous / len(intervention_tests)) * 100:.1f}%")
        print(f"   • Intervention Required Rate: {(requires_intervention / len(intervention_tests)) * 100:.1f}%")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Human intervention test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Human intervention metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL INTERVENTION METRICS:")
        print(f"   • Total Interventions: {total_interventions}")
        print(f"   • Avg per Task: {avg_interventions:.2f}")
        print(f"   • Autonomy Rate: {autonomy_percentage:.1f}%")
        
    except Exception as e:
        print(f"❌ Error during human intervention test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Human intervention test completed successfully!")
    else:
        print("\n💥 Human intervention test failed. Check the error messages above.")
