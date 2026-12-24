# BanglaFive

Match five Bangla words to their English meanings. Each round draws five different words, shuffles four choices per question and ends with a review of missed words.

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
Choose A, B, C or D: b
Correct!
```

## Add words

Edit [words.csv](words.csv) and append one Bangla word and its English meaning per line, separated by a comma. Keep the header and save as UTF-8. Choose distinct words and meanings so each question has one clear answer.

Open a pull request against `main`. Include a short note about any regional meanings that might affect the answer.

Run `python -m unittest -v` to check the vocabulary, question choices and scoring.
