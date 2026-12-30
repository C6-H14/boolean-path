from pathlib import Path
import subprocess
subprocess.run(['pandoc','brief.md','--pdf-engine=xelatex','-s','-t','latex','-o','/tmp/brief.tex'],check=True)
p=Path('/tmp/brief.tex')
p.write_text(p.read_text().replace(r'\usepackage{lmodern}',r'''\setmainfont{Noto Serif CJK SC}
\setmathfont{Latin Modern Math}
\XeTeXlinebreaklocale "zh"
\XeTeXlinebreakskip=0pt plus 1pt
\linespread{1.20}
'''))
