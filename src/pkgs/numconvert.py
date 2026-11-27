# numconvert.py

ones_table = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
}

tens_table = {
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
}


def numconvert(text) -> int | None:
    split_text = text.split(" ")
    try:
        return int(split_text[0])
    except ValueError:
        need_arithmetic = len(split_text) == 2
        try:
            text_valid = (
                len(split_text) <= 2
                and all(w in ones_table or w in tens_table for w in split_text)
                and (not need_arithmetic or ones_table[split_text[-1]] <= 9)
            )
        except KeyError:
            return None
        int_text = 0

        if not text_valid:
            return None
        elif need_arithmetic and text_valid:
            try:
                int_text += tens_table[split_text[0]]
                int_text += ones_table[split_text[1]]
            except KeyError:
                return None
        elif not need_arithmetic and text_valid:
            try:
                int_text += ones_table[split_text[0]]
            except KeyError:
                int_text += tens_table[split_text[0]]
        else:
            return None

        return int_text


if __name__ == "__main__":
    print(numconvert("twenty three"))
