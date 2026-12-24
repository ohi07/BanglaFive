"""A five-question Bangla vocabulary quiz."""
import csv
import random
import unicodedata
from pathlib import Path


def load_words(path=Path(__file__).with_name("words.csv")):
    words = {}
    meanings = set()
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        if next(rows, None) != ["bangla", "english"]:
            raise ValueError("Expected header bangla,english")
        for row in rows:
            if not row:
                continue
            if len(row) != 2 or not all(field.strip() for field in row):
                raise ValueError(f"Check the two fields on line {rows.line_num}")
            word = unicodedata.normalize("NFC", row[0].strip())
            meaning = row[1].strip().casefold()
            if word in words or meaning in meanings:
                raise ValueError(f"Duplicate word or meaning on line {rows.line_num}")
            words[word] = meaning
            meanings.add(meaning)
    if len(words) < 5:
        raise ValueError("Add at least five words")
    return words


def questions(words, rng=random):
    for word in rng.sample(list(words), 5):
        answer = words[word]
        choices = rng.sample([v for v in words.values() if v != answer], 3)
        choices.append(answer)
        rng.shuffle(choices)
        yield word, choices


def play(words):
    missed = []
    for number, (word, choices) in enumerate(questions(words), 1):
        print(f"\n{number}/5   {word}")
        for letter, choice in zip("ABCD", choices):
            print(f"  {letter}. {choice}")
        while True:
            pick = input("Choose A, B, C or D: ").strip().upper()
            if pick in ("A", "B", "C", "D"):
                break
        if choices["ABCD".index(pick)] == words[word]:
            print("Correct!")
        else:
            missed.append(word)
            print(f"Answer: {words[word]}")
    print(f"\nScore: {5 - len(missed)}/5")
    if missed:
        print("Review:")
        for word in missed:
            print(f"  {word} = {words[word]}")


if __name__ == "__main__":
    try:
        play(load_words())
    except (EOFError, KeyboardInterrupt):
        print("\nQuiz stopped.")
    except (OSError, ValueError) as error:
        raise SystemExit(str(error))
