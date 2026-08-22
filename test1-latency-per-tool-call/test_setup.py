#!/usr/bin/env python3
"""
Setup test to verify agno installation and configuration.
This script tests the basic setup without requiring API keys.
"""

def test_imports():
    """Test that all required modules can be imported."""
    print("Testing imports...")
    
    try:
        from agno.agent import Agent
        print("✅ agno.agent.Agent imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import agno.agent.Agent: {e}")
        return False
    
    try:
        from agno.models.mistral import MistralChat
        print("✅ agno.models.mistral.MistralChat imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import agno.models.mistral.MistralChat: {e}")
        return False
    
    try:
        from agno.tools.googlesearch import GoogleSearchTools
        print("✅ agno.tools.googlesearch.GoogleSearchTools imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import agno.tools.googlesearch.GoogleSearchTools: {e}")
        return False
    
    try:
        import agentops
        print("✅ agentops imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import agentops: {e}")
        return False
    
    return True

def test_agent_creation():
    """Test that an agent can be created (without API key)."""
    print("\nTesting agent creation...")
    
    try:
        from agno.agent import Agent
        from agno.models.mistral import MistralChat
        from agno.tools.googlesearch import GoogleSearchTools
        
        # Create agent without running it
        agent = Agent(
            name="Test Agent",
            model=MistralChat(id='mistral-small'),
            tools=[GoogleSearchTools()],
            debug_mode=True
        )
        print("✅ Agent created successfully")
        print(f"   - Agent name: {agent.name}")
        print(f"   - Model: {agent.model}")
        print(f"   - Tools: {len(agent.tools)} tool(s) configured")
        return True
        
    except Exception as e:
        print(f"❌ Failed to create agent: {e}")
        return False

def test_environment():
    """Test environment setup."""
    print("\nTesting environment...")
    
    import os
    
    # Check for Mistral API key
    mistral_key = os.getenv('MISTRAL_API_KEY')
    if mistral_key:
        print("✅ MISTRAL_API_KEY is set")
    else:
        print("⚠️  MISTRAL_API_KEY is not set (required for running tests)")
        print("   Set it with: export MISTRAL_API_KEY='your_key_here'")
    
    # Check Python version
    import sys
    print(f"✅ Python version: {sys.version}")
    
    return True

def main():
    """Run all setup tests."""
    print("AGNO + MISTRAL-SMALL SETUP TEST")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
    
    # Test agent creation
    if not test_agent_creation():
        all_passed = False
    
    # Test environment
    if not test_environment():
        all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All setup tests passed!")
        print("\nTo run the full test suite:")
        print("1. Set your Mistral API key: export MISTRAL_API_KEY='your_key'")
        print("2. Run: python test_agent_agno.py")
    else:
        print("💥 Some setup tests failed. Check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    main()

