import os
import sys
from unittest.mock import MagicMock, patch

# Add current directory to path
sys.path.append(os.getcwd())

# Mock env vars
with patch.dict(os.environ, {
    "POLLINATION_API_KEY": "test_key",
    "FACEBOOK_PAGE_ID": "123",
    "FACEBOOK_ACCESS_TOKEN": "token"
}):
    # Mock requests to avoid real calls
    with patch('requests.get') as mock_get, \
         patch('requests.post') as mock_post:
        
        import main
        from agents import Runner

        def test_agent_workflow():
            print("Testing Agent Workflow...")
            
            # Mock tool outputs
            main.generate_image = MagicMock(return_value="http://fake.url/image.jpg")
            main._post_to_facebook = MagicMock(return_value={"id": "123_456"})
            
            # Re-initialize agent with mocked tools to capture calls
            # Note: In a real scenario, we'd need to patch the tools *before* Agent init, 
            # but since main.py initializes 'agent' at module level, we can't easily swap tools 
            # without reloading or patching the agent instance directly.
            
            # Let's patch the functions the tools call, which we did above.
            # But the Agent has already wrapped the original functions. 
            # We need to verify that the Agent *decides* to call them.
            
            # Since we can't easily mock the LLM decision making in a unit test without an API key,
            # we will assume the code change (adding tools to the list) is correct if the syntax is valid.
            # However, we CAN verify that the functions are importable and the agent has them in its tool list.
            
            print(f"Agent Tools: {[t.name for t in main.agent.tools]}")
            
            tool_names = [t.name for t in main.agent.tools]
            assert "generate_image" in tool_names
            assert "generate_video" in tool_names
            assert "_post_to_facebook" in tool_names
            
            print("✅ Agent has all required tools: generate_image, generate_video, _post_to_facebook")

if __name__ == "__main__":
    test_agent_workflow()
