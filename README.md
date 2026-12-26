# 同步布尔路径的四分之一下界

**钟启帆**

中国科学技术大学 · [zqfc6h14@mail.ustc.edu.cn](mailto:zqfc6h14@mail.ustc.edu.cn)

[论文 PDF](quarter.pdf) · [在线阅读](quarter.md) · [审查摘要](audit.pdf) · [验证日志](verification.txt)

**研究手稿，欢迎独立复核。** 本项目研究一条只有近邻交互的布尔路径能在最终稳定之前运行多久。手稿给出一个构造性下界。三轮内部审查由同一 AI 模型的不同会话完成，尚未经外部同行评审或形式化验证。

## 问题与主张

长度为 $N$ 的路径从全零出发，外侧两格恒为零。每格选择固定的二输入布尔函数，全部格子同步更新。

$$
a_i(t+1)=f_i(a_{i-1}(t),a_{i+1}(t)).
$$

只考虑最终到达并永久保持全一的门串 $F$。记首次到达时间为 $t(F)$，同长度的最大停时为 $m(N)$。手稿主张存在严格递增的正整数列 $j_i$ 和长度为 $4j_i$ 的门串 $F_i$，使得

$$
t(F_i)\ge 2^{j_i-o(j_i)},\qquad
\limsup_{N\to\infty}\frac{\log_2 m(N)}{N}\ge\frac14.
$$

这个结论只要求无穷子列。指数是否恰好为 $1/4$ 仍未解决。

## 怎样阅读证明

同一套指令反复执行加一、条件变换、清盘和探测。未溢出时，清盘指令不改变数据。首次溢出时，数据盘响应清盘指令，探测口随之少返回一位，触发控制器关闭反馈回路。证明的关键是让这些步骤在同一条从规定初态出发的自治轨道上发生。

| 章节 | 要核查的问题 |
| --- | --- |
| 第 1–2 节 | 如何从真值表和冷启动得到四拍递推？ |
| 第 3–5 节 | 如何保留足够多的计数位，并让清盘只在首次溢出时生效？ |
| 第 6–7 节 | 如何安排线路，排除额外的自动连边？ |
| 第 8–10 节 | 缺返如何传播，怎样让所有反馈回路最终停机？ |
| 第 11 节 | 各参数能否同时选定，空间开销是否允许所声称的指数？ |

## 复跑验证

使用 Python 3.10 或更高版本，在仓库根目录运行以下命令。仅使用标准库，请保留断言。

```bash
python rerun.py
```

全部通过时，末行输出 `ALL CHECKS PASSED`。[原始检查](frozen/)共七项，[新增检查](tests/)共六项。各脚本核查局部恒等式、缩小实例或指定接口。仓库没有完整参数族的门串生成器，测试通过也不能单独证明渐近下界。

## 文件与版本

| 内容 | 文件 |
| --- | --- |
| 修订论文 | [PDF](quarter.pdf) · [Markdown](quarter.md) · [XeLaTeX](quarter.tex) |
| 审查摘要及勘误 | [PDF](audit.pdf) · [Markdown](audit.md) · [XeLaTeX](audit.tex) |
| 九份原始意见 | [审查记录](reports/) · [轮次与版本说明](MATERIALS.md) |
| 历史版本 | [前两轮送审原件](versions/boolean_quarter_proof.zip) · [第三轮阅读本](versions/reading.md) · [修订差异](versions/changes.diff) |
| 复现材料 | [运行入口](rerun.py) · [参考输出](verification.txt) · [发布文件校验值](SHA256SUMS) |

编译论文和审查摘要需要 XeLaTeX、Noto Serif CJK SC、Noto Sans CJK SC 和 DejaVu Sans Mono。分别运行两次 `xelatex quarter.tex` 和 `xelatex audit.tex` 即可更新交叉引用。直接阅读 PDF 无需安装这些依赖。

如发现疑点，欢迎在 Issues 中附上对应版本、章节、具体推导或反例，以及它影响的后续结论。

## 致谢

感谢郑楚瑜向我提出这个问题，感谢陆子宸分享他在附加条件下得到的指数下界，启发了我对本问题的研究。

## 许可

论文及说明文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，程序采用 [Apache-2.0](LICENSE)。
