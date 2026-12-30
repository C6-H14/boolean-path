# 布尔路径的停时与容量损失

**钟启帆** · 中国科学技术大学 · [zqfc6h14@mail.ustc.edu.cn](mailto:zqfc6h14@mail.ustc.edu.cn)

[三页简报](BooleanPaths-Brief.pdf) · [完整报告（104 页）](report.pdf) · [阅读导引](guide.md) · [独立复核问题](REVIEW.md)

**2026 年 12 月 30 日研究草稿，待独立复核。** 令 $m(N)$ 为长度 $N$ 的同步近邻布尔路径从全零启动、最终永久全一的最大首次停时。用 $D(N)=N/2-\log_2 m(N)$ 表示距离半指数上界还差多少位。

| 阅读入口 | 本稿提出的结论 | 依赖范围 |
| --- | --- | --- |
| [第 19 章](deficit.md) | $D(N)=\Omega(\log^*N)$，故 $m(N)/2^{N/2}\to0$ | 独立于半指数下界 |
| [第 25 章](dense.md) | $\lim_{N\to\infty}\log_2 m(N)/N=1/2$ | 依赖[早期半指数稿](../half/half.pdf)的局部引理和新拼合论证 |
| [第 27 章](quantitative.md) | $D(N)=O(N/\log N)$ | 另需核实布线和程序空间随精度变化的一致估计 |

三个结论需要分别复核。第 19 章与第 25 章可以同时成立，因为 $D(N)$ 可以趋于无穷，同时满足 $D(N)/N\to0$。允许改接输入的网络另有结论，不能直接用于严格路径。

## 材料与复算

以下保留研究包的阅读顺序和复算方法。base 中的六份文件与已发布的半指数材料一致。报告和简报在原排版上补入署名及致谢，重新编译源文件时页码可能变化。目录内 SHA256SUMS 覆盖本目录下除清单本身以外的发布文件。

2026-12-30，研究草稿。所有结论都应独立复核。没有认定文献首创性。不同结果的适用范围请分开看。

1. one_gate.md 给出单枚非仿射门的通用模拟。先检查式 (1) 冷启动和第 4 节装载，再检查第 5、6 节的诱导连边与空间开销，最后检查第 9 节负历史与切断。这里的指数常数很小，不主张单门达到半指数。
2. ratios.md、switch.md 对比同一机制在不同臂长和一处仿射门改动下的行为。finite.md 说明可复算的物理门串。
   scalable.md 给出显式指数常数和固定布线表，certificate.py 不依赖生成器独立检验有限图。reverse.md 研究单枚非仿射门乃至多门时从最后一次发射倒推的位置限制。
3. automatic.md 将量词改为给一台生成器，判别是否无穷多次达到指数门槛。prefixes.md 单独研究各长度是同一条无限字的截断时的限制。
4. entropy.md 面向所有路径，给出可加的区间损失。broadcast.md、treedepth.md 面向一般图，允许高扇入。三者各自独立于单门模拟。
   bounded.md、sparse.md、one_edge.md、phases.md 是一个连续系列，分别增加扇入限制、去掉全局广播、仅增加一条跨相位依赖、推广到任意固定层数。
5. 第 16–18、22–24 章研究允许改接输入的网络。先读 recursive.md，辅助阅读 degree2.md、tower.md、flex.md。recursive.py 中 graph(N,mix) 给出一张门表，每行是 1 起编号、标签、十进制真值表、第一输入编号、第二输入编号。编号 0 代表常零。若 N 太小则报错。
6. 第 19–21 章 deficit.md、observable.md、fanout.md 是普适上界。tradeoff.md 和 gaps.md 是第 30、31 章，分别讨论改线网络的最小非线性门预算和原路径的几何必要性。建议独立审查先从第 19 章开始。
7. 第 25 章 dense.md 和第 27 章 quantitative.md 在原路径上依赖此前的半指数稿件。base 文件夹仅供交叉检查旧稿接口，旧稿可能保留已经被替代的章节。以第 25 章列出的依赖为准。第 26 章 cover.md、第 32–33 章 wide.md、odd.md 提供独立的组合与代数引理。第 33 章的六位置计算可用 odd_check.py 检验，不是第 25、27 章的前提。
8. 第 28、29 章 valve.md、affine.md 给出端臂与装载的限制。第 2 章的四倍臂比上界在第 28 章加强。
9. 两幂臂、地址诱导细分、八轮编码、仿射源等沿用此前项目材料中的思想。第 1 章说明具体依赖。本稿没有审查文献优先权。

## 复算

在解压目录，用 Bash 和 Python 3.11 或更新版本运行。完整检查还需 g++ 支持 C++17，建议至少 1 GB 空闲内存。不要启用关闭断言的优化开关。

```sh
sha256sum -c SHA256SUMS
bash verify.sh
bash verify.sh full
```

完整检查包括重新布线并与存档逐字节比较。若 Python 随机算法的版本差异导致生成结果不同，可以单独复核已有物理门串。

```sh
g++ -std=c++17 -O3 direct_rle.cpp -o /tmp/check_path
/tmp/check_path < examples/four.rle
/tmp/check_path < examples/eight.rle
```

.dat 首行为数据位数、环长的二进对数、地址数、边数和四个反馈点地址。其后先列各地址及其两位负历史，再列所有有向边，每行一项。物理 RLE 是原门串，每行一个门码和连续次数。直接复算也会给出只翻转第三门的结果。logs 为本轮输出。程序只验证所列有限实例或局部恒等式。没有直接逐格逐拍模拟四万亿拍，没有做形式化认证。

logs/combined.txt 是完整复算的输出。后来加入的六位置检查单列于 logs/odd.txt。日志中的人工触发、人工关断、前缀和全程检验请见相应章节。所有一般结论仍需检查证明逻辑。

在解压根目录运行 python3 build.py，使用 Pandoc 生成 /tmp/book.md、/tmp/book.html 和 /tmp/book.tex。若安装了 XeLaTeX、Noto Serif CJK SC 和 Latin Modern Math，可在 /tmp 运行两遍 xelatex book.tex。report.pdf 为预先排版的版本，

独立审查入口见 REVIEW.md。bash raw_check.sh 可独立逐拍检查五张小图，输出见 logs/raw.txt。简报源文件为 brief.md，运行 python3 build_brief.py 可生成 /tmp/brief.tex。

## 致谢

感谢郑楚瑜向我提出这个问题，感谢陆子宸分享他在附加条件下得到的指数下界，启发了我对本问题的研究。

## 许可

论文及说明文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，程序采用 [Apache-2.0](../LICENSE)。
