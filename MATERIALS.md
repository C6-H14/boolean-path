# 布尔路径下界审查包

审查命题为存在严格递增的 $j_i$，使得 $m(4j_i)\ge 2^{j_i-o(j_i)}$。建议先读 audit.pdf，再读 quarter.pdf。两篇均附支持数学公式的 Markdown 和 XeLaTeX 源码。原始 Markdown 可用支持美元符号数学公式的阅读器打开。编译 TeX 需 Noto Serif CJK SC、Noto Sans CJK SC、DejaVu Sans Mono 以及常用 LaTeX 宏包。

## 资料对应

- versions/boolean_quarter_proof.zip 是前两轮送审原件。保留原文的全部写法和已知问题，勘误见 audit.pdf。
- versions/reading.md 是第三轮送审原文。changes.diff 对照该版本与本次修订本，原始评语的行号指其各自送审版本。
- reports 中的九份纯文本为未经改写的原始评语，保留审阅时的记号。第一轮为 logic、layout、cpu。第二轮文件名以 joint 开头。第三轮文件名以 blind 开头。
- frozen 中的七个 Python 文件为原提交所附程序。tests 中六个新程序只复核指定接口。程序头部和审查报告写明了各自的假设与范围。
- 在解压后的根目录用 Python 3.10 以上运行 `python rerun.py`。只用标准库，请保留断言。verification.txt 是本次复跑日志，SHA256SUMS 列出各文件摘要。

## 独立复核建议

若要另行盲审，可只提供 quarter.pdf 与 frozen/packets.py，并先让审阅者自行写出从初态到停机所需的依赖关系。尤其检查每一项跨模块调用是否满足前一引理的全部前提。比较审查意见时应区分论证错误、可在原构造内补证的省略、需要新构件的缺口和真正的反例。此包不含整个参数族的门串生成器或形式化证明。
