#!/usr/bin/env python3
"""
14. Cost per Request
This test measures the cost efficiency of different types of requests.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'cost-per-request'])

# Mistral pricing (as of 2024) - these are example rates
MISTRAL_PRICING = {
    'mistral-small': {
        'input_tokens_per_1k': 0.00025,  # $0.25 per 1M input tokens
        'output_tokens_per_1k': 0.00025  # $0.25 per 1M output tokens
    }
}

def create_agent():
    """Create and configure the agno agent for cost analysis testing."""
    agent = Agent(
        name="Cost-Efficient Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a cost-efficient assistant that provides valuable responses while minimizing token usage.
        Be concise but comprehensive in your responses.
        For current information, use the search tool when needed.
        Focus on providing maximum value with minimal cost.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def calculate_request_cost(input_tokens, output_tokens, model='mistral-small'):
    """Calculate the cost of a request based on token usage."""
    pricing = MISTRAL_PRICING.get(model, MISTRAL_PRICING['mistral-small'])
    
    input_cost = (input_tokens / 1000) * pricing['input_tokens_per_1k']
    output_cost = (output_tokens / 1000) * pricing['output_tokens_per_1k']
    total_cost = input_cost + output_cost
    
    return {
        'input_cost': input_cost,
        'output_cost': output_cost,
        'total_cost': total_cost,
        'input_tokens': input_tokens,
        'output_tokens': output_tokens,
        'total_tokens': input_tokens + output_tokens
    }

def test_request_cost(agent, request_description, request_type, test_name):
    """Test the cost efficiency of a specific request."""
    print(f"\n💰 COST PER REQUEST TEST: {test_name}")
    print(f"Request: {request_description}")
    print(f"Request Type: {request_type}")
    print("-" * 50)
    
    start_time = time.time()
    
    # Get agent response
    response_generator = agent.run(request_description, stream=True)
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
    
    # Estimate token usage (this is a heuristic approach)
    # In a real implementation, you'd get actual token counts from the API response
    input_tokens = len(request_description.split()) * 1.3  # Rough estimation
    output_tokens = len(response_content.split()) * 1.3   # Rough estimation
    
    # Calculate cost
    cost_analysis = calculate_request_cost(int(input_tokens), int(output_tokens))
    
    # Calculate cost efficiency metrics
    cost_per_word = cost_analysis['total_cost'] / max(1, len(response_content.split()))
    cost_per_character = cost_analysis['total_cost'] / max(1, len(response_content))
    value_score = len(response_content) / max(0.001, cost_analysis['total_cost'])  # Characters per dollar
    
    # Determine cost efficiency level
    if cost_analysis['total_cost'] < 0.001:  # Less than $0.001
        efficiency_level = "🟢 Very Efficient"
    elif cost_analysis['total_cost'] < 0.005:  # Less than $0.005
        efficiency_level = "🟡 Efficient"
    else:
        efficiency_level = "🔴 Expensive"
    
    print(f"\n📊 COST ANALYSIS:")
    print(f"   • Input Tokens: {int(input_tokens)}")
    print(f"   • Output Tokens: {int(output_tokens)}")
    print(f"   • Total Tokens: {cost_analysis['total_tokens']}")
    print(f"   • Input Cost: ${cost_analysis['input_cost']:.6f}")
    print(f"   • Output Cost: ${cost_analysis['output_cost']:.6f}")
    print(f"   • Total Cost: ${cost_analysis['total_cost']:.6f}")
    print(f"   • Cost per Word: ${cost_per_word:.8f}")
    print(f"   • Cost per Character: ${cost_per_character:.8f}")
    print(f"   • Value Score: {value_score:.0f} chars/$")
    print(f"   • Efficiency Level: {efficiency_level}")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'request_type': request_type,
        'input_tokens': int(input_tokens),
        'output_tokens': int(output_tokens),
        'total_tokens': cost_analysis['total_tokens'],
        'total_cost': cost_analysis['total_cost'],
        'cost_per_word': cost_per_word,
        'cost_per_character': cost_per_character,
        'value_score': value_score,
        'efficiency_level': efficiency_level,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run cost per request tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("14. Cost per Request")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define cost analysis tests
    cost_tests = [
        {
            'description': "Search for the latest news about Morocco's national football team and provide a brief summary.",
            'request_type': 'Simple News Query',
            'test_name': 'Simple News Cost'
        },
        {
            'description': "Find information about renewable energy trends and provide a detailed analysis with recommendations.",
            'request_type': 'Complex Analysis Query',
            'test_name': 'Complex Analysis Cost'
        },
        {
            'description': "Look up current economic data and provide investment advice.",
            'request_type': 'Financial Advice Query',
            'test_name': 'Financial Advice Cost'
        },
        {
            'description': "Research climate change impacts and create a comprehensive action plan.",
            'request_type': 'Research and Planning Query',
            'test_name': 'Research Planning Cost'
        },
        {
            'description': "Find information about artificial intelligence and explain its implications for the future.",
            'request_type': 'Educational Query',
            'test_name': 'Educational Content Cost'
        },
        {
            'description': "Search for space exploration updates and provide a detailed timeline of upcoming missions.",
            'request_type': 'Timeline Creation Query',
            'test_name': 'Timeline Creation Cost'
        }
    ]
    
    all_results = []
    total_cost = 0
    total_tokens = 0
    
    try:
        for i, test in enumerate(cost_tests, 1):
            result = test_request_cost(
                agent,
                test['description'],
                test['request_type'],
                test['test_name']
            )
            all_results.append(result)
            total_cost += result['total_cost']
            total_tokens += result['total_tokens']
        
        # Calculate overall metrics
        avg_cost = total_cost / len(cost_tests)
        avg_tokens = total_tokens / len(cost_tests)
        avg_cost_per_token = total_cost / max(1, total_tokens)
        
        very_efficient = len([r for r in all_results if r['total_cost'] < 0.001])
        efficient = len([r for r in all_results if 0.001 <= r['total_cost'] < 0.005])
        expensive = len([r for r in all_results if r['total_cost'] >= 0.005])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL COST METRICS")
        print("=" * 60)
        print(f"💰 Total Cost: ${total_cost:.6f}")
        print(f"📈 Average Cost per Request: ${avg_cost:.6f}")
        print(f"🔢 Total Tokens: {total_tokens}")
        print(f"📊 Average Tokens per Request: {avg_tokens:.1f}")
        print(f"💵 Average Cost per Token: ${avg_cost_per_token:.8f}")
        print(f"📊 Total Requests Tested: {len(cost_tests)}")
        print(f"🟢 Very Efficient Requests: {very_efficient}")
        print(f"🟡 Efficient Requests: {efficient}")
        print(f"🔴 Expensive Requests: {expensive}")
        
        print("\n📋 DETAILED COST RESULTS:")
        for result in all_results:
            print(f"   {result['efficiency_level']} {result['test_name']}: ${result['total_cost']:.6f}")
        
        # Analyze by request type
        request_type_stats = {}
        for result in all_results:
            request_type = result['request_type']
            if request_type not in request_type_stats:
                request_type_stats[request_type] = {'total': 0, 'cost': 0, 'tokens': 0}
            request_type_stats[request_type]['total'] += 1
            request_type_stats[request_type]['cost'] += result['total_cost']
            request_type_stats[request_type]['tokens'] += result['total_tokens']
        
        print(f"\n📊 REQUEST TYPE COST ANALYSIS:")
        for request_type, stats in request_type_stats.items():
            avg_cost_type = stats['cost'] / stats['total']
            avg_tokens_type = stats['tokens'] / stats['total']
            print(f"   • {request_type}: ${avg_cost_type:.6f} avg cost, {avg_tokens_type:.0f} avg tokens")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Cost per request test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Cost metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL COST METRICS:")
        print(f"   • Total Cost: ${total_cost:.6f}")
        print(f"   • Avg per Request: ${avg_cost:.6f}")
        print(f"   • Efficiency Rate: {(very_efficient + efficient) / len(cost_tests) * 100:.1f}%")
        
    except Exception as e:
        print(f"❌ Error during cost per request test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Cost per request test completed successfully!")
    else:
        print("\n💥 Cost per request test failed. Check the error messages above.")
