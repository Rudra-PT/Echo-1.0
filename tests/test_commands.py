import os
import sys
import unittest
from unittest.mock import MagicMock, patch

# Ensure 01-echo directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "01-echo")))

import commands


class TestEchoCommands(unittest.TestCase):

    def setUp(self):
        self.speak_patcher = patch("commands.speak")
        self.mock_speak = self.speak_patcher.start()

    def tearDown(self):
        self.speak_patcher.stop()

    def test_empty_command(self):
        self.assertFalse(commands.execute(""))
        self.assertFalse(commands.execute("   "))

    def test_date_command(self):
        with patch("datetime.datetime") as mock_dt:
            mock_dt.now.return_value.strftime.return_value = "17 August 2026"
            res = commands.execute("what is the date")
            self.assertTrue(res)
            self.mock_speak.assert_called_with("Today is 17 August 2026")

    def test_date_variations(self):
        self.assertTrue(commands.execute("tell me the date"))
        self.assertTrue(commands.execute("what's the date"))
        self.assertTrue(commands.execute("today's date"))

    def test_time_command(self):
        with patch("datetime.datetime") as mock_dt:
            mock_dt.now.return_value.strftime.return_value = "07:30 PM"
            res = commands.execute("what is the time")
            self.assertTrue(res)
            self.mock_speak.assert_called_with("The time is 07:30 PM")

    def test_time_variations(self):
        self.assertTrue(commands.execute("what's the time"))
        self.assertTrue(commands.execute("tell me the time"))

    def test_open_youtube(self):
        with patch("webbrowser.open") as mock_wb:
            res = commands.execute("open youtube")
            self.assertTrue(res)
            mock_wb.assert_called_once_with("https://youtube.com")

    def test_search_command_clean_query(self):
        with patch("webbrowser.open") as mock_wb:
            res = commands.execute("search for artificial intelligence")
            self.assertTrue(res)
            mock_wb.assert_called_once_with("https://www.google.com/search?q=artificial+intelligence")

    def test_search_command_special_characters(self):
        with patch("webbrowser.open") as mock_wb:
            res = commands.execute("search C++ & Python 100% tutorial")
            self.assertTrue(res)
            mock_wb.assert_called_once_with("https://www.google.com/search?q=c%2B%2B+%26+python+100%25+tutorial")

    def test_open_notepad(self):
        with patch("commands.open_application", return_value=True) as mock_open:
            res = commands.execute("open notepad")
            self.assertTrue(res)
            mock_open.assert_called_once_with("Notepad", ["notepad.exe"])

    def test_open_calculator(self):
        with patch("commands.open_application", return_value=True) as mock_open:
            res = commands.execute("open calculator")
            self.assertTrue(res)
            mock_open.assert_called_once_with("Calculator", ["calc.exe"])

    def test_volume_controls(self):
        with patch("pyautogui.press") as mock_press:
            self.assertTrue(commands.execute("volume up"))
            mock_press.assert_called_with("volumeup")

            self.assertTrue(commands.execute("volume down"))
            mock_press.assert_called_with("volumedown")

            self.assertTrue(commands.execute("mute"))
            mock_press.assert_called_with("volumemute")

    def test_exit_command(self):
        with self.assertRaises(SystemExit) as cm:
            commands.execute("exit")
        self.assertEqual(cm.exception.code, 0)

    def test_unrecognized_command(self):
        res = commands.execute("play jazz music on spotify")
        self.assertFalse(res)
        self.mock_speak.assert_called_with("I'm not sure how to do that yet.")


if __name__ == "__main__":
    unittest.main()
