from __future__ import annotations

import unittest
from unittest.mock import patch

from itavem_first_agent.siwc import create_authorization_attempt


class AuthorizationUrlTests(unittest.TestCase):
    def test_uses_loopback_pkce_and_required_parameters(self):
        with patch(
            "itavem_first_agent.siwc.secrets.token_urlsafe",
            side_effect=["state-fixed", "nonce-fixed", "verifier-fixed"],
        ):
            attempt = create_authorization_attempt(
                client_id="dynamic_agent_client",
                agent_name_hint="Tomas Vertice",
                ext_agent_host_id="urn:uuid:test-host",
                redirect_uri="http://127.0.0.1:1455/auth/callback",
                initial_registration=True,
            )
        self.assertEqual(attempt.state, "state-fixed")
        self.assertEqual(attempt.nonce, "nonce-fixed")
        self.assertEqual(attempt.code_verifier, "verifier-fixed")
        self.assertEqual(attempt.query["client_id"], "dynamic_agent_client")
        self.assertEqual(attempt.query["code_challenge_method"], "S256")
        self.assertEqual(
            attempt.query["scope"],
            "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct",
        )
        self.assertEqual(attempt.query["resource"], "https://api.openai.com/v1")
        self.assertEqual(attempt.query["ext_agent_host_id"], "urn:uuid:test-host")
        self.assertEqual(attempt.query["agent_name_hint"], "Tomas Vertice")
        self.assertEqual(attempt.query["redirect_uri"], "http://127.0.0.1:1455/auth/callback")
        self.assertNotIn("verifier-fixed", attempt.url)

    def test_rejects_non_loopback_redirect_uri(self):
        with self.assertRaises(ValueError):
            create_authorization_attempt(
                client_id="dynamic_agent_client",
                agent_name_hint="Tomas Vertice",
                ext_agent_host_id="urn:uuid:test-host",
                redirect_uri="http://example.com/auth/callback",
                initial_registration=True,
            )

    def test_omits_registration_name_after_issued_client_id(self):
        attempt = create_authorization_attempt(
            client_id="oaiapp_issued",
            agent_name_hint="First Agent",
            ext_agent_host_id="urn:uuid:test-host",
            redirect_uri="http://127.0.0.1:1455/auth/callback",
            initial_registration=False,
        )
        self.assertNotIn("agent_name_hint", attempt.query)

    def test_rejects_blank_registration_name(self):
        with self.assertRaises(ValueError):
            create_authorization_attempt(
                client_id="dynamic_agent_client",
                agent_name_hint="  ",
                ext_agent_host_id="urn:uuid:test-host",
                redirect_uri="http://127.0.0.1:1455/auth/callback",
                initial_registration=True,
            )


if __name__ == "__main__":
    unittest.main()
