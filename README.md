# 同步布尔路径的半指数停时构造

**钟启帆** · 中国科学技术大学 · [zqfc6h14@mail.ustc.edu.cn](mailto:zqfc6h14@mail.ustc.edu.cn)

[合订 PDF](half/half.pdf) · [联合证明 R2](half/boolean_half_r2.md) · [构造与局部引理 R1](half/boolean_half_r1.md) · [XeLaTeX 源码](half/half.tex)

**研究手稿 R2，欢迎独立复核。** 本稿提出最大稳定时间的渐近指数等于 $1/2$ 的候选证明。两轮内部审查由同一 AI 模型在不同上下文中完成。主定理尚未完成形式化验证，稿件尚未经外部同行评审。

## 问题与结论

长度为 $N$ 的路径从全零出发，外侧两格恒为零。每个位置选择一个固定的二输入布尔函数，每拍同步更新

$$
a_i(t+1)=f_i(a_{i-1}(t),a_{i+1}(t)).
$$

只考虑最终到达并永久保持全一的门串 $F$。记首次到达时间为 $t(F)$，同长度的最大停时为 $m(N)$。本稿主张

$$
\alpha=\limsup_{N\to\infty}\frac{\log_2 m(N)}{N}=\frac12.
$$

隔拍观察时，奇、偶两组分别独立演化。每组最多有 $2^{\lceil N/2\rceil}$ 个状态，稳定轨道在该组到达目标前不能重复，因而得到指数上界。

下界的关键是让同一组固定门从规定初态自行启动、计数并最终关停。给定足够小的精度参数 $\epsilon>0$，先固定布线参数 $W$，再取充分大的二次幂 $M$。构造给出的长度和停时估计为

$$
N=W(2M-1)+\operatorname{poly}_W(\log M),\qquad
\log_2 t(F)\ge (1-O(\epsilon))W(M-2)-O_W(\log M).
$$

令精度参数趋于零并选取严格递增的长度子列，即得到目标下界。这个结论允许选取子列，并未给出每个长度的精确最大停时。

## 如何复核

1. 先读 [R2 第 1 节](half/boolean_half_r2.md) 的依赖表，再读第 2 至 7 节，检查两个辅助过程如何合成同一条自治轨道。
2. 按表回查 [R1 勘误稿](half/boolean_half_r1.md) 的局部引理和[早期布线稿](half/quarter_reference.md)第 6 节。R2 依赖这些引理。R1 的前九章和第十四章选取大阶元素的可选路线不在本次下界审查范围内。
3. 对照分组复核记录，分别检查[参数与时序](half/AC.md)、[数据臂与逐遍归纳](half/BD.md)、[启动与关停](half/EF.md)。

合订 PDF 依次收录 R2、R1、早期布线稿第 6 节和三份复核记录。Markdown 沿用内部审查包的文件名和章节号。此次仅发布纸面材料，文中提及的复算脚本和内部压缩包未随半指数稿发布。可在 half 目录用 XeLaTeX 编译 half.tex 至目录稳定，使用 DejaVu Sans Mono 和 Noto CJK 或 Fandol 字体。

如发现疑点，欢迎在 Issues 中注明稿件版本、章节、具体推导或反例及其影响。

## 早期工作

[四分之一下界导读](quarter-guide.md) · [早期论文](quarter.pdf) · [早期审查摘要](audit.pdf)

根目录原有的验证程序、日志及审查附件对应早期四分之一下界。SHA256SUMS 列出当前版本各文件的校验值。

## 致谢

感谢郑楚瑜向我提出这个问题，感谢陆子宸分享他在附加条件下得到的指数下界，启发了我对本问题的研究。

## 许可

论文及说明文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，程序采用 [Apache-2.0](LICENSE)。
