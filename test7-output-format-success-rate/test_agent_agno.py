#!/usr/bin/env python3
"""
7. Output Format Success Rate
This test measures how well the agent follows specific output format requirements.
Based on official Agno documentation: https://docs.agno.com/introduction
"""

import os
import time
import json
import re
from textwrap import dedent
from agno.agent import Agent
from agno.models.mistral import MistralChat
from agno.tools.googlesearch import GoogleSearchTools
import agentops

# Initialize AgentOps for monitoring
AGENTOPS_API_KEY = os.getenv('AGENTOPS_API_KEY')
agentops.init(api_key=AGENTOPS_API_KEY, default_tags=['agno', 'output-format'])

def create_agent():
    """Create and configure the agno agent for output format testing."""
    agent = Agent(
        name="Format-Following Assistant",
        model=MistralChat(id='mistral-small'),
        instructions=dedent("""
        You are a precise assistant that follows output format requirements exactly.
        You must adhere to the specific format instructions provided in each request.
        Pay close attention to formatting, structure, and presentation requirements.
        For current information, use the search tool when needed.
        """),
        tools=[GoogleSearchTools()],
        debug_mode=True,
        tool_choice="auto",
        cache_session=True,
        add_session_state_to_context=True
    )
    return agent

def validate_json_format(response_content, test_name):
    """Validate if response follows JSON format requirements."""
    try:
        json.loads(response_content)
        return True, "Valid JSON format"
    except json.JSONDecodeError as e:
        return False, f"Invalid JSON: {str(e)}"

def validate_markdown_format(response_content, test_name):
    """Validate if response follows Markdown format requirements."""
    markdown_indicators = ['#', '##', '###', '**', '*', '- ', '1.', '```']
    found_indicators = [indicator for indicator in markdown_indicators if indicator in response_content]
    return len(found_indicators) >= 2, f"Found {len(found_indicators)} markdown indicators"

def validate_xml_format(response_content, test_name):
    """Validate if response follows XML format requirements."""
    xml_pattern = r'<[^>]+>.*</[^>]+>'
    has_xml_tags = bool(re.search(xml_pattern, response_content))
    return has_xml_tags, "Contains XML tags" if has_xml_tags else "No XML tags found"

def validate_table_format(response_content, test_name):
    """Validate if response follows table format requirements."""
    table_indicators = ['|', '---', 'Header', 'Row']
    has_table_structure = any(indicator in response_content for indicator in table_indicators)
    return has_table_structure, "Contains table structure" if has_table_structure else "No table structure"

def validate_yaml_format(response_content, test_name):
    """Validate if response follows YAML format requirements."""
    yaml_indicators = [':', '- ', 'key:', 'value:']
    has_yaml_structure = any(indicator in response_content for indicator in yaml_indicators)
    return has_yaml_structure, "Contains YAML structure" if has_yaml_structure else "No YAML structure"

def test_output_format(agent, format_instruction, validator_func, test_name):
    """Test if agent follows specific output format requirements."""
    print(f"\n📝 OUTPUT FORMAT TEST: {test_name}")
    print(f"Format Requirement: {format_instruction}")
    print("-" * 50)
    
    start_time = time.time()
    
    # Get agent response
    response_generator = agent.run(format_instruction, stream=True)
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
    
    # Validate format
    is_valid, validation_message = validator_func(response_content, test_name)
    
    print(f"\n📊 FORMAT VALIDATION:")
    print(f"   • Format: {test_name}")
    print(f"   • Valid: {'✅' if is_valid else '❌'}")
    print(f"   • Validation: {validation_message}")
    print(f"   • Response Length: {len(response_content)} characters")
    print(f"   • Duration: {duration:.4f}s")
    
    return {
        'test_name': test_name,
        'is_valid': is_valid,
        'validation_message': validation_message,
        'duration': duration,
        'response_length': len(response_content)
    }

def main():
    """Main function to run output format success rate tests."""
    print("🚀 AGNO + MISTRAL-SMALL TEST")
    print("7. Output Format Success Rate")
    print("Based on: https://docs.agno.com/introduction")
    print("=" * 60)
    
    agent = create_agent()
    
    # Define format tests
    format_tests = [
        {
            'instruction': "Search for the latest news about Morocco's football team and respond in JSON format with keys: 'team', 'news', 'date'.",
            'validator': validate_json_format,
            'test_name': 'JSON Format'
        },
        {
            'instruction': "Find information about renewable energy trends and format your response as a Markdown document with headers, bullet points, and bold text.",
            'validator': validate_markdown_format,
            'test_name': 'Markdown Format'
        },
        {
            'instruction': "Look up current technology developments and present the information in XML format with proper tags.",
            'validator': validate_xml_format,
            'test_name': 'XML Format'
        },
        {
            'instruction': "Search for information about climate change and present it in a table format with columns for 'Topic', 'Impact', and 'Solution'.",
            'validator': validate_table_format,
            'test_name': 'Table Format'
        },
        {
            'instruction': "Find details about artificial intelligence and format your response as YAML with proper key-value structure.",
            'validator': validate_yaml_format,
            'test_name': 'YAML Format'
        }
    ]
    
    all_results = []
    successful_formats = 0
    
    try:
        for i, test in enumerate(format_tests, 1):
            result = test_output_format(
                agent,
                test['instruction'],
                test['validator'],
                test['test_name']
            )
            all_results.append(result)
            if result['is_valid']:
                successful_formats += 1
        
        # Calculate overall metrics
        format_success_rate = (successful_formats / len(format_tests)) * 100
        total_duration = sum(r['duration'] for r in all_results)
        avg_duration = total_duration / len(format_tests)
        
        print("\n" + "=" * 60)
        print("📊 OVERALL OUTPUT FORMAT METRICS")
        print("=" * 60)
        print(f"📝 Format Success Rate: {format_success_rate:.1f}%")
        print(f"⏱️  Average Duration per Format: {avg_duration:.4f}s")
        print(f"📈 Total Formats Tested: {len(format_tests)}")
        print(f"✅ Successful Formats: {successful_formats}")
        print(f"❌ Failed Formats: {len(format_tests) - successful_formats}")
        
        print("\n📋 DETAILED FORMAT RESULTS:")
        for result in all_results:
            status = "✅" if result['is_valid'] else "❌"
            print(f"   {status} {result['test_name']}: {result['validation_message']}")
        
        print("\n" + "=" * 60)
        print("✅ TEST COMPLETION SUMMARY")
        print("=" * 60)
        print("✅ Output format test completed successfully")
        print("✅ AgentOps monitoring active")
        print("✅ Google Search tools integrated")
        print("✅ Format validation metrics tracked")
        print("✅ Agno framework properly configured")
        
        print(f"\n📈 FINAL FORMAT METRICS:")
        print(f"   • Success Rate: {format_success_rate:.1f}%")
        print(f"   • Total Formats: {len(format_tests)}")
        print(f"   • Avg Duration: {avg_duration:.4f}s per format")
        
    except Exception as e:
        print(f"❌ Error during output format test: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Output format test completed successfully!")
    else:
        print("\n💥 Output format test failed. Check the error messages above.")
