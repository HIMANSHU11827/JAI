import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Mock the entire audio_utils module before it's imported
sys.modules['audio_utils'] = MagicMock()

# Add the parent directory to the path so we can import our modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import load_model
from tools import AVAILABLE_TOOLS
from agent import Agent, create_tool_prompt

class TestAssistant(unittest.TestCase):

    def test_all_tools_are_available(self):
        """
        Tests that all our implemented tools are present in the AVAILABLE_TOOLS dictionary.
        """
        expected_tools = [
            "get_current_datetime",
            "search_web",
            "read_webpage",
            "move_mouse",
            "click_mouse",
            "type_text",
            "take_screenshot",
        ]
        for tool in expected_tools:
            self.assertIn(tool, AVAILABLE_TOOLS)

    def test_agent_initialization(self):
        """
        Tests that our Agent class initializes correctly with mock model and tokenizer.
        """
        mock_model = MagicMock()
        mock_tokenizer = MagicMock()

        agent = Agent(mock_model, mock_tokenizer)

        self.assertIsNotNone(agent)
        self.assertEqual(agent.model, mock_model)
        self.assertEqual(agent.tokenizer, mock_tokenizer)

    def test_tool_prompt_creation(self):
        """
        Tests that the tool prompt is created correctly and includes our tools.
        """
        prompt = create_tool_prompt()
        self.assertIn("You are a helpful AI assistant", prompt)
        self.assertIn("`search_web`", prompt)
        self.assertIn("`move_mouse`", prompt)

if __name__ == '__main__':
    unittest.main()
