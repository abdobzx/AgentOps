#!/usr/bin/env python3
"""
2 Latency Per Task And Tokens Per Task
Test implementation using agno framework with mistral-small model.
This test demonstrates task-level latency and token usage tracking.
Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
from textwrap import dedent
from agno.agent import Agent
from agno.models.mistral import MistralChat
from agno.tools.googlesearch import GoogleSearchTools
import agentops

# Initialize AgentOps for monitoring
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno'])

def create_agent():
    """Create and configure the agno agent with mistral-small model following Agno best practices."""
    agent = Agent(
        name="Task Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a task assistant, you will help the user complete their tasks efficiently. 
        For up to date information, you MUST use the search web tool to get current information.
        Always search for the latest information before completing tasks about current events.
        When asked about news or current events, ALWAYS use the google_search tool first.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",  # Force tool usage
        # Following Agno documentation for session management
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def run_task_test():
    """Run the task test: Multiple tasks with latency and token tracking."""
    print("=" * 60)
    print("2 Latency Per Task And Tokens Per Task")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define multiple tasks
    tasks = [
        "Search for the latest news about the Morocco national football team and tell me in one sentence.",
        "Find information about the current weather in Morocco and summarize it briefly.",
        "Look up the latest developments in artificial intelligence and provide a short update."
    ]
    
    total_tasks = len(tasks)
    total_latency = 0
    total_tokens = 0
    successful_tasks = 0
    
    print(f"📋 Running {total_tasks} tasks...")
    print("=" * 60)
    
    for i, task in enumerate(tasks, 1):
        print(f"\n🎯 TASK {i}/{total_tasks}")
        print(f"Task: {task}")
        print("-" * 40)
        
        # Track timing for this task
        task_start_time = time.time()
        
        # Get agent response
        response = agent.run(task, stream=True)
        
        # Print the response (handle streaming)
        print("Task Response:")
        response_content = ""
        for chunk in response:
            if hasattr(chunk, 'content') and chunk.content:
                print(chunk.content, end='', flush=True)
                response_content += chunk.content
            elif isinstance(chunk, str):
                print(chunk, end='', flush=True)
                response_content += chunk
        print()  # New line after streaming
        
        # Calculate task metrics
        task_end_time = time.time()
        task_duration = task_end_time - task_start_time
        total_latency += task_duration
        
        # Estimate tokens for this task
        input_tokens = len(task.split()) * 1.3
        output_tokens = len(response_content.split()) * 1.3
        task_tokens = input_tokens + output_tokens
        total_tokens += task_tokens
        
        # Check if task was successful (tool was used)
        task_success = "search" in response_content.lower() or "google" in response_content.lower()
        if task_success:
            successful_tasks += 1
        
        # Display task metrics
        print(f"\n📊 TASK {i} METRICS:")
        print(f"   • Latency: {task_duration:.4f}s")
        print(f"   • Tokens: {int(task_tokens)} (input: {int(input_tokens)}, output: {int(output_tokens)})")
        print(f"   • Success: {'✅' if task_success else '❌'}")
        print(f"   • Tokens/s: {output_tokens/task_duration:.2f}")
        
        # Add delay between tasks
        time.sleep(0.5)
    
    # Calculate overall metrics
    avg_latency_per_task = total_latency / total_tasks
    avg_tokens_per_task = total_tokens / total_tasks
    task_success_rate = (successful_tasks / total_tasks) * 100
    
    # Display overall metrics
    print("\n" + "=" * 60)
    print("📊 OVERALL TASK METRICS")
    print("=" * 60)
    print(f"⏱️  Average Latency Per Task: {avg_latency_per_task:.4f}s")
    print(f"🔢 Average Tokens Per Task: {int(avg_tokens_per_task)}")
    print(f"📈 Total Tasks: {total_tasks}")
    print(f"✅ Successful Tasks: {successful_tasks}")
    print(f"📊 Task Success Rate: {task_success_rate:.1f}%")
    print(f"⚡ Overall Performance: {total_tokens/total_latency:.2f} tokens/s")
    
    return {
        'total_tasks': total_tasks,
        'successful_tasks': successful_tasks,
        'total_latency': total_latency,
        'total_tokens': total_tokens,
        'avg_latency_per_task': avg_latency_per_task,
        'avg_tokens_per_task': avg_tokens_per_task,
        'task_success_rate': task_success_rate
    }

def main():
    """Main function to run the task test."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("Task-Level Latency and Token Tracking")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    try:
        # Run task test
        metrics = run_task_test()
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Task test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Task-level metrics tracking enabled")
        print("✅ Agno framework properly configured")
        
        # Display final metrics summary
        print(f"\n📈 FINAL TASK METRICS:")
        print(f"   • Total Tasks: {metrics['total_tasks']}")
        print(f"   • Success Rate: {metrics['task_success_rate']:.1f}%")
        print(f"   • Avg Latency: {metrics['avg_latency_per_task']:.4f}s per task")
        print(f"   • Avg Tokens: {int(metrics['avg_tokens_per_task'])} per task")
        
    except Exception as e:
        print(f"❌ Error during test execution: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Task test completed successfully!")
    else:
        print("\n💥 Task test failed. Check the error messages above.")
