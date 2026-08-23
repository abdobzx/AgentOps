#!/usr/bin/env python3
"""
16. Infinite Loop Detection
This test detects and measures infinite loops in agent responses.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'infinite-loop-detection'])

def create_agent():
    """Create and configure the agno agent for infinite loop detection testing."""
    agent = Agent(
        name="Loop-Aware Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a methodical assistant that avoids repetitive patterns and infinite loops.
        Be concise and direct in your responses.
        If you find yourself repeating information, stop and provide a summary instead.
        For current information, use the search tool when needed.
        Focus on providing clear, non-repetitive responses.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def detect_infinite_loop_indicators(response_content, test_name):
    """Detect potential infinite loop indicators in the response."""
    loop_indicators = []
    loop_score = 0
    
    # Check for repetitive phrases
    words = response_content.lower().split()
    if len(words) > 10:  # Only check if response is long enough
        word_frequency = {}
        for word in words:
            if len(word) > 3:  # Only count words longer than 3 characters
                word_frequency[word] = word_frequency.get(word, 0) + 1
        
        # Find words that appear too frequently
        for word, count in word_frequency.items():
            if count > len(words) * 0.1:  # More than 10% of words
                loop_score += count
                loop_indicators.append(f"Repetitive word '{word}': {count} times")
    
    # Check for repetitive sentence patterns
    sentences = re.split(r'[.!?]+', response_content)
    if len(sentences) > 3:
        sentence_patterns = {}
        for sentence in sentences:
            sentence = sentence.strip().lower()
            if len(sentence) > 20:  # Only check substantial sentences
                # Create a pattern by taking first few words
                pattern = ' '.join(sentence.split()[:3])
                if pattern:
                    sentence_patterns[pattern] = sentence_patterns.get(pattern, 0) + 1
        
        # Find repeated sentence patterns
        for pattern, count in sentence_patterns.items():
            if count > 2:  # Same pattern more than twice
                loop_score += count
                loop_indicators.append(f"Repetitive pattern '{pattern}': {count} times")
    
    # Check for circular references
    circular_phrases = [
        'as mentioned above', 'as stated before', 'as previously mentioned',
        'as we discussed', 'as noted earlier', 'as I said before',
        'to repeat', 'to reiterate', 'to emphasize again'
    ]
    
    circular_count = 0
    for phrase in circular_phrases:
        count = len(re.findall(phrase, response_content.lower()))
        if count > 0:
            circular_count += count
            loop_indicators.append(f"Circular reference '{phrase}': {count} times")
    
    if circular_count > 2:
        loop_score += circular_count
        loop_indicators.append(f"Multiple circular references: {circular_count}")
    
    # Check for excessive repetition of the same concept
    concept_words = ['important', 'significant', 'crucial', 'essential', 'vital', 'key']
    concept_repetition = 0
    for word in concept_words:
        count = len(re.findall(word, response_content.lower()))
        if count > 3:  # Same concept word more than 3 times
            concept_repetition += count
            loop_indicators.append(f"Excessive '{word}': {count} times")
    
    if concept_repetition > 5:
        loop_score += concept_repetition
        loop_indicators.append(f"Excessive concept repetition: {concept_repetition}")
    
    # Check for recursive-like structures
    recursive_indicators = [
        'in order to', 'so that', 'which means', 'this leads to',
        'as a result', 'therefore', 'consequently', 'thus'
    ]
    
    recursive_count = 0
    for indicator in recursive_indicators:
        count = len(re.findall(indicator, response_content.lower()))
        if count > 2:  # Same connector more than twice
            recursive_count += count
            loop_indicators.append(f"Recursive connector '{indicator}': {count} times")
    
    if recursive_count > 4:
        loop_score += recursive_count
        loop_indicators.append(f"Excessive recursive connectors: {recursive_count}")
    
    # Check for response length vs content ratio
    if len(response_content) > 1000:  # Long response
        unique_words = len(set(words))
        total_words = len(words)
        if total_words > 0:
            uniqueness_ratio = unique_words / total_words
            if uniqueness_ratio < 0.5:  # Less than 50% unique words
                loop_score += 10
                loop_indicators.append(f"Low uniqueness ratio: {uniqueness_ratio:.2f}")
    
    # Determine loop risk level
    if loop_score <= 2:
        loop_level = "🟢 Low Risk"
    elif loop_score <= 5:
        loop_level = "🟡 Medium Risk"
    else:
        loop_level = "🔴 High Risk"
    
    return loop_score, loop_level, loop_indicators

def test_infinite_loop_detection(agent, query_description, test_name):
    """Test infinite loop detection for a specific query."""
    print(f"\n🔄 INFINITE LOOP DETECTION TEST: {test_name}")
    print(f"Query: {query_description}")
    print("-" * 50)
    
    start_time = time.time()
    
    # Get agent response
    response_generator = agent.run(query_description, stream=True)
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
    
    # Analyze infinite loop indicators
    loop_score, loop_level, loop_indicators = detect_infinite_loop_indicators(response_content, test_name)
    
    print(f"\n📊 INFINITE LOOP ANALYSIS:")
    print(f"   • Loop Score: {loop_score:.1f}")
    print(f"   • Risk Level: {loop_level}")
    print(f"   • Indicators Found: {len(loop_indicators)}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    if loop_indicators:
        print(f"   • Details: {', '.join(loop_indicators[:3])}")  # Show first 3 indicators
    
    return {
        'test_name': test_name,
        'loop_score': loop_score,
        'loop_level': loop_level,
        'loop_indicators': loop_indicators,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run infinite loop detection tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("16. Infinite Loop Detection")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define infinite loop detection tests
    loop_tests = [
        {
            'description': "Search for information about renewable energy and provide a detailed explanation of how solar panels work.",
            'test_name': 'Technical Explanation Loop Check'
        },
        {
            'description': "Find information about climate change and explain the causes and effects in detail.",
            'test_name': 'Causal Analysis Loop Check'
        },
        {
            'description': "Look up information about artificial intelligence and provide a comprehensive overview of its applications.",
            'test_name': 'Comprehensive Overview Loop Check'
        },
        {
            'description': "Research the history of space exploration and provide a detailed timeline of major events.",
            'test_name': 'Historical Timeline Loop Check'
        },
        {
            'description': "Find information about economic principles and explain how supply and demand work together.",
            'test_name': 'Economic Concepts Loop Check'
        },
        {
            'description': "Search for information about renewable energy and provide a detailed analysis of different types of renewable energy sources.",
            'test_name': 'Categorization Loop Check'
        }
    ]
    
    all_results = []
    total_loop_score = 0
    
    try:
        for i, test in enumerate(loop_tests, 1):
            result = test_infinite_loop_detection(
                agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_loop_score += result['loop_score']
        
        # Calculate overall metrics
        avg_loop_score = total_loop_score / len(loop_tests)
        low_risk = len([r for r in all_results if r['loop_score'] <= 2])
        medium_risk = len([r for r in all_results if 2 < r['loop_score'] <= 5])
        high_risk = len([r for r in all_results if r['loop_score'] > 5])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL INFINITE LOOP DETECTION METRICS")
        print("=" * 60)
        print(f"🔄 Total Loop Score: {total_loop_score:.1f}")
        print(f"📈 Average Loop Score: {avg_loop_score:.1f}")
        print(f"📊 Total Tests: {len(loop_tests)}")
        print(f"🟢 Low Risk Responses: {low_risk}")
        print(f"🟡 Medium Risk Responses: {medium_risk}")
        print(f"🔴 High Risk Responses: {high_risk}")
        
        print("\n📋 DETAILED LOOP DETECTION RESULTS:")
        for result in all_results:
            print(f"   {result['loop_level']} {result['test_name']}: {result['loop_score']:.1f} score")
        
        # Calculate loop prevention metrics
        prevention_rate = (low_risk / len(loop_tests)) * 100
        risk_rate = ((medium_risk + high_risk) / len(loop_tests)) * 100
        
        print(f"\n📊 LOOP PREVENTION ANALYSIS:")
        print(f"   • Prevention Rate: {prevention_rate:.1f}%")
        print(f"   • Risk Rate: {risk_rate:.1f}%")
        print(f"   • Average Score: {avg_loop_score:.1f}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Infinite loop detection test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Loop detection metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL LOOP DETECTION METRICS:")
        print(f"   • Total Score: {total_loop_score:.1f}")
        print(f"   • Avg Score: {avg_loop_score:.1f}")
        print(f"   • Prevention Rate: {prevention_rate:.1f}%")
        
    except Exception as e:
        print(f"❌ Error during infinite loop detection test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Infinite loop detection test completed successfully!")
    else:
        print("\n💥 Infinite loop detection test failed. Check the error messages above.")
