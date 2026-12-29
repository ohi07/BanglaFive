# BanglaFive

Match five Bangla words to their English meanings. Each round draws five different words, shuffles the choices per question and ends with a review of missed words.

## Play

Use Python 3.9 or newer and a terminal with a Bengali font. No packages or account required.

```sh
git clone https://github.com/ohi07/BanglaFive.git
cd BanglaFive
python quiz.py
```

On Windows you can also run `py -3 quiz.py`. On macOS or Linux use `python3 quiz.py` if needed.

```text
1/5   বিড়াল
  A. moon
  B. cat
  C. flower
  D. river
Choose A-D: b
Correct!
```

## Add words

Edit [words.csv](words.csv) and append one Bangla word and its English meaning per line, separated by a comma. Keep the header and save as UTF-8. Choose distinct words and meanings so each question has one clear answer.

Tip: In Windows Notepad, choose UTF-8 as the encoding when saving `words.csv` to prevent garbled Bangla characters.

Open a pull request against `main`. Include a short note about any regional meanings that might affect the answer.

Run `python -m unittest -v` to check the vocabulary, question choices and scoring.

## Round options

Easy gives two choices per question, normal (default) gives four, and hard gives six. Use reverse mode to see an English prompt and choose the Bangla word.

```sh
python quiz.py --level easy
python quiz.py --reverse --level hard
python quiz.py --history
python quiz.py --no-save
```

Completed rounds append the local time, difficulty, direction and score to `scores.csv` beside the script. Git ignores this file. Delete it to clear history, or use `--no-save` to skip recording a round.

## Quiz tips

- Start with Easy mode when learning unfamiliar words.
- Progress to Normal and Hard mode as your vocabulary improves.
- Use reverse mode to practise recalling Bengali words.
- Review your score history to track your progress.