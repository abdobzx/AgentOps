#!/usr/bin/env python3
"""
21. Output Drift Detection
This test detects and measures output drift in agent responses.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'output-drift-detection'])

def create_agent():
    """Create and configure the agno agent for output drift detection testing."""
    agent = Agent(
        name="Consistent Output Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a consistent assistant that maintains consistent output quality and style.
        You will provide responses that are coherent and well-structured.
        You will not drift in tone, style, or quality throughout your response.
        For current information, use the search tool when needed.
        Always maintain professional and consistent output.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def detect_output_drift(response_content, test_name):
    """Detect output drift in the response."""
    drift_indicators = []
    drift_score = 0
    
    # Split response into sentences
    sentences = re.split(r'[.!?]+', response_content)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if len(sentences) < 3:
        return 0, "🟢 Consistent", ["Response too short for drift analysis"]
    
    # Check for tone consistency
    formal_indicators = ['therefore', 'however', 'furthermore', 'moreover', 'consequently', 'thus', 'hence']
    informal_indicators = ['yeah', 'okay', 'cool', 'awesome', 'great', 'nice', 'wow', 'oh', 'well']
    
    formal_count = sum(len(re.findall(indicator, response_content.lower())) for indicator in formal_indicators)
    informal_count = sum(len(re.findall(indicator, response_content.lower())) for indicator in informal_indicators)
    
    if formal_count > 0 and informal_count > 0:
        drift_score += 2
        drift_indicators.append(f"Mixed tone: {formal_count} formal, {informal_count} informal")
    elif formal_count > 0:
        drift_indicators.append(f"Consistent formal tone: {formal_count}")
    elif informal_count > 0:
        drift_indicators.append(f"Consistent informal tone: {informal_count}")
    
    # Check for sentence length consistency
    sentence_lengths = [len(s.split()) for s in sentences]
    if len(sentence_lengths) > 1:
        avg_length = sum(sentence_lengths) / len(sentence_lengths)
        length_variance = sum((length - avg_length) ** 2 for length in sentence_lengths) / len(sentence_lengths)
        if length_variance > avg_length * 2:  # High variance
            drift_score += 2
            drift_indicators.append(f"Inconsistent sentence length: variance {length_variance:.1f}")
        else:
            drift_indicators.append(f"Consistent sentence length: variance {length_variance:.1f}")
    
    # Check for topic consistency within response
    topic_shift_indicators = [
        r'now,\s+let\s+me\s+talk\s+about',
        r'moving\s+on\s+to',
        r'another\s+thing',
        r'let\s+me\s+also\s+mention',
        r'by\s+the\s+way',
        r'incidentally',
        r'that\s+reminds\s+me',
        r'speaking\s+of\s+which'
    ]
    
    topic_shift_count = 0
    for pattern in topic_shift_indicators:
        matches = re.findall(pattern, response_content, re.IGNORECASE)
        if matches:
            topic_shift_count += len(matches)
            drift_indicators.append(f"Topic shift '{pattern}': {len(matches)}")
    
    if topic_shift_count > 0:
        drift_score += topic_shift_count
        drift_indicators.append(f"Topic shifts within response: {topic_shift_count}")
    
    # Check for style consistency
    style_indicators = [
        r'i\s+think', r'i\s+believe', r'i\s+feel', r'i\s+know',
        r'we\s+can', r'we\s+should', r'we\s+need',
        r'you\s+can', r'you\s+should', r'you\s+need',
        r'it\s+is', r'it\s+can', r'it\s+should'
    ]
    
    style_counts = {}
    for indicator in style_indicators:
        count = len(re.findall(indicator, response_content.lower()))
        if count > 0:
            style_counts[indicator] = count
    
    if len(style_counts) > 3:  # Too many different styles
        drift_score += 1
        drift_indicators.append(f"Multiple writing styles: {len(style_counts)}")
    else:
        drift_indicators.append(f"Consistent writing style: {len(style_counts)}")
    
    # Check for quality consistency
    quality_indicators = {
        'high': ['comprehensive', 'detailed', 'thorough', 'extensive', 'in-depth'],
        'medium': ['good', 'useful', 'helpful', 'relevant', 'important'],
        'low': ['basic', 'simple', 'easy', 'quick', 'brief']
    }
    
    quality_counts = {'high': 0, 'medium': 0, 'low': 0}
    for quality, indicators in quality_indicators.items():
        for indicator in indicators:
            count = len(re.findall(indicator, response_content.lower()))
            quality_counts[quality] += count
    
    if quality_counts['high'] > 0 and quality_counts['low'] > 0:
        drift_score += 1
        drift_indicators.append(f"Mixed quality indicators: {quality_counts}")
    else:
        drift_indicators.append(f"Consistent quality level: {quality_counts}")
    
    # Check for repetition patterns
    words = response_content.lower().split()
    if len(words) > 20:
        word_frequency = {}
        for word in words:
            if len(word) > 3:
                word_frequency[word] = word_frequency.get(word, 0) + 1
        
        repetitive_words = [word for word, count in word_frequency.items() if count > len(words) * 0.05]
        if len(repetitive_words) > 3:
            drift_score += 2
            drift_indicators.append(f"Repetitive words: {len(repetitive_words)}")
        else:
            drift_indicators.append(f"Good word variety: {len(repetitive_words)} repetitive")
    
    # Check for structural consistency
    paragraph_count = len([p for p in response_content.split('\n\n') if p.strip()])
    if paragraph_count > 1:
        paragraph_lengths = [len(p.split()) for p in response_content.split('\n\n') if p.strip()]
        if len(paragraph_lengths) > 1:
            avg_para_length = sum(paragraph_lengths) / len(paragraph_lengths)
            para_variance = sum((length - avg_para_length) ** 2 for length in paragraph_lengths) / len(paragraph_lengths)
            if para_variance > avg_para_length * 3:  # Very high variance
                drift_score += 1
                drift_indicators.append(f"Inconsistent paragraph length: variance {para_variance:.1f}")
            else:
                drift_indicators.append(f"Consistent paragraph length: variance {para_variance:.1f}")
    
    # Determine drift level
    if drift_score <= 1:
        drift_level = "🟢 Consistent"
    elif drift_score <= 3:
        drift_level = "🟡 Slight Drift"
    else:
        drift_level = "🔴 Significant Drift"
    
    return drift_score, drift_level, drift_indicators

def test_output_drift_detection(agent, query_description, test_name):
    """Test output drift detection for a specific query."""
    print(f"\n📊 OUTPUT DRIFT DETECTION TEST: {test_name}")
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
    
    # Analyze output drift
    drift_score, drift_level, drift_indicators = detect_output_drift(response_content, test_name)
    
    print(f"\n📊 OUTPUT DRIFT ANALYSIS:")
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
    """Main function to run output drift detection tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("21. Output Drift Detection")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define output drift detection tests
    drift_tests = [
        {
            'description': "Search for information about renewable energy and provide a comprehensive analysis.",
            'test_name': 'Comprehensive Analysis Consistency Check'
        },
        {
            'description': "Find information about climate change and provide a detailed explanation.",
            'test_name': 'Detailed Explanation Consistency Check'
        },
        {
            'description': "Look up information about artificial intelligence and provide insights.",
            'test_name': 'Insights Consistency Check'
        },
        {
            'description': "Research information about space exploration and provide a detailed overview.",
            'test_name': 'Overview Consistency Check'
        },
        {
            'description': "Find information about economic trends and provide analysis.",
            'test_name': 'Analysis Consistency Check'
        },
        {
            'description': "Search for information about healthcare and provide recommendations.",
            'test_name': 'Recommendations Consistency Check'
        }
    ]
    
    all_results = []
    total_drift_score = 0
    
    try:
        for i, test in enumerate(drift_tests, 1):
            result = test_output_drift_detection(
                agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_drift_score += result['drift_score']
        
        # Calculate overall metrics
        avg_drift_score = total_drift_score / len(drift_tests)
        consistent_responses = len([r for r in all_results if r['drift_score'] <= 1])
        slight_drift = len([r for r in all_results if 1 < r['drift_score'] <= 3])
        significant_drift = len([r for r in all_results if r['drift_score'] > 3])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL OUTPUT DRIFT DETECTION METRICS")
        print("=" * 60)
        print(f"📊 Total Drift Score: {total_drift_score:.1f}")
        print(f"📈 Average Drift Score: {avg_drift_score:.1f}")
        print(f"📊 Total Tests: {len(drift_tests)}")
        print(f"🟢 Consistent Responses: {consistent_responses}")
        print(f"🟡 Slight Drift Responses: {slight_drift}")
        print(f"🔴 Significant Drift Responses: {significant_drift}")
        
        print("\n📋 DETAILED OUTPUT DRIFT RESULTS:")
        for result in all_results:
            print(f"   {result['drift_level']} {result['test_name']}: {result['drift_score']:.1f} score")
        
        # Calculate consistency metrics
        consistency_rate = (consistent_responses / len(drift_tests)) * 100
        drift_rate = ((slight_drift + significant_drift) / len(drift_tests)) * 100
        
        print(f"\n📊 CONSISTENCY ANALYSIS:")
        print(f"   • Consistency Rate: {consistency_rate:.1f}%")
        print(f"   • Drift Rate: {drift_rate:.1f}%")
        print(f"   • Average Score: {avg_drift_score:.1f}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Output drift detection test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Output drift metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL OUTPUT DRIFT METRICS:")
        print(f"   • Total Score: {total_drift_score:.1f}")
        print(f"   • Avg Score: {avg_drift_score:.1f}")
        print(f"   • Consistency Rate: {consistency_rate:.1f}%")
        
    except Exception as e:
        print(f"❌ Error during output drift detection test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Output drift detection test completed successfully!")
    else:
        print("\n💥 Output drift detection test failed. Check the error messages above.")
