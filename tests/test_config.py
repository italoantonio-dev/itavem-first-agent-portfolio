from __future__ import annotations
import os
import unittest
from unittest.mock import patch
from itavem_first_agent.config import Settings
class SettingsTests(unittest.TestCase):
    def test_default_model_and_input_limit(self):
        with patch.dict(os.environ, {}, clear=True):
            settings=Settings.from_env()
        self.assertEqual(settings.openai_model,"gpt-5.1")
        self.assertEqual(settings.max_input_chars,8000)
    def test_model_can_be_configured(self):
        with patch.dict(os.environ,{"OPENAI_MODEL":"gpt-5.1-mini"},clear=True):
            self.assertEqual(Settings.from_env().openai_model,"gpt-5.1-mini")
    def test_rejects_input_limit_above_supported_bound(self):
        with patch.dict(os.environ,{"AGENT_MAX_INPUT_CHARS":"32001"},clear=True):
            with self.assertRaisesRegex(ValueError,"AGENT_MAX_INPUT_CHARS"):
                Settings.from_env()
if __name__=="__main__": unittest.main()
