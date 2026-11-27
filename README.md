# detective
A command-line tool for searching UTF-8 text files for a text pattern and printing matching lines. Search is case-insensitive by default. Optional flags can perform a case-sensitive search, show line numbers, highlight matches, or print only the matching line numbers. Inspired by GNU grep.
## Documentation
### Target assessment level
The assessment level target of this work is 3.
### Specification
#### What does the program do?
The program:
1. accepts a non-empty literal text pattern and the path to a UTF-8 text file
2. reads the file one line at a time and searches each line using a simplified Boyer-Moore algorithm with the bad-character rule; matching is case-insensitive by default, or case-sensitive with `--case-sensitive`
3. prints each matching line, optionally showing line numbers with `--numbered`, highlighting matches with `--highlight`, or printing only matching line numbers with `--only-nums`
#### Data format
The pattern and text file must be encoded in UTF-8. The pattern can't contain newline characters. If not using the `--case-sensitive` flag, the pattern must only contain characters whose lowercase representation preserves their length.
### Correctness
#### Typical test case
File [shakespeare.txt](https://github.com/rasmusmiikkulainen/detective/blob/main/shakespeare.txt) contains the Complete Works of William Shakespeare ebook. The user first consults the `--help` to understand how to use the program:
```
$ python main.py --help
usage: detective [-h] [-n] [-c] [-hl] [-on] pattern filename

Search a UTF-8 text file for a literal text pattern and print each matching line

positional arguments:
  pattern               literal text to search for (must not be empty)
  filename              path to the text file to search

options:
  -h, --help            show this help message and exit
  -n, --numbered        show line numbers for matching lines
  -c, --case-sensitive  match letter case exactly (case-insensitive by default)
  -hl, --highlight      highlight matches in each matching line
  -on, --only-nums      print only matching line numbers, without the matching text
```
The user then searches for various terms from the provided ebook while trying different kinds of output formatting options, like so:
```
$ python main.py "William Shakespeare" shakespeare.txt -c
The Complete Works of William Shakespeare
by William Shakespeare

$ python main.py -n -hl math shakespeare.txt
149214:  The mathematics and the metaphysics,
150158:  Cunning in music and the mathematics,
150201:  other languages, as the other in music and mathematics. His name is

$ python main.py woof shakespeare.txt -on
171286
```
When specifying `--highlight` or `-hl` the user should also see the matches highlighted with a gray background color.
#### Algorithms
##### Simplified Boyer-Moore string-search algorithm
This algorithm is used to search a file for the user-provided string pattern. The `search` function compares the pattern with sections of a line from right to left. It uses only the bad-character rule; it does not implement the good-suffix rule.

The Boyer-Moore algorithm can be significantly faster than naive substring search because it preprocesses the pattern, allowing it to skip multiple characters at a time after a mismatch instead of checking every possible starting position. Preprocessing means transforming data into another form before using that data to perform another operation. In the Boyer-Moore, the algorithm uses a character lookup table created from the pattern, which, in this implementation of the algorithm, is a dictionary. The dictionary has a value for each of pattern's unique characters, with their value being set to the index of that character's last occurrence in the pattern.

So, for example, if the pattern was "ABADX", the generated lookup table would look like this. Since "A" occurs at indices 0 and 2, the table stores its last index, 2:
```python
{"A": 2, "B": 1, "D": 3, "X": 4}
```
After creating this table, the search can start. The algorithm effectively puts the pattern and an equally long section of the text side-by-side and iterates starting from the last character of the pattern and moving towards the first. When the character in the text and the pattern don't match, the algorithm stops comparing and the text's mismatching character becomes the *bad character*. Next, the algorithm calculates how much it can shift the pattern forward.

The algorithm does this by consulting the generated lookup table, where it gets either the index of the last occurrence of the bad character in the pattern or -1, indicating the absence of that character in the pattern. In the first case, the algorithm shifts the pattern forward so that the last occurrence of the bad character in the pattern is lined up with the bad character in the text, or, if that would move the pattern backward, shifts the pattern forward by one. In the second case, the algorithm shifts the pattern forward until the next search no longer includes the bad character. Here is an example:
```
Text: ABAAXYABADX
Pattern: ABADX

1.
ABAAXYABADX
ABADX
   ↑

A is the bad character. Its last position in the pattern is 2, and the mismatch is at position 3, so the shift is 3 - 2 = 1.

2.
ABAAXYABADX
 ABADX
     ↑

Now X mismatches with Y at index 4. Y does not occur in the pattern, so treat its index as -1. The shift is 4 - (-1) = 5.

3.
ABAAXYABADX
      ABADX

Match found.
```
When a match is found, the algorithm records its starting index and shifts forward by one position, allowing overlapping matches to be found.
#### Lists
Lists in this project are used to:
- store starting indices of pattern matches
- collect merged start/end ranges for highlighting
#### Classes
A class is used to store each search result and provide string formatting options for it via a function.
