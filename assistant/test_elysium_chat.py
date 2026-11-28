import json
import unittest
from unittest.mock import patch

import elysium_chat


class LocalAssistantTests(unittest.TestCase):
    def test_read_only_tool_result_is_returned_to_model(self):
        response = {
            "choices": [{"message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": "call-1",
                    "function": {"name": "system_summary", "arguments": "{}"},
                }],
            }}]
        }
        messages = [{"role": "system", "content": "test"}, {"role": "user", "content": "specs?"}]
        with patch.object(elysium_chat, "request_model", return_value=response), patch.object(
            elysium_chat, "system_summary", return_value={"cpu": "test cpu"}
        ):
            answer, result_messages = elysium_chat.chat_once(messages)
        self.assertEqual(answer, "")
        tool_result = json.loads(result_messages[-1]["content"])
        self.assertEqual(tool_result, {"cpu": "test cpu"})

    def test_package_call_only_returns_an_approval_proposal(self):
        response = {
            "choices": [{"message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": "call-2",
                    "function": {
                        "name": "install_package_choice",
                        "arguments": '{"package_id":"vlc"}',
                    },
                }],
            }}]
        }
        messages = [{"role": "system", "content": "test"}, {"role": "user", "content": "install vlc"}]
        with patch.object(elysium_chat, "request_model", return_value=response):
            _, result_messages = elysium_chat.chat_once(messages)
        tool_result = json.loads(result_messages[-1]["content"])
        self.assertEqual(tool_result["status"], "approval_required")
        self.assertEqual(tool_result["execution"], "not_available_in_this_prototype")

    def test_model_cannot_call_a_shell_tool(self):
        response = {
            "choices": [{"message": {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": "call-3",
                    "function": {"name": "run_shell", "arguments": '{"command":"id"}'},
                }],
            }}]
        }
        messages = [{"role": "system", "content": "test"}, {"role": "user", "content": "run id"}]
        with patch.object(elysium_chat, "request_model", return_value=response):
            with self.assertRaises(ValueError):
                elysium_chat.chat_once(messages)


if __name__ == "__main__":
    unittest.main()
