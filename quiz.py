"""A five-question Bangla vocabulary quiz."""
import argparse
import csv
from datetime import datetime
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


LEVELS = {"easy": 2, "normal": 4, "hard": 6}
HISTORY = Path(__file__).with_name("scores.csv")


def questions(words, rng=random, *, level="normal"):
    count = LEVELS[level]
    if len(words) < count:
        raise ValueError(f"{level} requires at least {count} words")
    for word in rng.sample(list(words), 5):
        answer = words[word]
        choices = rng.sample([v for v in words.values() if v != answer], count - 1)
        choices.append(answer)
        rng.shuffle(choices)
        yield word, choices


def play(words, level="normal", reverse=False):
    if reverse:
        words = {meaning: word for word, meaning in words.items()}
    letters = "ABCDEF"[:LEVELS[level]]
    missed = []
    for number, (word, choices) in enumerate(questions(words, level=level), 1):
        print(f"\n{number}/5   {word}")
        for letter, choice in zip(letters, choices):
            print(f"  {letter}. {choice}")
        while True:
            pick = input(f"Choose {letters[0]}-{letters[-1]}: ").strip().upper()
            if pick in list(letters):
                break
            print(f"Invalid choice. Please enter a letter from {letters[0]} to {letters[-1]}.")
        if choices[letters.index(pick)] == words[word]:
            print("Correct!")
        else:
            missed.append(word)
            print(f"Answer: {words[word]}")
    print(f"\nScore: {5 - len(missed)}/5")
    if missed:
        print("Review:")
        for word in missed:
            print(f"  {word} = {words[word]}")
    return 5 - len(missed)


def record(path, level, reverse, score):
    with path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if file.tell() == 0:
            writer.writerow(["time", "level", "direction", "score"])
        writer.writerow([datetime.now().astimezone().isoformat(timespec="seconds"),
                         level, "EN-BN" if reverse else "BN-EN", score])


def show_history(path):
    if not path.exists():
        print("No saved rounds yet.")
        return
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            print("{time}  {level}  {direction}  {score}/5".format(**row))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", choices=LEVELS, default="normal")
    parser.add_argument("--reverse", action="store_true", help="Choose Bangla meanings")
    parser.add_argument("--history", action="store_true", help="List saved scores and exit")
    parser.add_argument("--no-save", action="store_true", help="Skip score recording")
    args = parser.parse_args()
    if args.history:
        show_history(HISTORY)
        return
    score = play(load_words(), args.level, args.reverse)
    if not args.no_save:
        try:
            record(HISTORY, args.level, args.reverse, score)
        except OSError as error:
            print(f"Could not save this score: {error}")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nQuiz stopped.")
    except (OSError, ValueError, KeyError, csv.Error) as error:
        raise SystemExit(str(error))
