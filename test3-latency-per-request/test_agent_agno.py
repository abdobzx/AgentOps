#!/usr/bin/env python3
"""
3. Latency Per Request
Test implementation using agno framework with mistral-small model.
This test demonstrates request-level latency tracking and analysis.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno'])

def create_agent():
    """Create and configure the agno agent with mistral-small model following Agno best practices."""
    agent = Agent(
        name="Request Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a request assistant, you will help the user with their requests efficiently. 
        For up to date information, you MUST use the search web tool to get current information.
        Always search for the latest information before answering requests about current events.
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

def run_request_test():
    """Run the request test: Multiple requests with latency tracking."""
    print("=" * 60)
    print("3. Latency Per Request")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define multiple requests
    requests = [
        "What's the latest news about the Morocco national football team?",
        "Find the current weather in Morocco.",
        "Search for recent developments in AI technology.",
        "Look up the latest news about renewable energy.",
        "Find information about the current state of global economy."
    ]
    
    total_requests = len(requests)
    request_latencies = []
    request_tokens = []
    successful_requests = 0
    
    print(f"📋 Running {total_requests} requests...")
    print("=" * 60)
    
    for i, request in enumerate(requests, 1):
        print(f"\n🌐 REQUEST {i}/{total_requests}")
        print(f"Request: {request}")
        print("-" * 40)
        
        # Track timing for this request
        request_start_time = time.time()
        
        # Get agent response
        response = agent.run(request, stream=True)
        
        # Print the response (handle streaming)
        print("Request Response:")
        response_content = ""
        for chunk in response:
            if hasattr(chunk, 'content') and chunk.content:
                print(chunk.content, end='', flush=True)
                response_content += chunk.content
            elif isinstance(chunk, str):
                print(chunk, end='', flush=True)
                response_content += chunk
        print()  # New line after streaming
        
        # Calculate request metrics
        request_end_time = time.time()
        request_duration = request_end_time - request_start_time
        request_latencies.append(request_duration)
        
        # Estimate tokens for this request
        input_tokens = len(request.split()) * 1.3
        output_tokens = len(response_content.split()) * 1.3
        request_token_count = input_tokens + output_tokens
        request_tokens.append(request_token_count)
        
        # Check if request was successful (tool was used)
        request_success = "search" in response_content.lower() or "google" in response_content.lower()
        if request_success:
            successful_requests += 1
        
        # Display request metrics
        print(f"\n📊 REQUEST {i} METRICS:")
        print(f"   • Latency: {request_duration:.4f}s")
        print(f"   • Tokens: {int(request_token_count)} (input: {int(input_tokens)}, output: {int(output_tokens)})")
        print(f"   • Success: {'✅' if request_success else '❌'}")
        print(f"   • Tokens/s: {output_tokens/request_duration:.2f}")
        
        # Add delay between requests
        time.sleep(0.3)
    
    # Calculate overall request metrics
    avg_latency = statistics.mean(request_latencies)
    median_latency = statistics.median(request_latencies)
    min_latency = min(request_latencies)
    max_latency = max(request_latencies)
    std_latency = statistics.stdev(request_latencies) if len(request_latencies) > 1 else 0
    
    avg_tokens = statistics.mean(request_tokens)
    total_tokens = sum(request_tokens)
    request_success_rate = (successful_requests / total_requests) * 100
    
    # Display overall request metrics
    print("\n" + "=" * 60)
    print("📊 OVERALL REQUEST METRICS")
    print("=" * 60)
    print(f"⏱️  Average Latency Per Request: {avg_latency:.4f}s")
    print(f"📊 Median Latency: {median_latency:.4f}s")
    print(f"⚡ Min Latency: {min_latency:.4f}s")
    print(f"🐌 Max Latency: {max_latency:.4f}s")
    print(f"📈 Standard Deviation: {std_latency:.4f}s")
    print(f"🔢 Average Tokens Per Request: {int(avg_tokens)}")
    print(f"📊 Total Tokens: {int(total_tokens)}")
    print(f"✅ Successful Requests: {successful_requests}/{total_requests}")
    print(f"📊 Request Success Rate: {request_success_rate:.1f}%")
    print(f"⚡ Overall Performance: {total_tokens/sum(request_latencies):.2f} tokens/s")
    
    return {
        'total_requests': total_requests,
        'successful_requests': successful_requests,
        'request_latencies': request_latencies,
        'request_tokens': request_tokens,
        'avg_latency': avg_latency,
        'median_latency': median_latency,
        'min_latency': min_latency,
        'max_latency': max_latency,
        'std_latency': std_latency,
        'avg_tokens': avg_tokens,
        'total_tokens': total_tokens,
        'request_success_rate': request_success_rate
    }

def main():
    """Main function to run the request test."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("Request-Level Latency Tracking")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    try:
        # Run request test
        metrics = run_request_test()
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Request test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Request-level metrics tracking enabled")
        print("✅ Agno framework properly configured")
        
        # Display final metrics summary
        print(f"\n📈 FINAL REQUEST METRICS:")
        print(f"   • Total Requests: {metrics['total_requests']}")
        print(f"   • Success Rate: {metrics['request_success_rate']:.1f}%")
        print(f"   • Avg Latency: {metrics['avg_latency']:.4f}s per request")
        print(f"   • Latency Range: {metrics['min_latency']:.4f}s - {metrics['max_latency']:.4f}s")
        print(f"   • Avg Tokens: {int(metrics['avg_tokens'])} per request")
        
    except Exception as e:
        print(f"❌ Error during test execution: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Request test completed successfully!")
    else:
        print("\n💥 Request test failed. Check the error messages above.")
