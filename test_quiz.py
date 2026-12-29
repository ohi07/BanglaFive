import tempfile
from pathlib import Path
import quiz
import io
import random
import unittest
from unittest.mock import patch

from quiz import load_words, play, questions


class QuizTests(unittest.TestCase):
    def test_round(self):
        words = load_words()
        for seed in range(50):
            items = list(questions(words, random.Random(seed)))
            self.assertEqual(len(items), 5)
            self.assertEqual(len({word for word, _ in items}), 5)
            for word, choices in items:
                self.assertEqual(len(set(choices)), 4)
                self.assertEqual(choices.count(words[word]), 1)

    def test_bad_rows(self):
        for row in ["cat", "cat,", "cat,dog,bird", "cat,ONE", "one,cat"]:
            with patch("pathlib.Path.open", return_value=io.StringIO(
                    "bangla,english\none,one\n" + row)):
                with self.assertRaisesRegex(ValueError, "line 3"):
                    load_words()

    def test_scoring_and_retry(self):
        words = load_words()
        items = list(questions(words, random.Random(7)))
        picks = ["abcd"[choices.index(words[word])] for word, choices in items]
        picks[-1] = "a" if picks[-1] != "a" else "b"
        with patch("quiz.questions", return_value=items), patch(
                "builtins.input", side_effect=["", "ab"] + picks), patch(
                "sys.stdout", new_callable=io.StringIO) as out:
            play(words)
        self.assertIn("Score: 4/5", out.getvalue())
        self.assertIn("Review:\n  " + items[-1][0], out.getvalue())

    def test_levels_and_directions(self):
        words = load_words()
        for level, count in [("easy", 2), ("normal", 4), ("hard", 6)]:
            for reverse in (False, True):
                deck = {v: k for k, v in words.items()} if reverse else words
                items = list(questions(deck, random.Random(10), level=level))
                picks = []
                for word, choices in items:
                    self.assertEqual(len(set(choices)), count)
                    picks.append("ABCDEF"[choices.index(deck[word])])
                with patch("quiz.questions", return_value=items) as draw, patch(
                        "builtins.input", side_effect=picks), patch("sys.stdout", io.StringIO()):
                    self.assertEqual(play(words, level, reverse), 5)
                    draw.assert_called_once_with(deck, level=level)

    def test_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "scores.csv"
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                quiz.show_history(path)
                quiz.record(path, "easy", False, 3)
                quiz.record(path, "hard", True, 5)
                quiz.show_history(path)
            self.assertIn("No saved rounds", out.getvalue())
            self.assertIn("easy  BN-EN  3/5", out.getvalue())
            self.assertIn("hard  EN-BN  5/5", out.getvalue())
            self.assertEqual(len(path.read_text().splitlines()), 3)

    def test_no_save(self):
        with patch("sys.argv", ["quiz.py", "--no-save"]), patch(
                "quiz.play", return_value=4), patch("quiz.record") as save:
            quiz.main()
            save.assert_not_called()

    def test_invalid_answer_feedback(self):
        words = load_words()
        items = list(questions(words, random.Random(11)))
        picks = ["x"] + ["ABCDEF"[choices.index(words[word])] for word, choices in items]
        with patch("quiz.questions", return_value=items), patch(
                "builtins.input", side_effect=picks), patch(
                "sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(play(words), 5)
        self.assertIn("Invalid choice. Please enter a letter from A to D.", out.getvalue())

    def test_utf8_bom_and_quoted_meaning(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "words.csv"
            path.write_text(
                'bangla,english\nবই,book\nকলম,pen\nমাছ,fish\n'
                'আকাশ,sky\nফুল,"flower, blossom"\n',
                encoding="utf-8-sig",
            )
            words = load_words(path)
            self.assertEqual(len(words), 5)
            self.assertEqual(words["ফুল"], "flower, blossom")

    def test_equivalent_bangla_spellings_rejected(self):
        import unicodedata
        word = "বিড়াল"
        equivalent = unicodedata.normalize("NFC", word)
        alternate = equivalent.replace("\u09a1\u09bc", "\u09dc")
        self.assertNotEqual(equivalent, alternate)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "words.csv"
            path.write_text(
                f"bangla,english\n{equivalent},cat\n{alternate},feline\n",
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "Duplicate.*line 3"):
                load_words(path)
