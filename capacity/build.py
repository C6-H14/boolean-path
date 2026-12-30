from pathlib import Path
import re,subprocess
parts='one_gate ratios switch finite scalable reverse automatic prefixes entropy broadcast treedepth bounded sparse one_edge phases echo_mix mark tower deficit observable fanout degree2 flex recursive dense cover quantitative valve affine tradeoff gaps wide odd'.split()
t=r"""---
title: "布尔路径的停时与容量损失"
subtitle: "单门模拟、全长度下界与两入两出网络的紧界"
author: "钟启帆　中国科学技术大学　zqfc6h14@mail.ustc.edu.cn"
date: "2026 年 12 月 30 日 · 研究草稿 · 待独立审查"
geometry: margin=23mm
fontsize: 11pt
papersize: a4
colorlinks: true
linkcolor: teal
toc-title: "目录"
header-includes:
  - \setlength{\emergencystretch}{3em}
  - \renewcommand{\contentsname}{目录}
---
"""
t+='\n\\clearpage\n\n'+Path('guide.md').read_text()+'\n'
for j,p in enumerate(parts,1):
    src=Path(p+'.md').read_text()
    head,body=src.split('---\n')[1:3]
    title=re.search('title: "(.*?)"',head)[1]
    t+='\n\\clearpage\n\n# '+str(j)+'　'+title+'\n\n'+re.sub('^(#+) ',r'#\1 ',body,flags=re.M)+'\n'
t+='\n\n**致谢。** 感谢郑楚瑜向我提出这个问题，感谢陆子宸分享他在附加条件下得到的指数下界，启发了我对本问题的研究。\n'
Path('/tmp/book.md').write_text(t)
subprocess.run(['pandoc','/tmp/book.md','--toc','--toc-depth=1','--mathml','-s','-o','/tmp/book.html'],check=True)
subprocess.run(['pandoc','/tmp/book.md','--toc','--toc-depth=1','--pdf-engine=xelatex','-s','-t','latex','-o','/tmp/book.tex'],check=True)
p=Path('/tmp/book.tex')
p.write_text(p.read_text().replace(r'\usepackage{lmodern}',r'''\setmainfont{Noto Serif CJK SC}
\setmathfont{Latin Modern Math}
\XeTeXlinebreaklocale "zh"
\XeTeXlinebreakskip=0pt plus 1pt
\linespread{1.18}
'''))
