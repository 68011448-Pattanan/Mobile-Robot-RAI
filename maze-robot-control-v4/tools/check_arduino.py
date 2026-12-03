"""Compile the completed/exported student sketch without flashing hardware."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('--cli', default='arduino-cli')
parser.add_argument('--path', default='LLRRLFRRLRLFL', help='Replay path to embed when compiling the export.')
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
source = (root/'firmware/workshop_robot/workshop_robot.ino').read_text(encoding='utf-8')
first = source.index('// BEGIN STUDENT EXERCISES')+len('// BEGIN STUDENT EXERCISES')
last = source.index('// END STUDENT EXERCISES')
answer = (root/'workshop/instructor/solution.cpp').read_text(encoding='utf-8')
source = source[:first]+'\n'+answer+source[last:]
if not (1 <= len(args.path) <= 100 and set(args.path) <= set('LFRB')):
    parser.error('Path must contain 1–100 L/F/R/B instructions.')
exported = source.replace('WORKSHOP_REPLAY[] = ""', f'WORKSHOP_REPLAY[] = "{args.path}"')
with tempfile.TemporaryDirectory(prefix='maze-v4-uno-') as directory:
    folder=Path(directory)/'workshop_robot'
    folder.mkdir()
    for label, sketch in [('Completed exercise', source), ('Exported replay path', exported)]:
        (folder/'workshop_robot.ino').write_text(sketch)
        print(label, flush=True)
        subprocess.run([args.cli,'compile','--fqbn','arduino:avr:uno','--build-path',str(Path(directory)/'build'),str(folder)],check=True)
