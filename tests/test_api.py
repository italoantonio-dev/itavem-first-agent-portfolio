from __future__ import annotations

import unittest
from fastapi.testclient import TestClient
from itavem_first_agent.api import create_app
from itavem_first_agent.config import Settings

class FakeResponsesProvider:
    def __init__(self, ready: bool = True):
        self.ready = ready
    async def is_ready(self) -> bool:
        return self.ready
    async def respond(self, *, model: str, instructions: str, message: str) -> str:
        self.last_request = {"model": model, "instructions": instructions, "message": message}
        return "Olá. Sou Tomás Vértice."

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.fake_provider = FakeResponsesProvider()
        self.settings = Settings(openai_model="gpt-5.1", max_input_chars=8000)
        self.app = create_app(settings=self.settings, model_provider=self.fake_provider)
        self.client = TestClient(self.app)
    def tearDown(self):
        self.client.close()
    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
    def test_readiness(self):
        response = self.client.get("/ready")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ready", "model": "gpt-5.1"})
    def test_readiness_reports_missing_authorization(self):
        self.app = create_app(settings=self.settings, model_provider=FakeResponsesProvider(ready=False))
        self.client = TestClient(self.app)
        response = self.client.get("/ready")
        self.assertEqual(response.status_code, 503)
    def test_chat(self):
        response = self.client.post("/chat", json={"message": "Apresente-se."})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["agent"], "Tomás Vértice")
        self.assertEqual(response.json()["response"], "Olá. Sou Tomás Vértice.")
        self.assertEqual(response.json()["model"], "gpt-5.1")
        request = self.fake_provider.last_request
        self.assertEqual(request["model"], "gpt-5.1")
        self.assertIn("Tomás Vértice", request["instructions"])
        self.assertEqual(request["message"], "Apresente-se.")
    def test_rejects_blank_message(self):
        response = self.client.post("/chat", json={"message": "   "})
        self.assertEqual(response.status_code, 422)
    def test_rejects_unknown_fields(self):
        response = self.client.post("/chat", json={"message": "Olá", "execute": True})
        self.assertEqual(response.status_code, 422)

if __name__ == "__main__":
    unittest.main()
