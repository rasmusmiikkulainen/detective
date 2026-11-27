# colorama is used to add colors to text printed to the terminal
# argparse is used to parse command-line arguments, including search and output options
# pathlib is used to parse file paths

from colorama import Back
import argparse
import pathlib


class SearchResult:
    # shared pattern length used to highlight matches in search results
    pattern_size = -1

    def __init__(self, line_num, line_content, occurences):
        """
        Args:
            line_num (int): line number of the line where the pattern occurs
            line_content (str): contents of the line of text where the pattern occurs
            occurences (list): starting indices of pattern matches in line_content
        """
        self.line_num = line_num
        self.line_content = line_content
        self.occurences = occurences

    def formatted_result(self, /, numbered, hilit, only_line_num):
        """
        Get a formatted version of the search result.
        Args:
            numbered (bool): whether the resulting string should have the line number
            hilit (bool): whether the pattern should be highlighted in the resulting string
            only_line_num (bool): whether the resulting string should only contain the line number
        Returns:
            string representation of object depending on args
        """
        num = ""
        text = self.line_content

        if numbered:
            num = f"{self.line_num}:  "

        if hilit and self.occurences:
            ranges = []
            for start in self.occurences:
                end = start + SearchResult.pattern_size
                if ranges and start <= ranges[-1][1]:
                    previous_start, previous_end = ranges[-1]
                    ranges[-1] = (previous_start, max(previous_end, end))
                else:
                    ranges.append((start, end))

            previous_end = 0
            text = ""
            for start, end in ranges:
                text += (
                    self.line_content[previous_end:start]
                    + Back.LIGHTBLACK_EX
                    + self.line_content[start:end]
                    + Back.RESET
                )

                previous_end = end

            text += self.line_content[previous_end:]

        if only_line_num:
            num = ""
            text = str(self.line_num)

        return num + text


def prep_badchar(string):
    """
    Get a character lookup table from a given string.
    Args:
        string (str): string to generate the table from
    Returns:
        dict mapping each character in string to its last index in string
    """
    # {} creates a dict, which is one of python's built-in data structures
    # a dict stores a data in key:value pairs, like this:
    # example_dict = {
    #   "hello": "world",
    #   True: 5,
    #   0: "test"
    # }
    # the values can then be accessed like this: example_dict["hello"] (returns "world")
    out = {}

    for i in range(len(string)):
        out[string[i]] = i

    return out


def search(txt, pat, /, case_sensitive):
    """
    Search for a pattern from a text using a simplified version of
    the Boyer-Moore algorithm implemented with only the bad character rule.
    Args:
        txt (str): text to search the pattern from
        pat (str): pattern to search for in txt
        case_sensitive (bool): whether matching respects letter case
    Returns:
        list of match starting indices, sorted in increasing order
    """
    if not case_sensitive:
        txt = txt.lower()
        pat = pat.lower()

    n = len(txt)
    m = len(pat)
    char_table = prep_badchar(pat)

    i = 0
    results = []

    while i + m <= n and (n, m) != (0, 0):
        match = True

        for c in zip(range(m - 1, -1, -1), range(i + m - 1, i - 1, -1)):
            # dict.get() is another way of accessing a dictionary value
            # the second argument (-1) is the default value,
            # which the function will return if the specified key (txt[c[1]])
            # does not have a value in the dict (char_table)
            rindex = char_table.get(txt[c[1]], -1)

            if pat[c[0]] != txt[c[1]]:
                match = False
                shift = max(1, c[0] - rindex)
                break

        if match:
            results.append(i)
            shift = 1

        i += shift

    return results


def get_parser():
    """
    Parse command-line arguments using argparse.
    Returns:
        argparse.ArgumentParser object with program-specific configurations
    """
    # the ArgumentParser object is where one defines command line arguments that the program uses
    parser = argparse.ArgumentParser(
        # prog and description customize the help and usage messages shown with -h or --help
        prog="detective",
        description=(
            "Search a UTF-8 text file for a literal text pattern and print each matching line"
        ),
    )

    # now I tell the parser what kind of arguments it should accept
    # first I define positional arguments, which don't have a prefix
    # instead, they are parsed based on their order (position)
    # here we define that out of the options which don't have a prefix,
    # the value for pattern is set before the filename

    # the message defined in the argument help is printed when the user uses
    # the --help or -h flag
    parser.add_argument(
        "pattern",
        help="literal text to search for (must not be empty)",
    )
    parser.add_argument(
        "filename",
        help="path to the text file to search",
    )

    # now let's define the regular arguments, which have a prefix and can be in any order
    # by default, arguments accept a string value to be passed into them, like so:
    # grep -f pattern.txt text.txt (here -f has value pattern.txt)
    # action="store_true" makes an argument a True/False switch,
    # where omitting it sets it to False and specifying it sets it to True
    # this means it does not take a string value, unlike grep in the example

    parser.add_argument(
        "-n",
        "--numbered",
        action="store_true",
        help="show line numbers for matching lines",
    )

    parser.add_argument(
        "-c",
        "--case-sensitive",
        action="store_true",
        help="match letter case exactly (case-insensitive by default)",
    )

    parser.add_argument(
        "-hl",
        "--highlight",
        action="store_true",
        help="highlight matches in each matching line",
    )

    parser.add_argument(
        "-on",
        "--only-nums",
        action="store_true",
        help="print only matching line numbers, without the matching text",
    )

    return parser


def main():
    parser = get_parser()
    # parser.parse_args() parses command-line arguments passed to the command
    args = parser.parse_args()

    if len(args.pattern) == 0:
        # parser.error() prints an error message and exits the program
        parser.error("pattern must not be empty")

    SearchResult.pattern_size = len(args.pattern)

    try:
        with open(pathlib.Path(args.filename), encoding="utf-8") as f:
            line_num = 0

            for line in f:
                line_num += 1
                hits = search(line, args.pattern, case_sensitive=args.case_sensitive)

                if hits:
                    print(
                        SearchResult(line_num, line.strip("\n"), hits).formatted_result(
                            numbered=args.numbered,
                            hilit=args.highlight,
                            only_line_num=args.only_nums,
                        )
                    )

    except Exception as e:
        parser.error(e)


main()
