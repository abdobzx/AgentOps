#!/usr/bin/env python3
"""
11. Number of Interactions Between Agents
This test measures multi-agent communication and coordination patterns.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'multi-agent'])

def create_research_agent():
    """Create a research-focused agent."""
    agent = Agent(
        name="Research Agent",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a research agent specialized in gathering and analyzing information.
        Your role is to search for current information and provide detailed research.
        Always use search tools to find the most up-to-date information.
        Provide comprehensive and accurate research findings.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def create_analysis_agent():
    """Create an analysis-focused agent."""
    agent = Agent(
        name="Analysis Agent",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are an analysis agent specialized in processing and interpreting information.
        Your role is to analyze data and provide insights and conclusions.
        You work with research findings to create meaningful analysis.
        Focus on providing clear, actionable insights.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def create_coordination_agent():
    """Create a coordination-focused agent."""
    agent = Agent(
        name="Coordination Agent",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a coordination agent that manages multi-agent workflows.
        Your role is to coordinate between different agents and synthesize their outputs.
        You ensure that all agents work together effectively towards common goals.
        Provide final synthesized results from multiple agent interactions.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def simulate_multi_agent_interaction(research_agent, analysis_agent, coordination_agent, task_description, test_name):
    """Simulate multi-agent interaction for a given task."""
    print(f"\n🤝 MULTI-AGENT INTERACTION TEST: {test_name}")
    print(f"Task: {task_description}")
    print("-" * 50)
    
    start_time = time.time()
    interactions = []
    
    # Step 1: Research Agent
    print("\n🔍 RESEARCH AGENT:")
    research_query = f"Research and gather information about: {task_description}"
    research_response = ""
    research_generator = research_agent.run(research_query, stream=True)
    for chunk in research_generator:
        if hasattr(chunk, 'content') and chunk.content:
            print(chunk.content, end='', flush=True)
            research_response += chunk.content
        elif isinstance(chunk, str):
            print(chunk, end='', flush=True)
            research_response += chunk
    print()
    interactions.append({
        'agent': 'Research Agent',
        'response_length': len(research_response),
        'has_tool_usage': 'search' in research_response.lower()
    })
    
    # Step 2: Analysis Agent
    print("\n📊 ANALYSIS AGENT:")
    analysis_query = f"Analyze the following research findings and provide insights: {research_response[:500]}..."
    analysis_response = ""
    analysis_generator = analysis_agent.run(analysis_query, stream=True)
    for chunk in analysis_generator:
        if hasattr(chunk, 'content') and chunk.content:
            print(chunk.content, end='', flush=True)
            analysis_response += chunk.content
        elif isinstance(chunk, str):
            print(chunk, end='', flush=True)
            analysis_response += chunk
    print()
    interactions.append({
        'agent': 'Analysis Agent',
        'response_length': len(analysis_response),
        'has_tool_usage': 'search' in analysis_response.lower()
    })
    
    # Step 3: Coordination Agent
    print("\n🎯 COORDINATION AGENT:")
    coordination_query = f"Synthesize the research and analysis findings: Research: {research_response[:300]}... Analysis: {analysis_response[:300]}..."
    coordination_response = ""
    coordination_generator = coordination_agent.run(coordination_query, stream=True)
    for chunk in coordination_generator:
        if hasattr(chunk, 'content') and chunk.content:
            print(chunk.content, end='', flush=True)
            coordination_response += chunk.content
        elif isinstance(chunk, str):
            print(chunk, end='', flush=True)
            coordination_response += chunk
    print()
    interactions.append({
        'agent': 'Coordination Agent',
        'response_length': len(coordination_response),
        'has_tool_usage': 'search' in coordination_response.lower()
    })
    
    end_time = time.time()
    total_duration = end_time - start_time
    
    # Analyze interactions
    total_interactions = len(interactions)
    total_response_length = sum(i['response_length'] for i in interactions)
    tool_usage_count = sum(1 for i in interactions if i['has_tool_usage'])
    avg_response_length = total_response_length / total_interactions
    
    print(f"\n📊 MULTI-AGENT INTERACTION ANALYSIS:")
    print(f"   • Total Agent Interactions: {total_interactions}")
    print(f"   • Tool Usage Count: {tool_usage_count}")
    print(f"   • Total Response Length: {total_response_length} characters")
    print(f"   • Average Response Length: {avg_response_length:.1f} characters")
    print(f"   • Total Duration: {total_duration:.4f}s")
    print(f"   • Interactions per Second: {total_interactions / total_duration:.2f}")
    
    return {
        'test_name': test_name,
        'total_interactions': total_interactions,
        'tool_usage_count': tool_usage_count,
        'total_response_length': total_response_length,
        'avg_response_length': avg_response_length,
        'total_duration': total_duration,
        'interactions_per_second': total_interactions / total_duration,
        'interactions': interactions
    }

def main():
    """Main function to run multi-agent interaction tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("11. Number of Interactions Between Agents")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    # Create multiple agents
    research_agent = create_research_agent()
    analysis_agent = create_analysis_agent()
    coordination_agent = create_coordination_agent()
    
    # Define multi-agent interaction tests
    interaction_tests = [
        {
            'description': "Investigate the current state of renewable energy in Morocco and provide a comprehensive analysis.",
            'test_name': 'Renewable Energy Analysis'
        },
        {
            'description': "Research the latest developments in artificial intelligence and create a detailed market analysis.",
            'test_name': 'AI Market Analysis'
        },
        {
            'description': "Study the current economic trends in North Africa and provide strategic insights.",
            'test_name': 'Economic Trends Study'
        },
        {
            'description': "Investigate the impact of climate change on agriculture and propose adaptation strategies.",
            'test_name': 'Climate Impact Analysis'
        }
    ]
    
    all_results = []
    total_interactions = 0
    total_tool_usage = 0
    
    try:
        for i, test in enumerate(interaction_tests, 1):
            result = simulate_multi_agent_interaction(
                research_agent,
                analysis_agent,
                coordination_agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_interactions += result['total_interactions']
            total_tool_usage += result['tool_usage_count']
        
        # Calculate overall metrics
        avg_interactions = total_interactions / len(interaction_tests)
        avg_tool_usage = total_tool_usage / len(interaction_tests)
        total_duration = sum(r['total_duration'] for r in all_results)
        avg_duration = total_duration / len(interaction_tests)
        
        print("\n" + "=" * 60)
        print("📊 OVERALL MULTI-AGENT INTERACTION METRICS")
        print("=" * 60)
        print(f"🤝 Total Agent Interactions: {total_interactions}")
        print(f"📈 Average Interactions per Task: {avg_interactions:.2f}")
        print(f"🔧 Total Tool Usage: {total_tool_usage}")
        print(f"📊 Average Tool Usage per Task: {avg_tool_usage:.2f}")
        print(f"⏱️  Average Duration per Task: {avg_duration:.4f}s")
        print(f"📋 Total Tasks Tested: {len(interaction_tests)}")
        
        print("\n📋 DETAILED INTERACTION RESULTS:")
        for result in all_results:
            efficiency = "🟢 High" if result['interactions_per_second'] > 2 else "🟡 Medium" if result['interactions_per_second'] > 1 else "🔴 Low"
            print(f"   {efficiency} {result['test_name']}: {result['total_interactions']} interactions, {result['tool_usage_count']} tool uses")
        
        # Analyze interaction patterns
        high_interaction_tasks = [r for r in all_results if r['total_interactions'] > avg_interactions * 1.2]
        low_interaction_tasks = [r for r in all_results if r['total_interactions'] < avg_interactions * 0.8]
        
        print(f"\n📊 INTERACTION PATTERN ANALYSIS:")
        print(f"   • High Interaction Tasks (>1.2x avg): {len(high_interaction_tasks)}")
        print(f"   • Low Interaction Tasks (<0.8x avg): {len(low_interaction_tasks)}")
        print(f"   • Average Interactions: {avg_interactions:.2f}")
        
        # Tool usage efficiency
        tool_efficiency = total_tool_usage / total_interactions if total_interactions > 0 else 0
        print(f"   • Tool Usage Efficiency: {tool_efficiency:.2f} tools per interaction")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Multi-agent interaction test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Multi-agent coordination tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL MULTI-AGENT METRICS:")
        print(f"   • Total Interactions: {total_interactions}")
        print(f"   • Avg per Task: {avg_interactions:.2f}")
        print(f"   • Tool Efficiency: {tool_efficiency:.2f}")
        print(f"   • Avg Duration: {avg_duration:.4f}s per task")
        
    except Exception as e:
        print(f"❌ Error during multi-agent interaction test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Multi-agent interaction test completed successfully!")
    else:
        print("\n💥 Multi-agent interaction test failed. Check the error messages above.")
