import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Ensure 02-echo directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "02-echo")))

import commands


class TestEcho2Tools(unittest.TestCase):

    def test_get_date(self):
        with patch("datetime.datetime") as mock_dt:
            mock_dt.now.return_value.strftime.return_value = "22 August 2026"
            result = commands.get_date()
            self.assertEqual(result, "Today is 22 August 2026.")

    def test_get_time(self):
        with patch("datetime.datetime") as mock_dt:
            mock_dt.now.return_value.strftime.return_value = "09:30 PM"
            result = commands.get_time()
            self.assertEqual(result, "The current time is 09:30 PM.")

    def test_open_youtube(self):
        with patch("webbrowser.open") as mock_wb:
            result = commands.open_youtube()
            self.assertEqual(result, "Opened YouTube successfully.")
            mock_wb.assert_called_once_with("https://youtube.com")

    def test_search_web(self):
        with patch("webbrowser.open") as mock_wb:
            result = commands.search_web("Google Gemini API")
            self.assertIn("Google Gemini API", result)
            mock_wb.assert_called_once_with("https://www.google.com/search?q=Google+Gemini+API")

    def test_open_notepad(self):
        with patch("subprocess.Popen") as mock_popen:
            result = commands.open_notepad()
            self.assertEqual(result, "Opened Notepad successfully.")
            mock_popen.assert_called_once_with(["notepad.exe"], shell=True)

    def test_open_calculator(self):
        with patch("subprocess.Popen") as mock_popen:
            result = commands.open_calculator()
            self.assertEqual(result, "Opened Calculator successfully.")
            mock_popen.assert_called_once_with(["calc.exe"], shell=True)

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

    def test_tools_registered(self):
        self.assertIn(commands.open_chrome, commands.tools)
        self.assertIn(commands.open_notepad, commands.tools)
        self.assertIn(commands.open_calculator, commands.tools)
        self.assertIn(commands.get_date, commands.tools)
        self.assertIn(commands.get_time, commands.tools)
        self.assertIn(commands.open_youtube, commands.tools)
        self.assertIn(commands.search_web, commands.tools)
        self.assertIn(commands.adjust_volume, commands.tools)
        self.assertIn(commands.exit_assistant, commands.tools)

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


if __name__ == "__main__":
    unittest.main()
