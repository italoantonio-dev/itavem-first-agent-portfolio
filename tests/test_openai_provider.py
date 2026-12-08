from __future__ import annotations

import json
import unittest

import httpx

from itavem_first_agent.openai_provider import OpenAIResponsesProvider


class TokenSource:
    async def get_access_token(self) -> str:
        return "synthetic-access-token"


class ResponsesProviderTests(unittest.IsolatedAsyncioTestCase):
    async def test_sends_minimal_private_streaming_request_and_extracts_text(self):
        captured = {}

        async def handler(request: httpx.Request) -> httpx.Response:
            captured["method"] = request.method
            captured["url"] = str(request.url)
            captured["headers"] = dict(request.headers)
            captured["body"] = json.loads(request.content)
            return httpx.Response(
                200,
                headers={"content-type": "text/event-stream"},
                content=(
                    b"event: response.output_text.delta\n"
                    b"data: {\"type\":\"response.output_text.delta\",\"delta\":\"Ola\"}\n\n"
                    b"event: response.completed\n"
                    b"data: {\"type\":\"response.completed\",\"response\":{\"status\":\"completed\"}}\n\n"
                ),
            )

        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        provider = OpenAIResponsesProvider(TokenSource(), client=client)
        result = await provider.respond(
            model="gpt-5.1",
            instructions="Somente consultivo.",
            message="Apresente-se.",
        )

        self.assertEqual(result, "Ola")
        self.assertEqual(captured["method"], "POST")
        self.assertEqual(captured["url"], "https://api.openai.com/v1/responses")
        self.assertEqual(captured["headers"]["authorization"], "Bearer synthetic-access-token")
        self.assertTrue(captured["body"]["stream"])
        self.assertFalse(captured["body"]["store"])
        self.assertEqual(captured["body"]["model"], "gpt-5.1")
        self.assertEqual(captured["body"]["instructions"], "Somente consultivo.")
        self.assertEqual(captured["body"]["input"], "Apresente-se.")
        self.assertNotIn("temperature", captured["body"])
        self.assertNotIn("max_output_tokens", captured["body"])
        await client.aclose()

    async def test_fails_if_stream_ends_without_completion(self):
        async def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(
                200,
                headers={"content-type": "text/event-stream"},
                content=b"event: response.output_text.delta\ndata: {\"type\":\"response.output_text.delta\",\"delta\":\"parcial\"}\n\n",
            )

        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        provider = OpenAIResponsesProvider(TokenSource(), client=client)
        with self.assertRaisesRegex(RuntimeError, "completion"):
            await provider.respond(model="gpt-5.1", instructions="x", message="y")
        await client.aclose()

    async def test_readiness_reflects_token_source_without_network(self):
        source = TokenSource()
        provider = OpenAIResponsesProvider(source)
        self.assertTrue(await provider.is_ready())


if __name__ == "__main__":
    unittest.main()
