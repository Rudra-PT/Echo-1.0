import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Ensure 02-echo directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "02-echo")))

import commands


class TestEcho2Tools(unittest.TestCase):

    def test_open_app(self):
        with patch("pyautogui.press") as mock_press, \
             patch("pyautogui.write") as mock_write, \
             patch("time.sleep"):
            result = commands.open_app("Spotify")
            self.assertEqual(result, "Launched Spotify successfully.")
            mock_press.assert_any_call("win")
            mock_press.assert_any_call("enter")
            mock_write.assert_called_once_with("Spotify", interval=0.05)

    def test_perform_calculation(self):
        self.assertEqual(commands.perform_calculation("1250 * 45"), "56250")
        self.assertEqual(commands.perform_calculation("sqrt(144) + 10"), "22.0")
        self.assertEqual(commands.perform_calculation("2 ** 8"), "256")
        self.assertEqual(commands.perform_calculation("2 ^ 3"), "8")

    def test_type_text(self):
        with patch("pyautogui.write") as mock_write, \
             patch("time.sleep"):
            result = commands.type_text("Hello World")
            self.assertEqual(result, "Typed: Hello World")
            mock_write.assert_called_once_with("Hello World", interval=0.02)

    def test_press_shortcut(self):
        with patch("pyautogui.hotkey") as mock_hotkey:
            res1 = commands.press_shortcut("ctrl+s")
            self.assertEqual(res1, "Executed shortcut: ctrl+s")
            mock_hotkey.assert_called_with("ctrl", "s")

            res2 = commands.press_shortcut("win+d")
            self.assertEqual(res2, "Executed shortcut: win+d")
            mock_hotkey.assert_called_with("win", "d")

            res3 = commands.press_shortcut("alt+tab")
            self.assertEqual(res3, "Executed shortcut: alt+tab")
            mock_hotkey.assert_called_with("alt", "tab")

    def test_search_web(self):
        with patch("webbrowser.open") as mock_wb:
            result = commands.search_web("Google Gemini API")
            self.assertIn("Google Gemini API", result)
            mock_wb.assert_called_once_with("https://www.google.com/search?q=Google+Gemini+API")

    def test_adjust_volume(self):
        with patch("pyautogui.press") as mock_press:
            res_up = commands.adjust_volume("up")
            self.assertEqual(res_up, "System volume increased.")
            mock_press.assert_called_with("volumeup")

            res_down = commands.adjust_volume("down")
            self.assertEqual(res_down, "System volume decreased.")
            mock_press.assert_called_with("volumedown")

            res_mute = commands.adjust_volume("mute")
            self.assertEqual(res_mute, "System volume muted/toggled.")
            mock_press.assert_called_with("volumemute")

    def test_exit_assistant(self):
        result = commands.exit_assistant()
        self.assertEqual(result, "COMMAND_EXIT_SYSTEM")
        self.assertTrue(commands._should_exit)

    def test_get_system_health_with_battery(self):
        with patch("psutil.cpu_percent", return_value=15.5), \
             patch("psutil.virtual_memory") as mock_vm, \
             patch("psutil.sensors_battery") as mock_batt:
            mock_vm.return_value.used = 8 * (1024 ** 3)
            mock_vm.return_value.total = 16 * (1024 ** 3)
            mock_vm.return_value.percent = 50.0

            mock_batt_obj = MagicMock()
            mock_batt_obj.percent = 85
            mock_batt_obj.power_plugged = True
            mock_batt.return_value = mock_batt_obj

            result = commands.get_system_health()
            self.assertIn("CPU usage is at 15.5%", result)
            self.assertIn("8.0 GB out of 16.0 GB (50.0%)", result)
            self.assertIn("Battery is at 85% and plugged in.", result)

    def test_get_system_health_no_battery(self):
        with patch("psutil.cpu_percent", return_value=5.0), \
             patch("psutil.virtual_memory") as mock_vm, \
             patch("psutil.sensors_battery", return_value=None):
            mock_vm.return_value.used = 4 * (1024 ** 3)
            mock_vm.return_value.total = 8 * (1024 ** 3)
            mock_vm.return_value.percent = 50.0

            result = commands.get_system_health()
            self.assertIn("CPU usage is at 5.0%", result)
            self.assertIn("Battery status is unavailable", result)

    def test_tools_registered(self):
        self.assertIn(commands.open_app, commands.tools)
        self.assertIn(commands.perform_calculation, commands.tools)
        self.assertIn(commands.type_text, commands.tools)
        self.assertIn(commands.press_shortcut, commands.tools)
        self.assertIn(commands.search_web, commands.tools)
        self.assertIn(commands.adjust_volume, commands.tools)
        self.assertIn(commands.get_system_health, commands.tools)
        self.assertIn(commands.remember_fact, commands.tools)
        self.assertIn(commands.recall_memory, commands.tools)
        self.assertIn(commands.capture_and_analyze_screen, commands.tools)
        self.assertIn(commands.exit_assistant, commands.tools)

    def test_remember_fact(self):
        with patch("commands._get_memory_collection") as mock_get_col:
            mock_col = MagicMock()
            mock_get_col.return_value = mock_col

            res = commands.remember_fact("User prefers dark mode in all apps")
            self.assertIn("Successfully remembered", res)
            self.assertIn("User prefers dark mode in all apps", res)
            mock_col.add.assert_called_once()
            args, kwargs = mock_col.add.call_args
            self.assertEqual(kwargs["documents"], ["User prefers dark mode in all apps"])

    def test_remember_fact_empty(self):
        res = commands.remember_fact("   ")
        self.assertEqual(res, "Cannot store empty fact.")

    def test_recall_memory(self):
        with patch("commands._get_memory_collection") as mock_get_col:
            mock_col = MagicMock()
            mock_col.count.return_value = 2
            mock_col.query.return_value = {
                "documents": [["User preferred editor is VS Code.", "User project is Echo."]],
                "distances": [[0.15, 0.35]],
            }
            mock_get_col.return_value = mock_col

            res = commands.recall_memory("preferred editor")
            self.assertIn("Recalled memories:", res)
            self.assertIn("User preferred editor is VS Code.", res)
            mock_col.query.assert_called_once_with(query_texts=["preferred editor"], n_results=2)

    def test_recall_memory_empty_db(self):
        with patch("commands._get_memory_collection") as mock_get_col:
            mock_col = MagicMock()
            mock_col.count.return_value = 0
            mock_get_col.return_value = mock_col

            res = commands.recall_memory("editor")
            self.assertEqual(res, "No relevant memories found.")

    def test_get_relevant_memories(self):
        with patch("commands._get_memory_collection") as mock_get_col:
            mock_col = MagicMock()
            mock_col.count.return_value = 1
            mock_col.query.return_value = {
                "documents": [["User likes Python"]],
                "distances": [[0.2]],
            }
            mock_get_col.return_value = mock_col

            memories = commands.get_relevant_memories("Python")
            self.assertEqual(memories, ["User likes Python"])

    @patch("pyautogui.screenshot")
    @patch("commands.genai.Client")
    def test_capture_and_analyze_screen_success(self, mock_genai_client, mock_screenshot):
        from PIL import Image
        mock_img = Image.new("RGB", (100, 100), color="blue")
        mock_screenshot.return_value = mock_img

        mock_client_instance = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "You have VS Code open with main.py."
        mock_client_instance.models.generate_content.return_value = mock_response
        mock_genai_client.return_value = mock_client_instance

        commands._client = mock_client_instance
        result = commands.capture_and_analyze_screen("What is on my screen?")
        self.assertEqual(result, "You have VS Code open with main.py.")
        mock_client_instance.models.generate_content.assert_called_once()

    @patch("pyautogui.screenshot", side_effect=Exception("Display capture failed"))
    def test_capture_and_analyze_screen_error(self, mock_screenshot):
        result = commands.capture_and_analyze_screen("What is on my screen?")
        self.assertIn("Failed to capture and analyze screen", result)

    def test_execute_empty(self):
        self.assertFalse(commands.execute(""))
        self.assertFalse(commands.execute("   "))

    @patch("commands.speak")
    @patch("commands._get_chat")
    def test_execute_with_llm(self, mock_get_chat, mock_speak):
        mock_chat = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Hello Rudra! How can I help?"
        mock_chat.send_message.return_value = mock_response
        mock_get_chat.return_value = mock_chat

        res = commands.execute("Hello Echo")
        self.assertTrue(res)
        mock_chat.send_message.assert_called_once_with("hello echo")
        mock_speak.assert_called_once_with("Hello Rudra! How can I help?")

    @patch("commands.speak")
    @patch("commands._get_chat")
    @patch("commands.requests.post")
    def test_execute_cloud_error_ollama_fallback(self, mock_requests_post, mock_get_chat, mock_speak):
        mock_chat = MagicMock()
        mock_chat.send_message.side_effect = Exception("429 Resource Exhausted")
        mock_get_chat.return_value = mock_chat

        mock_ollama_resp = MagicMock()
        mock_ollama_resp.status_code = 200
        mock_ollama_resp.json.return_value = {"response": "Hello from local Ollama fallback!"}
        mock_requests_post.return_value = mock_ollama_resp

        res = commands.execute("Hello Echo")
        self.assertTrue(res)
        mock_requests_post.assert_called_once_with(
            "http://localhost:11434/api/generate",
            json={"model": "llama3.2", "prompt": "hello echo", "stream": False},
            timeout=30,
        )
        mock_speak.assert_called_once_with("Hello from local Ollama fallback!")

    @patch("commands.speak")
    @patch("commands._get_chat")
    @patch("commands.requests.post")
    def test_execute_both_cloud_and_ollama_fail_graceful_degradation(self, mock_requests_post, mock_get_chat, mock_speak):
        import requests
        mock_chat = MagicMock()
        mock_chat.send_message.side_effect = Exception("503 Service Unavailable")
        mock_get_chat.return_value = mock_chat

        mock_requests_post.side_effect = requests.exceptions.ConnectionError("Failed to connect")

        res = commands.execute("Hello Echo")
        self.assertFalse(res)
        mock_speak.assert_called_once_with("System offline. Both cloud and local neural networks are unreachable.")


if __name__ == "__main__":
    unittest.main()
