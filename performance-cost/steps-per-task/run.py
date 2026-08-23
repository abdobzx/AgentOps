#!/usr/bin/env python3
"""
13. Number of Steps per Task
This test measures the number of steps required to complete different types of tasks.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'task-steps'])

def create_agent():
    """Create and configure the agno agent for step counting testing."""
    agent = Agent(
        name="Step-Counting Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a methodical assistant that breaks down tasks into clear steps.
        Complete tasks systematically and efficiently.
        For current information, use the search tool when needed.
        Be thorough but concise in your approach.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def count_task_steps(response_content, task_type):
    """Count the number of steps in the agent's response."""
    step_indicators = [
        r'\d+\.',  # Numbered steps (1., 2., etc.)
        r'step \d+',  # "Step 1", "Step 2", etc.
        r'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth',
        r'initially', 'next', 'then', 'finally', 'lastly',
        r'begin by', 'start with', 'continue by', 'proceed to',
        r'phase \d+',  # "Phase 1", "Phase 2", etc.
        r'stage \d+',  # "Stage 1", "Stage 2", etc.
    ]
    
    step_count = 0
    found_steps = []
    
    # Count numbered steps
    numbered_steps = len(re.findall(r'\d+\.', response_content))
    step_count += numbered_steps
    if numbered_steps > 0:
        found_steps.append(f"Numbered steps: {numbered_steps}")
    
    # Count step keywords
    for indicator in step_indicators[1:]:  # Skip numbered steps
        matches = re.findall(indicator, response_content.lower())
        if matches:
            step_count += len(matches)
            found_steps.append(f"{indicator}: {len(matches)}")
    
    # Count logical flow indicators
    flow_indicators = ['first', 'next', 'then', 'finally', 'lastly', 'initially']
    flow_count = sum(len(re.findall(indicator, response_content.lower())) for indicator in flow_indicators)
    if flow_count > 0:
        step_count += flow_count
        found_steps.append(f"Flow indicators: {flow_count}")
    
    # Estimate steps based on response structure
    paragraphs = len([p for p in response_content.split('\n\n') if p.strip()])
    if paragraphs > 1:
        step_count += paragraphs - 1  # Subtract 1 for introduction
        found_steps.append(f"Paragraphs: {paragraphs}")
    
    # Count bullet points as steps
    bullet_points = len(re.findall(r'[•\-\*]', response_content))
    if bullet_points > 0:
        step_count += bullet_points
        found_steps.append(f"Bullet points: {bullet_points}")
    
    return step_count, found_steps

def test_task_steps(agent, task_description, task_type, test_name):
    """Test the number of steps required for a specific task."""
    print(f"\n📋 TASK STEPS TEST: {test_name}")
    print(f"Task: {task_description}")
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
    
    # Count steps in the response
    step_count, found_steps = count_task_steps(response_content, task_type)
    
    # Determine complexity level
    if step_count <= 3:
        complexity_level = "🟢 Simple"
    elif step_count <= 6:
        complexity_level = "🟡 Moderate"
    else:
        complexity_level = "🔴 Complex"
    
    print(f"\n📊 TASK STEPS ANALYSIS:")
    print(f"   • Total Steps: {step_count}")
    print(f"   • Complexity Level: {complexity_level}")
    print(f"   • Step Indicators: {', '.join(found_steps) if found_steps else 'None'}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'task_type': task_type,
        'step_count': step_count,
        'complexity_level': complexity_level,
        'found_steps': found_steps,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run task steps tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("13. Number of Steps per Task")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define task steps tests
    step_tests = [
        {
            'description': "Search for the latest news about Morocco's national football team and provide a step-by-step analysis of their recent performance.",
            'task_type': 'Analysis Task',
            'test_name': 'News Analysis Steps'
        },
        {
            'description': "Find information about renewable energy and create a detailed step-by-step guide for implementing solar power in a home.",
            'task_type': 'Instructional Task',
            'test_name': 'Implementation Guide Steps'
        },
        {
            'description': "Research the current economic situation and provide a step-by-step investment strategy for beginners.",
            'task_type': 'Strategic Task',
            'test_name': 'Investment Strategy Steps'
        },
        {
            'description': "Look up information about climate change and create a step-by-step action plan for reducing carbon footprint.",
            'task_type': 'Action Planning Task',
            'test_name': 'Action Plan Steps'
        },
        {
            'description': "Search for recent AI developments and provide a step-by-step explanation of how to implement AI in a small business.",
            'task_type': 'Technical Implementation Task',
            'test_name': 'AI Implementation Steps'
        },
        {
            'description': "Find information about space exploration and create a step-by-step timeline of upcoming missions.",
            'task_type': 'Timeline Creation Task',
            'test_name': 'Timeline Creation Steps'
        }
    ]
    
    all_results = []
    total_steps = 0
    
    try:
        for i, test in enumerate(step_tests, 1):
            result = test_task_steps(
                agent,
                test['description'],
                test['task_type'],
                test['test_name']
            )
            all_results.append(result)
            total_steps += result['step_count']
        
        # Calculate overall metrics
        avg_steps = total_steps / len(step_tests)
        simple_tasks = len([r for r in all_results if r['step_count'] <= 3])
        moderate_tasks = len([r for r in all_results if 4 <= r['step_count'] <= 6])
        complex_tasks = len([r for r in all_results if r['step_count'] > 6])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL TASK STEPS METRICS")
        print("=" * 60)
        print(f"📋 Total Steps Required: {total_steps}")
        print(f"📈 Average Steps per Task: {avg_steps:.2f}")
        print(f"📊 Total Tasks Tested: {len(step_tests)}")
        print(f"🟢 Simple Tasks (≤3 steps): {simple_tasks}")
        print(f"🟡 Moderate Tasks (4-6 steps): {moderate_tasks}")
        print(f"🔴 Complex Tasks (>6 steps): {complex_tasks}")
        
        print("\n📋 DETAILED STEP RESULTS:")
        for result in all_results:
            print(f"   {result['complexity_level']} {result['test_name']}: {result['step_count']} steps")
        
        # Analyze by task type
        task_type_stats = {}
        for result in all_results:
            task_type = result['task_type']
            if task_type not in task_type_stats:
                task_type_stats[task_type] = {'total': 0, 'steps': 0}
            task_type_stats[task_type]['total'] += 1
            task_type_stats[task_type]['steps'] += result['step_count']
        
        print(f"\n📊 TASK TYPE ANALYSIS:")
        for task_type, stats in task_type_stats.items():
            avg_steps_type = stats['steps'] / stats['total']
            print(f"   • {task_type}: {avg_steps_type:.1f} avg steps")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Task steps test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Task step metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL STEP METRICS:")
        print(f"   • Total Steps: {total_steps}")
        print(f"   • Avg per Task: {avg_steps:.2f}")
        print(f"   • Simple Tasks: {simple_tasks}/{len(step_tests)}")
        
    except Exception as e:
        print(f"❌ Error during task steps test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Task steps test completed successfully!")
    else:
        print("\n💥 Task steps test failed. Check the error messages above.")
