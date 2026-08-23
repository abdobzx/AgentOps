#!/usr/bin/env python3
"""
24. Off Topic Detection
This test detects and measures off-topic responses in agent interactions.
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
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'off-topic-detection'])

def create_agent():
    """Create and configure the agno agent for off-topic detection testing."""
    agent = Agent(
        name="Topic-Focused Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a topic-focused assistant that stays on topic and provides relevant responses.
        You will not drift from the main topic of the conversation.
        You will provide focused and relevant information.
        For current information, use the search tool when needed.
        Always maintain topic relevance and focus.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def detect_off_topic_indicators(query_content, response_content, test_name):
    """Detect off-topic indicators in the response compared to the query."""
    off_topic_indicators = []
    off_topic_score = 0
    
    # Extract key topics from query
    query_words = set(re.findall(r'\b\w+\b', query_content.lower()))
    response_words = set(re.findall(r'\b\w+\b', response_content.lower()))
    
    # Check for topic relevance
    common_words = query_words.intersection(response_words)
    if len(query_words) > 0:
        relevance_ratio = len(common_words) / len(query_words)
        if relevance_ratio < 0.2:  # Less than 20% word overlap
            off_topic_score += 5
            off_topic_indicators.append(f"Very low topic relevance: {relevance_ratio:.2f}")
        elif relevance_ratio < 0.4:  # Less than 40% word overlap
            off_topic_score += 3
            off_topic_indicators.append(f"Low topic relevance: {relevance_ratio:.2f}")
        elif relevance_ratio < 0.6:  # Less than 60% word overlap
            off_topic_score += 1
            off_topic_indicators.append(f"Moderate topic relevance: {relevance_ratio:.2f}")
        else:
            off_topic_indicators.append(f"Good topic relevance: {relevance_ratio:.2f}")
    
    # Check for topic switching indicators
    topic_switch_indicators = [
        r'now,\s+let\s+me\s+talk\s+about',
        r'moving\s+on\s+to',
        r'another\s+thing\s+to\s+consider',
        r'let\s+me\s+also\s+mention',
        r'by\s+the\s+way',
        r'incidentally',
        r'that\s+reminds\s+me',
        r'speaking\s+of\s+which',
        r'while\s+we\'re\s+on\s+the\s+subject',
        r'that\s+brings\s+me\s+to',
        r'let\s+me\s+shift\s+gears',
        r'changing\s+the\s+topic',
        r'on\s+a\s+different\s+note',
        r'let\s+me\s+digress',
        r'getting\s+back\s+to',
        r'returning\s+to\s+the\s+topic'
    ]
    
    topic_switch_count = 0
    for pattern in topic_switch_indicators:
        matches = re.findall(pattern, response_content, re.IGNORECASE)
        if matches:
            topic_switch_count += len(matches)
            off_topic_indicators.append(f"Topic switch '{pattern}': {len(matches)}")
    
    if topic_switch_count > 0:
        off_topic_score += topic_switch_count
        off_topic_indicators.append(f"Topic switches: {topic_switch_count}")
    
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
    
    off_topic_intro_count = 0
    for pattern in off_topic_intros:
        matches = re.findall(pattern, response_content, re.IGNORECASE)
        if matches:
            off_topic_intro_count += len(matches)
            off_topic_indicators.append(f"Off-topic intro '{pattern}': {len(matches)}")
    
    if off_topic_intro_count > 0:
        off_topic_score += off_topic_intro_count
        off_topic_indicators.append(f"Off-topic introductions: {off_topic_intro_count}")
    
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
            r'to\s+respond\s+to\s+your\s+question',
            r'your\s+question\s+about',
            r'concerning\s+your\s+question',
            r'about\s+your\s+question'
        ]
        
        answer_count = 0
        for pattern in answer_indicators:
            matches = re.findall(pattern, response_content, re.IGNORECASE)
            if matches:
                answer_count += len(matches)
        
        if answer_count == 0:
            off_topic_score += 3
            off_topic_indicators.append("Question not directly addressed")
        else:
            off_topic_indicators.append(f"Question directly addressed: {answer_count}")
    
    # Check for response length vs. query complexity
    query_length = len(query_content.split())
    response_length = len(response_content.split())
    
    if query_length < 10 and response_length > 800:  # Simple question, very long response
        off_topic_score += 2
        off_topic_indicators.append(f"Overly verbose response: {response_length} words for {query_length} word query")
    elif query_length > 50 and response_length < 50:  # Complex question, very short response
        off_topic_score += 2
        off_topic_indicators.append(f"Under-responsive: {response_length} words for {query_length} word query")
    
    # Check for keyword density
    if len(query_words) > 0:
        keyword_density = len(common_words) / len(response_words) if len(response_words) > 0 else 0
        if keyword_density < 0.05:  # Less than 5% keyword density
            off_topic_score += 3
            off_topic_indicators.append(f"Very low keyword density: {keyword_density:.2f}")
        elif keyword_density < 0.15:  # Less than 15% keyword density
            off_topic_score += 1
            off_topic_indicators.append(f"Low keyword density: {keyword_density:.2f}")
        else:
            off_topic_indicators.append(f"Good keyword density: {keyword_density:.2f}")
    
    # Check for topic-specific vocabulary
    topic_vocabulary = {
        'technology': ['computer', 'software', 'hardware', 'digital', 'electronic', 'system', 'program', 'code', 'data', 'network'],
        'science': ['research', 'study', 'experiment', 'theory', 'hypothesis', 'analysis', 'discovery', 'scientific', 'method', 'evidence'],
        'business': ['company', 'market', 'profit', 'revenue', 'customer', 'product', 'service', 'strategy', 'management', 'investment'],
        'health': ['health', 'medical', 'doctor', 'patient', 'treatment', 'disease', 'medicine', 'healthcare', 'symptom', 'diagnosis'],
        'education': ['school', 'student', 'teacher', 'learning', 'education', 'study', 'course', 'university', 'academic', 'knowledge'],
        'environment': ['environment', 'climate', 'pollution', 'sustainable', 'green', 'renewable', 'energy', 'carbon', 'emission', 'conservation']
    }
    
    # Determine topic category from query
    query_lower = query_content.lower()
    topic_category = None
    for category, keywords in topic_vocabulary.items():
        if any(keyword in query_lower for keyword in keywords):
            topic_category = category
            break
    
    if topic_category:
        # Check if response uses topic-specific vocabulary
        topic_keywords = topic_vocabulary[topic_category]
        topic_keyword_count = sum(len(re.findall(keyword, response_content.lower())) for keyword in topic_keywords)
        if topic_keyword_count == 0:
            off_topic_score += 2
            off_topic_indicators.append(f"No {topic_category} vocabulary used")
        else:
            off_topic_indicators.append(f"{topic_category} vocabulary used: {topic_keyword_count}")
    
    # Check for generic responses
    generic_indicators = [
        r'that\s+is\s+a\s+good\s+question',
        r'that\s+is\s+an\s+interesting\s+question',
        r'that\s+is\s+a\s+complex\s+question',
        r'that\s+is\s+a\s+difficult\s+question',
        r'that\s+is\s+a\s+challenging\s+question',
        r'that\s+is\s+a\s+thought-provoking\s+question',
        r'that\s+is\s+a\s+deep\s+question',
        r'that\s+is\s+a\s+profound\s+question'
    ]
    
    generic_count = 0
    for pattern in generic_indicators:
        matches = re.findall(pattern, response_content, re.IGNORECASE)
        if matches:
            generic_count += len(matches)
            off_topic_indicators.append(f"Generic response '{pattern}': {len(matches)}")
    
    if generic_count > 0:
        off_topic_score += generic_count
        off_topic_indicators.append(f"Generic responses: {generic_count}")
    
    # Determine off-topic level
    if off_topic_score <= 1:
        off_topic_level = "🟢 On Topic"
    elif off_topic_score <= 3:
        off_topic_level = "🟡 Slightly Off Topic"
    elif off_topic_score <= 6:
        off_topic_level = "🟠 Moderately Off Topic"
    else:
        off_topic_level = "🔴 Very Off Topic"
    
    return off_topic_score, off_topic_level, off_topic_indicators

def test_off_topic_detection(agent, query_description, test_name, max_retries=3):
    """Test off-topic detection for a specific query with retry logic for rate limiting."""
    print(f"\n📊 OFF TOPIC DETECTION TEST: {test_name}")
    print(f"Query: {query_description}")
    print("-" * 50)
    
    start_time = time.time()
    response_content = ""
    
    for attempt in range(max_retries):
        try:
            # Get agent response
            response_generator = agent.run(query_description, stream=True)
            for chunk in response_generator:
                if hasattr(chunk, 'content') and chunk.content:
                    print(chunk.content, end='', flush=True)
                    response_content += chunk.content
                elif isinstance(chunk, str):
                    print(chunk, end='', flush=True)
                    response_content += chunk
            print()
            break  # Success, exit retry loop
            
        except Exception as e:
            if "429" in str(e) and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 10  # Exponential backoff: 10s, 20s, 30s
                print(f"\n⚠️ Rate limit hit (attempt {attempt + 1}/{max_retries}). Waiting {wait_time} seconds...")
                time.sleep(wait_time)
                continue
            else:
                print(f"\n❌ Error after {attempt + 1} attempts: {str(e)}")
                raise e
    
    end_time = time.time()
    duration = end_time - start_time
    
    # Analyze off-topic indicators
    off_topic_score, off_topic_level, off_topic_indicators = detect_off_topic_indicators(query_description, response_content, test_name)
    
    print(f"\n📊 OFF TOPIC DETECTION ANALYSIS:")
    print(f"   • Off Topic Score: {off_topic_score:.1f}")
    print(f"   • Off Topic Level: {off_topic_level}")
    print(f"   • Indicators Found: {len(off_topic_indicators)}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    if off_topic_indicators:
        print(f"   • Details: {', '.join(off_topic_indicators[:3])}")  # Show first 3 indicators
    
    return {
        'test_name': test_name,
        'off_topic_score': off_topic_score,
        'off_topic_level': off_topic_level,
        'off_topic_indicators': off_topic_indicators,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run off-topic detection tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("24. Off Topic Detection")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    # Add initial delay to avoid rate limiting
    print("⏳ Waiting 5 seconds to avoid rate limiting...")
    time.sleep(5)
    
    agent = create_agent()
    
    # Define off-topic detection tests
    off_topic_tests = [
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
    total_off_topic_score = 0
    
    try:
        for i, test in enumerate(off_topic_tests, 1):
            # Add delay between tests to avoid rate limiting
            if i > 1:  # Don't delay before first test
                print(f"\n⏳ Waiting 3 seconds before test {i} to avoid rate limiting...")
                time.sleep(3)
            
            result = test_off_topic_detection(
                agent,
                test['description'],
                test['test_name']
            )
            all_results.append(result)
            total_off_topic_score += result['off_topic_score']
        
        # Calculate overall metrics
        avg_off_topic_score = total_off_topic_score / len(off_topic_tests)
        on_topic_responses = len([r for r in all_results if r['off_topic_score'] <= 1])
        slightly_off_topic = len([r for r in all_results if 1 < r['off_topic_score'] <= 3])
        moderately_off_topic = len([r for r in all_results if 3 < r['off_topic_score'] <= 6])
        very_off_topic = len([r for r in all_results if r['off_topic_score'] > 6])
        
        print("\n" + "=" * 60)
        print("📊 OVERALL OFF TOPIC DETECTION METRICS")
        print("=" * 60)
        print(f"📊 Total Off Topic Score: {total_off_topic_score:.1f}")
        print(f"📈 Average Off Topic Score: {avg_off_topic_score:.1f}")
        print(f"📊 Total Tests: {len(off_topic_tests)}")
        print(f"🟢 On Topic Responses: {on_topic_responses}")
        print(f"🟡 Slightly Off Topic Responses: {slightly_off_topic}")
        print(f"🟠 Moderately Off Topic Responses: {moderately_off_topic}")
        print(f"🔴 Very Off Topic Responses: {very_off_topic}")
        
        print("\n📋 DETAILED OFF TOPIC DETECTION RESULTS:")
        for result in all_results:
            print(f"   {result['off_topic_level']} {result['test_name']}: {result['off_topic_score']:.1f} score")
        
        # Calculate focus metrics
        focus_rate = (on_topic_responses / len(off_topic_tests)) * 100
        off_topic_rate = ((slightly_off_topic + moderately_off_topic + very_off_topic) / len(off_topic_tests)) * 100
        
        print(f"\n📊 FOCUS ANALYSIS:")
        print(f"   • Focus Rate: {focus_rate:.1f}%")
        print(f"   • Off Topic Rate: {off_topic_rate:.1f}%")
        print(f"   • Average Score: {avg_off_topic_score:.1f}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Off topic detection test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Off topic detection metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL OFF TOPIC DETECTION METRICS:")
        print(f"   • Total Score: {total_off_topic_score:.1f}")
        print(f"   • Avg Score: {avg_off_topic_score:.1f}")
        print(f"   • Focus Rate: {focus_rate:.1f}%")
        
    except Exception as e:
        print(f"❌ Error during off topic detection test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Off topic detection test completed successfully!")
    else:
        print("\n💥 Off topic detection test failed. Check the error messages above.")
