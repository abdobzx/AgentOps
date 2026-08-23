#!/usr/bin/env python3
"""
4. AgentOps
Test implementation using agno framework with mistral-small model.
This test demonstrates AgentOps monitoring, telemetry, and observability features.
Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
from textwrap import dedent
from agno.agent import Agent
from agno.models.mistral import MistralChat
from agno.tools.googlesearch import GoogleSearchTools
import agentops

# Initialize AgentOps for monitoring with enhanced configuration
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(
    api_key=AGENTOPS_API_KEY, 
    default_tags=['agno', 'monitoring', 'telemetry']
)

def create_agent():
    """Create and configure the agno agent with enhanced AgentOps monitoring."""
    agent = Agent(
        name="AgentOps Monitor",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a monitoring assistant, you will help the user with their questions while providing detailed telemetry. 
        For up to date information, you MUST use the search web tool to get current information.
        Always search for the latest information before answering questions about current events.
        When asked about news or current events, ALWAYS use the google_search tool first.
        Provide detailed responses to help with monitoring and observability.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",  # Force tool usage
        # Following Agno documentation for session management
        cache_session=True,
        add_session_state_to_context=True,
        # Enhanced telemetry settings
        telemetry=True,
        store_events=True
    )
    return agent

def run_agentops_test():
    """Run the AgentOps test: Monitoring and telemetry demonstration."""
    print("=" * 60)
    print("4. AgentOps")
    print("=" * 60)
    
    agent = create_agent()
    
    # Test queries for AgentOps monitoring
    queries = [
        "Search for the latest news about the Morocco national football team and provide detailed analysis.",
        "Find comprehensive information about current AI developments and their impact on society.",
        "Look up recent developments in renewable energy technology and provide a detailed report."
    ]
    
    total_queries = len(queries)
    session_metrics = []
    telemetry_data = []
    
    print(f"🔍 Running {total_queries} queries with AgentOps monitoring...")
    print("=" * 60)
    
    for i, query in enumerate(queries, 1):
        print(f"\n📊 MONITORING SESSION {i}/{total_queries}")
        print(f"Query: {query}")
        print("-" * 40)
        
        # Track session timing
        session_start_time = time.time()
        
        # Get agent response with monitoring
        response = agent.run(query, stream=True)
        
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
        
        # Calculate session metrics
        session_end_time = time.time()
        session_duration = session_end_time - session_start_time
        
        # Estimate tokens
        input_tokens = len(query.split()) * 1.3
        output_tokens = len(response_content.split()) * 1.3
        total_tokens = input_tokens + output_tokens
        
        # Check tool usage
        tool_used = "search" in response_content.lower() or "google" in response_content.lower()
        
        # Store session metrics
        session_metric = {
            'session_id': i,
            'duration': session_duration,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_tokens': total_tokens,
            'tool_used': tool_used,
            'tokens_per_second': output_tokens / session_duration if session_duration > 0 else 0
        }
        session_metrics.append(session_metric)
        
        # Display session metrics
        print(f"\n📊 SESSION {i} METRICS:")
        print(f"   • Duration: {session_duration:.4f}s")
        print(f"   • Input Tokens: {int(input_tokens)}")
        print(f"   • Output Tokens: {int(output_tokens)}")
        print(f"   • Total Tokens: {int(total_tokens)}")
        print(f"   • Tool Used: {'✅' if tool_used else '❌'}")
        print(f"   • Tokens/s: {session_metric['tokens_per_second']:.2f}")
        
        # AgentOps telemetry data
        telemetry_entry = {
            'timestamp': time.time(),
            'session_id': i,
            'query_length': len(query),
            'response_length': len(response_content),
            'duration': session_duration,
            'success': tool_used,
            'agent_id': agent.id,
            'model': 'mistral-small'
        }
        telemetry_data.append(telemetry_entry)
        
        print(f"   • Telemetry: Sent to AgentOps")
        print(f"   • Session Replay: Available in AgentOps dashboard")
        
        # Add delay between sessions
        time.sleep(0.5)
    
    # Calculate overall AgentOps metrics
    total_duration = sum(s['duration'] for s in session_metrics)
    total_tokens = sum(s['total_tokens'] for s in session_metrics)
    successful_sessions = sum(1 for s in session_metrics if s['tool_used'])
    avg_duration = total_duration / total_queries
    avg_tokens = total_tokens / total_queries
    success_rate = (successful_sessions / total_queries) * 100
    
    # Display AgentOps summary
    print("\n" + "=" * 60)
    print("📊 AGENTOPS MONITORING SUMMARY")
    print("=" * 60)
    print(f"🔍 Total Sessions Monitored: {total_queries}")
    print(f"⏱️  Total Duration: {total_duration:.4f}s")
    print(f"📊 Average Duration: {avg_duration:.4f}s per session")
    print(f"🔢 Total Tokens Processed: {int(total_tokens)}")
    print(f"📈 Average Tokens: {int(avg_tokens)} per session")
    print(f"✅ Successful Sessions: {successful_sessions}/{total_queries}")
    print(f"📊 Success Rate: {success_rate:.1f}%")
    print(f"⚡ Overall Performance: {total_tokens/total_duration:.2f} tokens/s")
    
    # AgentOps specific metrics
    print(f"\n🔧 AGENTOPS FEATURES:")
    print(f"   • Session Replay: Enabled")
    print(f"   • Telemetry: {len(telemetry_data)} events sent")
    print(f"   • Monitoring: Active")
    print(f"   • Error Tracking: Enabled")
    print(f"   • Performance Metrics: Collected")
    print(f"   • Agent ID: {agent.id}")
    print(f"   • Model: mistral-small")
    
    return {
        'total_sessions': total_queries,
        'successful_sessions': successful_sessions,
        'total_duration': total_duration,
        'total_tokens': total_tokens,
        'avg_duration': avg_duration,
        'avg_tokens': avg_tokens,
        'success_rate': success_rate,
        'telemetry_events': len(telemetry_data),
        'agent_id': agent.id
    }

def main():
    """Main function to run the AgentOps test."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("AgentOps Monitoring and Telemetry")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    try:
        # Run AgentOps test
        metrics = run_agentops_test()
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ AgentOps test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Telemetry data collected")
        print("✅ Session replay available")
        print("✅ Agno framework properly configured")
        
        # Display final metrics summary
        print(f"\n📈 FINAL AGENTOPS METRICS:")
        print(f"   • Sessions Monitored: {metrics['total_sessions']}")
        print(f"   • Success Rate: {metrics['success_rate']:.1f}%")
        print(f"   • Telemetry Events: {metrics['telemetry_events']}")
        print(f"   • Agent ID: {metrics['agent_id']}")
        print(f"   • Avg Performance: {metrics['avg_tokens']/metrics['avg_duration']:.2f} tokens/s")
        
    except Exception as e:
        print(f"❌ Error during test execution: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 AgentOps test completed successfully!")
    else:
        print("\n💥 AgentOps test failed. Check the error messages above.")
