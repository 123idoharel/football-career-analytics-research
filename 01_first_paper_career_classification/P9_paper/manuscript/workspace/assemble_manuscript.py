# -*- coding: utf-8 -*-
"""Regenerate FULL_MANUSCRIPT.md from the authoritative components in this directory.

Source of truth, all inside MANUSCRIPT_WORKSPACE:
    PRE_CH1.md                  front matter (title, authors, abstract, keywords)
    CH1_Introduction.md         .. CH7_Conclusions.md    the seven scientific chapters
    POST_CH7.md                 the nine back-matter sections
    APPENDIX.md                 standalone; deliberately NOT part of the manuscript

FULL_MANUSCRIPT.md is a derived file: never edit it by hand, edit a component and re-run

    python -I assemble_manuscript.py

The run is deterministic -- same inputs, identical bytes -- and reads nothing outside this
directory. Output is LF-only UTF-8 with components joined by one blank line.
"""
import hashlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

COMPONENTS = [
    'PRE_CH1.md',
    'CH1_Introduction.md',
    'CH2_Theoretical_Background.md',
    'CH3_Literature_Review.md',
    'CH4_Dataset_Construction.md',
    'CH5_Experimental_Design.md',
    'CH6_Results_and_Discussion.md',
    'CH7_Conclusions.md',
    'POST_CH7.md',
]
OUTPUT = 'FULL_MANUSCRIPT.md'


def read(name):
    with io.open(os.path.join(HERE, name), encoding='utf-8', newline='') as fh:
        text = fh.read()
    if '\r' in text:
        raise SystemExit('%s contains CR; components must be LF-only' % name)
    return text


def main():
    parts = []
    for name in COMPONENTS:
        text = read(name)
        parts.append(text.strip('\n'))
        print('  + %-32s %7d chars' % (name, len(text)))

    assembled = '\n\n'.join(parts) + '\n'
    with io.open(os.path.join(HERE, OUTPUT), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(assembled)

    data = assembled.encode('utf-8')
    print('\n  = %-32s %7d bytes' % (OUTPUT, len(data)))
    print('    sha256 %s' % hashlib.sha256(data).hexdigest())
    return 0


if __name__ == '__main__':
    sys.exit(main())
