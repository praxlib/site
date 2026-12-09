"""Mint permanent ids for praxlib records.

An id is one letter for the kind of record, a hyphen, and six characters:
m-4k7q2x. The six characters come from a set with no look-alikes: no 0, 1, i,
l, o or u. An id says nothing about the record's name, because names change
and ids do not.

Every id ever given is written to the ledger, ids.txt, at the top of the
records repository. An id in the ledger is never given again, even when its
record has gone.

Usage: python -m praxlib.ids <records dir> <kind> [how many]
Kinds: method, problem, field, source, line
"""
import os
import re
import secrets
import sys

ALPHABET = '23456789abcdefghjkmnpqrstvwxyz'
LETTER = {'method': 'm', 'problem': 'p', 'field': 'f', 'source': 's', 'line': 'l'}
PATTERN = re.compile(r'^[mpfsl]-[' + ALPHABET + r']{6}$')
LEDGER = 'ids.txt'


def read_ledger(records):
    path = os.path.join(records, LEDGER)
    if not os.path.exists(path):
        return []
    with open(path, encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]


def mint(records, kind, count=1):
    """Give `count` new ids of one kind and add them to the ledger."""
    letter = LETTER[kind]
    given = read_ledger(records)
    # two ids never share their six characters, whatever their kinds
    taken = {i[2:] for i in given}
    new = []
    while len(new) < count:
        tail = ''.join(secrets.choice(ALPHABET) for _ in range(6))
        if tail not in taken:
            taken.add(tail)
            new.append(letter + '-' + tail)
    os.makedirs(records, exist_ok=True)
    with open(os.path.join(records, LEDGER), 'a', encoding='utf-8', newline='\n') as f:
        for i in new:
            f.write(i + '\n')
    return new


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[2] not in LETTER:
        sys.exit(__doc__)
    for i in mint(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1):
        print(i)
