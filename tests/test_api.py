"""Tests for the chat API and its data tools. No network: the model is faked."""
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site" / "api"))
import _tools  # noqa: E402
import chat  # noqa: E402


def user(text):
    return {"messages": [{"role": "user", "content": text}]}


class FakeClient:
    """Mimics client.beta.messages.create, returning canned responses in order."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []
        self.beta = NS(messages=NS(create=self._create))

    def _create(self, **kwargs):
        self.calls.append(kwargs)
        return self.responses.pop(0)


def text_block(t):
    return NS(type="text", text=t)


def tool_block(name, args, id_="tu_1"):
    return NS(type="tool_use", name=name, input=args, id=id_)


class CleanMessages(unittest.TestCase):
    def test_rejects_missing_messages(self):
        for body in (None, {}, {"messages": []}, {"messages": "hi"}):
            with self.assertRaises(chat.BadRequest):
                chat.clean_messages(body)

    def test_rejects_bad_roles(self):
        with self.assertRaises(chat.BadRequest):
            chat.clean_messages({"messages": [{"role": "system", "content": "x"}]})

    def test_last_must_be_user(self):
        with self.assertRaises(chat.BadRequest):
            chat.clean_messages({"messages": [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]})

    def test_long_question_rejected(self):
        with self.assertRaises(chat.BadRequest):
            chat.clean_messages(user("x" * (chat.MAX_QUESTION_CHARS + 1)))

    def test_merges_and_trims(self):
        out = chat.clean_messages({"messages": [
            {"role": "assistant", "content": "leading assistant is dropped"},
            {"role": "user", "content": " a "}, {"role": "user", "content": "b"},
        ]})
        self.assertEqual(out, [{"role": "user", "content": "a\n\nb"}])


class HandleChat(unittest.TestCase):
    def setUp(self):
        self._key = os.environ.pop("ANTHROPIC_API_KEY", None)

    def tearDown(self):
        if self._key is not None:
            os.environ["ANTHROPIC_API_KEY"] = self._key

    def test_bad_input_is_400(self):
        status, payload = chat.handle_chat({"messages": []})
        self.assertEqual(status, 400)
        self.assertIn("error", payload)

    def test_no_key_is_503(self):
        status, payload = chat.handle_chat(user("hi"))
        self.assertEqual(status, 503)

    def test_tool_loop_returns_text_and_chart(self):
        client = FakeClient([
            NS(stop_reason="tool_use", content=[tool_block("make_chart", {
                "type": "line", "title": "T", "x_label": "Year", "y_label": "Short sleep (%)",
                "series": [{"name": "US", "points": [[2013, 35.1], [2022, 36.4]]}],
            })]),
            NS(stop_reason="end_turn", content=[text_block("Short sleep rose a little.")]),
        ])
        status, payload = chat.handle_chat(user("Chart US short sleep"), client=client)
        self.assertEqual(status, 200)
        self.assertEqual(payload["text"], "Short sleep rose a little.")
        self.assertEqual(len(payload["charts"]), 1)
        self.assertIn("remaining", payload)
        # second call carries the tool result back to the model
        last = client.calls[1]["messages"][-1]
        self.assertEqual(last["content"][0]["type"], "tool_result")
        self.assertEqual(client.calls[0]["model"], chat.MODEL)

    def test_tool_error_is_reported_to_model(self):
        client = FakeClient([
            NS(stop_reason="tool_use", content=[tool_block("get_sleep_rates", {"states": ["ZZ"]})]),
            NS(stop_reason="end_turn", content=[text_block("Try a real state.")]),
        ])
        status, _ = chat.handle_chat(user("ZZ?"), client=client)
        self.assertEqual(status, 200)
        result = client.calls[1]["messages"][-1]["content"][0]
        self.assertTrue(result.get("is_error"))

    def test_refusal(self):
        client = FakeClient([NS(stop_reason="refusal", content=[])])
        status, payload = chat.handle_chat(user("something off-limits"), client=client)
        self.assertEqual(status, 200)
        self.assertIn("can't help", payload["text"])

    def test_unexpected_error_is_500_without_details(self):
        class Boom(FakeClient):
            def _create(self, **kwargs):
                raise RuntimeError("secret details")
        status, payload = chat.handle_chat(user("hi"), client=Boom([]))
        self.assertEqual(status, 500)
        self.assertNotIn("secret", payload["error"])


class Tools(unittest.TestCase):
    def test_sleep_rates_for_a_state(self):
        out = _tools.run_tool("get_sleep_rates", {"states": ["CA"], "years": [2022]}, [])
        self.assertTrue(out["rows"])

    def test_unknown_state_raises(self):
        with self.assertRaises(ValueError):
            _tools.run_tool("get_sleep_rates", {"states": ["ZZ"]}, [])

    def test_make_chart_requires_axis_labels(self):
        with self.assertRaises(ValueError):
            _tools.make_chart("line", "T", "", "y", [{"name": "a", "points": [[1, 2]]}], [])

    def test_make_chart_caps_at_two(self):
        charts = []
        s = [{"name": "a", "points": [[1, 2], [2, 3]]}]
        _tools.make_chart("bar", "T", "x", "y", s, charts)
        _tools.make_chart("bar", "T", "x", "y", s, charts)
        with self.assertRaises(ValueError):
            _tools.make_chart("bar", "T", "x", "y", s, charts)

    def test_search_bills_links_to_legiscan(self):
        out = _tools.run_tool("search_bills", {"source": "sleep_laws", "text": "nurse overtime"}, [])
        self.assertGreater(out["total_matches"], 0)
        self.assertTrue(out["examples"])
        self.assertTrue(all(r["url"].startswith("https://legiscan.com/") for r in out["examples"]))

    def test_define(self):
        self.assertTrue(_tools.define("short sleep")["found"])
        self.assertFalse(_tools.define("quantum gravity")["found"])

    def test_every_tool_has_a_schema(self):
        names = {t["name"] for t in _tools.TOOLS}
        self.assertTrue({"get_sleep_rates", "search_bills", "make_chart", "define"} <= names)


if __name__ == "__main__":
    unittest.main()
