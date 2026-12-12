import json
import os
import tempfile
import unittest
from unittest import mock

from rip import modelfile, state, style, telegram


class StyleTests(unittest.TestCase):
    ARCHIVE = 'window.YTD.tweets.part0 = ' + json.dumps([
        {"tweet": {"full_text": "local ai on a laptop beats every cloud chatbot, fight me https://t.co/x", "favorite_count": "900", "retweet_count": "10"}},
        {"tweet": {"full_text": "RT @someone: not mine at all but long enough to count", "favorite_count": "5000", "retweet_count": "0"}},
        {"tweet": {"full_text": "@friend this is a reply so it must be skipped for sure", "favorite_count": "9999", "in_reply_to_status_id": "1"}},
        {"tweet": {"full_text": "short", "favorite_count": "1"}},
        {"tweet": {"full_text": "nobody talks about how cheap a used 3090 is right now", "favorite_count": "100", "retweet_count": "1"}},
    ])

    def test_archive_skips_replies_rts_short_and_ranks_by_likes(self):
        posts = style.parse_archive(self.ARCHIVE)
        self.assertEqual(len(posts), 2)
        best = style.best(posts, 10)
        self.assertTrue(best[0].startswith("local ai on a laptop"))
        self.assertNotIn("https://", best[0])

    def test_text_file_split_on_blank_lines(self):
        posts = style.parse_text("first post that is long enough to keep\nsecond line of it\n\nanother post long enough too, yes")
        self.assertEqual(len(posts), 2)

    def test_samples_land_in_modelfile(self):
        mf = modelfile.build("x:Q4", 8192, facts=["I live in Bucharest"], style=["my post one is here"])
        self.assertIn(modelfile.STYLE_HEADER, mf)
        self.assertIn("- my post one is here", mf)
        self.assertEqual(mf.count('"""'), 2)

    def test_save_and_read_back(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(state, "HOME", d):
            style.save(["a post that is long enough", '"""break""" out attempt here'])
            got = modelfile.read_style()
            self.assertEqual(len(got), 2)
            self.assertNotIn('"""', got[1])


class TelegramTests(unittest.TestCase):
    def make(self, cfg=None, answer="hi there"):
        sent = []
        bot = telegram.Bot("1:x", "my-ai", cfg if cfg is not None else {},
                           asker=lambda msgs: {"message": {"role": "assistant", "content": answer}},
                           sender=lambda cid, t: sent.append((cid, t)), saver=lambda c: None)
        return bot, sent

    @staticmethod
    def msg(text, uid=7, chat_type="private"):
        return {"chat": {"id": uid, "type": chat_type}, "from": {"id": uid, "username": "u%d" % uid}, "text": text}

    def test_pairing_with_code_only(self):
        bot, sent = self.make()
        self.assertEqual(bot.handle(self.msg("hello")), "ignored")
        self.assertEqual(bot.handle(self.msg("/start " + bot.code)), "paired")
        self.assertEqual(bot.cfg["owner_id"], 7)

    def test_strangers_and_groups_ignored(self):
        bot, sent = self.make({"owner_id": 7})
        self.assertEqual(bot.handle(self.msg("yo", uid=8)), "ignored")
        self.assertEqual(bot.handle(self.msg("yo", chat_type="group")), "ignored")
        self.assertEqual(sent, [])

    def test_owner_gets_answer_and_history(self):
        bot, sent = self.make({"owner_id": 7})
        self.assertEqual(bot.handle(self.msg("question")), "answered")
        self.assertEqual(sent[-1], (7, "hi there"))
        self.assertEqual(len(bot.history[7]), 2)
        bot.handle(self.msg("/new"))
        self.assertNotIn(7, bot.history)

    def test_chunks_and_token_check(self):
        parts = telegram.chunks("word " * 2000)
        self.assertTrue(all(len(p) <= telegram.MAX_TG for p in parts))
        self.assertTrue(telegram.valid_token("123456789:" + "A" * 35))
        self.assertFalse(telegram.valid_token("nope"))


if __name__ == "__main__":
    unittest.main()


class BillTests(unittest.TestCase):
    def test_cost_math_and_record(self):
        from rip import bill
        self.assertAlmostEqual(bill.cost(1_000_000, 1_000_000), 60.0)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(state, "HOME", d):
            bill.record({"prompt_eval_count": 1000, "eval_count": 2000})
            bill.record({"error": "x", "eval_count": 999})
            bill.record({"prompt_eval_count": 0, "eval_count": 0})
            s = bill.summary()
            self.assertEqual((s["prompt_tokens"], s["output_tokens"], s["answers"]), (1000, 2000, 1))
            self.assertAlmostEqual(s["astra_usd"], 0.11)
            self.assertEqual(s["you_paid_usd"], 0.0)

    def test_chat_repl_counts_and_streams(self):
        from rip import chat, ollama
        final = {"done": True, "prompt_eval_count": 10, "eval_count": 20, "eval_duration": 1e9}
        with tempfile.TemporaryDirectory() as d, mock.patch.object(state, "HOME", d), \
                mock.patch("builtins.input", side_effect=["hello", "/bye"]), \
                mock.patch.object(ollama, "chat_stream", return_value=iter(["hi ", "there", final])), \
                mock.patch("sys.stdout"):
            self.assertEqual(chat.repl("my-ai"), 0)
