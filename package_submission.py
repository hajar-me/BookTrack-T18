"""Export reviewed tracked files and the final PowerPoint without Git internals."""
import subprocess
import zipfile
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
slides = Path('docs/D4_BookTrack.pptx')
if not slides.is_file() or not zipfile.is_zipfile(slides):
    raise SystemExit('Export your reviewed slides as docs/D4_BookTrack.pptx first.')
with zipfile.ZipFile(slides) as deck:
    if 'ppt/presentation.xml' not in deck.namelist():
        raise SystemExit('Invalid PowerPoint file.')
ids = input('Enter student IDs in approved order separated by spaces: ').split()
if len(ids) < 2 or not all(i.isascii() and i.isdigit() for i in ids) or len(set(ids)) != len(ids):
    raise SystemExit('Use distinct numeric student IDs.')
files = subprocess.check_output(['git', 'ls-files', '-z']).decode().strip('\0').split('\0')
out = Path('_'.join(ids)+'_T-18.zip')
skip = {'Publish_GitHub.bat','SUBMISSION.md','package_submission.py','DEFENSE.md','docs/D4_BookTrack.pdf'}
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(set(files + [slides.as_posix()]) - skip):
        if Path(f).name.startswith('.env') and Path(f).name != '.env.example':
            raise SystemExit('Remove tracked credentials before exporting.')
        z.write(f)
print('Created',out)
