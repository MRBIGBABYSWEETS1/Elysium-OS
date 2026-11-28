import unittest

from action_gate import InvalidToolRequest, prepare_tool_request


class ActionGateTests(unittest.TestCase):
    def test_read_only_hardware_request_needs_no_authorization(self):
        proposal = prepare_tool_request("system_summary", {})
        self.assertEqual(proposal.access, "read-only")
        self.assertFalse(proposal.requires_user_approval)
        self.assertFalse(proposal.requires_os_authorization)

    def test_network_tool_never_accepts_secret_or_filter_arguments(self):
        with self.assertRaises(InvalidToolRequest):
            prepare_tool_request("network_summary", {"include_passwords": True})

    def test_reviewed_package_install_requires_both_approval_gates(self):
        proposal = prepare_tool_request("install_package_choice", {"package_id": "firefox-esr"})
        self.assertTrue(proposal.requires_user_approval)
        self.assertTrue(proposal.requires_os_authorization)
        self.assertTrue(proposal.requires_package_preview)

    def test_arbitrary_package_is_rejected(self):
        with self.assertRaises(InvalidToolRequest):
            prepare_tool_request("install_package_choice", {"package_id": "made-up-package"})

    def test_command_text_cannot_be_smuggled_as_an_extra_argument(self):
        with self.assertRaises(InvalidToolRequest):
            prepare_tool_request(
                "install_package_choice",
                {"package_id": "vlc", "command": "rm -rf /"},
            )

    def test_shell_tool_is_not_exposed(self):
        with self.assertRaises(InvalidToolRequest):
            prepare_tool_request("run_shell", {"command": "id"})


if __name__ == "__main__":
    unittest.main()
