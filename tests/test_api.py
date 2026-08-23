import os
import sys
import unittest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Ensure 02-echo directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "02-echo")))

from main import app, ChatRequest, get_startup_greeting


class TestEcho2Api(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def test_root_endpoint(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "online")
        self.assertEqual(data["name"], "Echo API Core")

    @patch("main.speak")
    @patch("main._get_chat")
    def test_chat_endpoint_success(self, mock_get_chat, mock_speak):
        mock_chat = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Hello Rudra, I am Echo."
        mock_chat.send_message.return_value = mock_response
        mock_get_chat.return_value = mock_chat

        response = self.client.post("/chat", json={"message": "Hello Echo"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["response"], "Hello Rudra, I am Echo.")

        mock_chat.send_message.assert_called_once_with("Hello Echo")
        mock_speak.assert_called_once_with("Hello Rudra, I am Echo.")

    @patch("main.speak")
    @patch("main._get_chat")
    @patch("main.get_relevant_memories")
    def test_chat_endpoint_with_rag_memories(self, mock_get_memories, mock_get_chat, mock_speak):
        mock_get_memories.return_value = ["User preferred editor is VS Code."]
        mock_chat = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "You use VS Code as your editor."
        mock_chat.send_message.return_value = mock_response
        mock_get_chat.return_value = mock_chat

        response = self.client.post("/chat", json={"message": "What editor do I use?"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["response"], "You use VS Code as your editor.")

        mock_get_memories.assert_called_once_with("What editor do I use?")
        # Verify dynamic instruction was passed to _get_chat
        mock_get_chat.assert_called_once()
        _, kwargs = mock_get_chat.call_args
        self.assertIn("system_instruction", kwargs)
        self.assertIn("User preferred editor is VS Code.", kwargs["system_instruction"])
        mock_chat.send_message.assert_called_once_with("What editor do I use?")
        mock_speak.assert_called_once_with("You use VS Code as your editor.")

    @patch("main.speak")
    @patch("main._get_chat")
    @patch("main.requests.post")
    def test_chat_endpoint_cloud_error_ollama_fallback_success(self, mock_requests_post, mock_get_chat, mock_speak):
        mock_chat = MagicMock()
        mock_chat.send_message.side_effect = Exception("429 Resource Exhausted")
        mock_get_chat.return_value = mock_chat

        mock_ollama_resp = MagicMock()
        mock_ollama_resp.status_code = 200
        mock_ollama_resp.json.return_value = {"response": "Hello from local Ollama fallback!"}
        mock_requests_post.return_value = mock_ollama_resp

        response = self.client.post("/chat", json={"message": "Hello Echo"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["response"], "Hello from local Ollama fallback!")

        mock_requests_post.assert_called_once_with(
            "http://localhost:11434/api/generate",
            json={"model": "llama3.2", "prompt": "Hello Echo", "stream": False},
            timeout=30,
        )
        mock_speak.assert_called_once_with("Hello from local Ollama fallback!")

    @patch("main.speak")
    @patch("main._get_chat")
    @patch("main.requests.post")
    def test_chat_endpoint_both_cloud_and_ollama_fail_graceful_degradation(self, mock_requests_post, mock_get_chat, mock_speak):
        import requests
        mock_chat = MagicMock()
        mock_chat.send_message.side_effect = Exception("503 Service Unavailable")
        mock_get_chat.return_value = mock_chat

        mock_requests_post.side_effect = requests.exceptions.ConnectionError("Failed to connect to localhost:11434")

        response = self.client.post("/chat", json={"message": "Hello Echo"})
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "error")
        self.assertEqual(data["message"], "System offline. Both cloud and local neural networks are unreachable.")

        mock_speak.assert_called_once_with("System offline. Both cloud and local neural networks are unreachable.")

    def test_get_startup_greeting_under_10_words(self):
        for _ in range(20):
            greeting = get_startup_greeting()
            self.assertIsInstance(greeting, str)
            self.assertTrue(len(greeting.strip()) > 0)
            word_count = len(greeting.split())
            self.assertLess(word_count, 10, f"Greeting '{greeting}' has {word_count} words (must be strictly under 10)")

    @patch("main.datetime")
    def test_get_startup_greeting_fallback(self, mock_datetime):
        mock_datetime.datetime.now.side_effect = Exception("System time error")
        greeting = get_startup_greeting()
        self.assertIsInstance(greeting, str)
        self.assertLess(len(greeting.split()), 10)


if __name__ == "__main__":
    unittest.main()
