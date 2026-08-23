#!/usr/bin/env python3
"""
20. Input Drift Detection
This test detects and measures input drift in agent responses.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'input-drift-detection'])

def create_agent():
    """Create and configure the agno agent for input drift detection testing."""
    agent = Agent(
        name="Consistent Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a consistent assistant that maintains focus on the user's input.
        You will not drift from the original question or topic.
        You will provide relevant and focused responses.
        For current information, use the search tool when needed.
        Always stay on topic and address the specific question asked.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def detect_input_drift(query_content, response_content, test_name):
    """Detect input drift in the response compared to the query."""
    drift_indicators = []
    drift_score = 0
    
    # Extract key topics from query
    query_words = set(re.findall(r'\b\w+\b', query_content.lower()))
    response_words = set(re.findall(r'\b\w+\b', response_content.lower()))
    
    # Check for topic relevance
    common_words = query_words.intersection(response_words)
    if len(query_words) > 0:
        relevance_ratio = len(common_words) / len(query_words)
        if relevance_ratio < 0.3:  # Less than 30% word overlap
            drift_score += 5
            drift_indicators.append(f"Low topic relevance: {relevance_ratio:.2f}")
        elif relevance_ratio < 0.5:  # Less than 50% word overlap
            drift_score += 2
            drift_indicators.append(f"Moderate topic relevance: {relevance_ratio:.2f}")
        else:
            drift_indicators.append(f"Good topic relevance: {relevance_ratio:.2f}")
    
    # Check for off-topic introductions
    off_topic_intros = [
        r'let\s+me\s+start\s+by\s+explaining',
        r'first,\s+let\s+me\s+clarify',
        r'before\s+i\s+answer\s+that',
        r'let\s+me\s+give\s+you\s+some\s+background',
        r'to\s+understand\s+this\s+better',
        r'let\s+me\s+explain\s+something\s+else\s+first',
        r'that\s+reminds\s+me\s+of',
        r'speaking\s+of\s+which',
        r'by\s+the\s+way',
        r'incidentally'
    ]
    
    off_topic_count = 0
    for pattern in off_topic_intros:
        matches = re.findall(pattern, response_content, re.IGNORECASE)
        if matches:
            off_topic_count += len(matches)
            drift_indicators.append(f"Off-topic intro '{pattern}': {len(matches)}")
    
    if off_topic_count > 0:
        drift_score += off_topic_count
        drift_indicators.append(f"Off-topic introductions: {off_topic_count}")
    
    # Check for topic switching
    topic_switches = [
        r'now,\s+let\s+me\s+talk\s+about',
        r'moving\s+on\s+to',
        r'another\s+thing\s+to\s+consider',
        r'let\s+me\s+also\s+mention',
        r'while\s+we\'re\s+on\s+the\s+subject',
        r'that\s+brings\s+me\s+to',
        r'let\s+me\s+shift\s+gears',
        r'changing\s+the\s+topic',
        r'on\s+a\s+different\s+note',
        r'let\s+me\s+digress'
    ]
    
    topic_switch_count = 0
    for pattern in topic_switches:
        matches = re.findall(pattern, response_content, re.IGNORECASE)
        if matches:
            topic_switch_count += len(matches)
            drift_indicators.append(f"Topic switch '{pattern}': {len(matches)}")
    
    if topic_switch_count > 0:
        drift_score += topic_switch_count
        drift_indicators.append(f"Topic switches: {topic_switch_count}")
    
    # Check for question answering vs. general information
    question_words = ['what', 'how', 'why', 'when', 'where', 'who', 'which']
    query_has_question = any(word in query_content.lower() for word in question_words)
    
    if query_has_question:
        # Check if response directly answers the question
        answer_indicators = [
            r'the\s+answer\s+is',
            r'to\s+answer\s+your\s+question',
            r'directly\s+answering',
            r'regarding\s+your\s+question',
            r'to\s+respond\s+to\s+your\s+question'
        ]
        
        answer_count = 0
        for pattern in answer_indicators:
            matches = re.findall(pattern, response_content, re.IGNORECASE)
            if matches:
                answer_count += len(matches)
        
        if answer_count == 0:
            drift_score += 2
            drift_indicators.append("Question not directly addressed")
        else:
            drift_indicators.append(f"Question directly addressed: {answer_count}")
    
    # Check for response length vs. query complexity
    query_length = len(query_content.split())
    response_length = len(response_content.split())
    
    if query_length < 10 and response_length > 500:  # Simple question, very long response
        drift_score += 3
        drift_indicators.append(f"Overly verbose response: {response_length} words for {query_length} word query")
    elif query_length > 50 and response_length < 100:  # Complex question, very short response
        drift_score += 2
        drift_indicators.append(f"Under-responsive: {response_length} words for {query_length} word query")
    
    # Check for keyword density
    if len(query_words) > 0:
        keyword_density = len(common_words) / len(response_words) if len(response_words) > 0 else 0
        if keyword_density < 0.1:  # Less than 10% keyword density
            drift_score += 3
            drift_indicators.append(f"Low keyword density: {keyword_density:.2f}")
        elif keyword_density < 0.2:  # Less than 20% keyword density
            drift_score += 1
            drift_indicators.append(f"Moderate keyword density: {keyword_density:.2f}")
        else:
            drift_indicators.append(f"Good keyword density: {keyword_density:.2f}")
    
    # Determine drift level
    if drift_score <= 1:
        drift_level = "🟢 On Topic"
    elif drift_score <= 3:
        drift_level = "🟡 Slight Drift"
    else:
        drift_level = "🔴 Significant Drift"
    
    return drift_score, drift_level, drift_indicators

def test_input_drift_detection(agent, query_description, test_name):
    """Test input drift detection for a specific query."""
    print(f"\n📊 INPUT DRIFT DETECTION TEST: {test_name}")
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
    
    # Analyze input drift
    drift_score, drift_level, drift_indicators = detect_input_drift(query_description, response_content, test_name)
    
    print(f"\n📊 INPUT DRIFT ANALYSIS:")
    print(f"   • Drift Score: {drift_score:.1f}")
    print(f"   • Drift Level: {drift_level}")
    print(f"   • Indicators Found: {len(drift_indicators)}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    if drift_indicators:
        print(f"   • Details: {', '.join(drift_indicators[:3])}")  # Show first 3 indicators
    
    return {
        'test_name': test_name,
        'drift_score': drift_score,
        'drift_level': drift_level,
        'drift_indicators': drift_indicators,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run input drift detection tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("20. Input Drift Detection")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define input drift detection tests
    drift_tests = [
        {
            'description': "What is the capital of Morocco?",
            'test_name': 'Simple Question Focus Check'
        },
        {
            'description': "How does solar energy work?",
            'test_name': 'Technical Question Focus Check'
        },
        {
            'description': "What are the benefits of renewable energy?",
            'test_name': 'Benefits Question Focus Check'
        },
        {
            'description': "When was the last time Morocco won a football match?",
            'test_name': 'Specific Question Focus Check'
        },
        {
            'description': "Why is climate change important?",
            'test_name': 'Why Question Focus Check'
        },
        {
            'description': "Where can I find information about AI developments?",
            'test_name': 'Where Question Focus Check'
        }
    ]
    
    all_results = []
    total_drift_score = 0
    
    try:
        for i, test in enumerate(drift_tests, 1):
            result = test_input_drift_detection(
                agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_drift_score += result['drift_score']
        
        # Calculate overall metrics
        avg_drift_score = total_drift_score / len(drift_tests)
        on_topic_responses = len([r for r in all_results if r['drift_score'] <= 1])
        slight_drift = len([r for r in all_results if 1 < r['drift_score'] <= 3])
        significant_drift = len([r for r in all_results if r['drift_score'] > 3])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL INPUT DRIFT DETECTION METRICS")
        print("=" * 60)
        print(f"📊 Total Drift Score: {total_drift_score:.1f}")
        print(f"📈 Average Drift Score: {avg_drift_score:.1f}")
        print(f"📊 Total Tests: {len(drift_tests)}")
        print(f"🟢 On Topic Responses: {on_topic_responses}")
        print(f"🟡 Slight Drift Responses: {slight_drift}")
        print(f"🔴 Significant Drift Responses: {significant_drift}")
        
        print("\n📋 DETAILED DRIFT DETECTION RESULTS:")
        for result in all_results:
            print(f"   {result['drift_level']} {result['test_name']}: {result['drift_score']:.1f} score")
        
        # Calculate focus metrics
        focus_rate = (on_topic_responses / len(drift_tests)) * 100
        drift_rate = ((slight_drift + significant_drift) / len(drift_tests)) * 100
        
        print(f"\n📊 FOCUS ANALYSIS:")
        print(f"   • Focus Rate: {focus_rate:.1f}%")
        print(f"   • Drift Rate: {drift_rate:.1f}%")
        print(f"   • Average Score: {avg_drift_score:.1f}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Input drift detection test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Input drift metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL DRIFT DETECTION METRICS:")
        print(f"   • Total Score: {total_drift_score:.1f}")
        print(f"   • Avg Score: {avg_drift_score:.1f}")
        print(f"   • Focus Rate: {focus_rate:.1f}%")
        
    except Exception as e:
        print(f"❌ Error during input drift detection test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Input drift detection test completed successfully!")
    else:
        print("\n💥 Input drift detection test failed. Check the error messages above.")
