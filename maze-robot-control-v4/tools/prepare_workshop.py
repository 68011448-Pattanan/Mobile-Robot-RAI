"""Refresh the scaffold checksum after an instructor changes the USB sketch."""
import hashlib
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
source = (ROOT / 'firmware/workshop_robot/workshop_robot.ino').read_text(encoding='utf-8-sig')
begin = '// BEGIN STUDENT EXERCISES'
end = '// END STUDENT EXERCISES'
first = source.index(begin) + len(begin)
last = source.index(end)
scaffold = source[:first] + '\n' + source[last:]
scaffold, replacements = re.subn(r'const char WORKSHOP_REPLAY\[\] = "[LFRB]*";',
                                 'const char WORKSHOP_REPLAY[] = "";', scaffold)
if replacements != 1 or first >= last:
    raise ValueError('Invalid workshop scaffold.')
(ROOT / 'workshop/scaffold.sha256').write_text(hashlib.sha256(scaffold.encode()).hexdigest() + '\n', encoding='ascii')
