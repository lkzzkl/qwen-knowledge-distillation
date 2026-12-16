# Qwen knowledge distillation · Qwen 知识蒸馏

We compare supervised fine-tuning (SFT) on stored teacher answers with on-policy distillation (OPD) on student-generated prefixes. Both adapt Qwen3-1.7B using Qwen3-4B-Instruct-2507 and 160 math problems. Four draws per prompt cover 500 math questions and 541 instruction-following prompts.

本实验对比使用教师答案的监督微调（SFT）和使用学生生成前缀的在线蒸馏（OPD）。教师为 Qwen3-4B-Instruct-2507，学生为 Qwen3-1.7B。两种方法使用同一组 160 道训练题，在 500 道数学题和 541 条指令上各采样四次。

|Model 模型|MATH-500 pass@1|MATH-500 pass@4|IFEval pass@1|IFEval pass@4|
|---|---:|---:|---:|---:|
|Original 原模型|71.45%|86.00%|69.59%|77.63%|
|SFT|74.75%|87.80%|68.07%|77.45%|
|OPD|76.45%|89.20%|68.07%|77.63%|
|Teacher 教师|87.50%|92.60%|83.36%|87.62%|

OPD leads SFT by 1.70 percentage points on math pass@1. At Level 5, SFT leads by 1.68 points. Both adapters lose 1.52 points on IFEval pass@1. Different objectives and update budgets limit causal interpretation.

数学单次通过率上，OPD 总体领先 SFT 1.70 个百分点，在最高难度却落后 1.68 个百分点。两种方法的指令遵循单次通过率均下降 1.52 个百分点。训练目标与更新次数均有差异，单次实验无法分离这些因素。

![Math accuracy by level · 数学分级表现](plots/math_by_level.png)

## Reproduce · 复现

Python 3.12 standard library suffices for offline analysis. The score files contain hashed prompts, draw indices, sampling settings and correctness labels. The two schema scripts document training and require separate model environments and external data.

离线分析只需 Python 3.12 标准库。评分记录包含提示词指纹、采样编号、采样设置和正误标签。两个 schema 脚本记录训练流程，重新训练需另备模型环境和训练数据。

~~~
python check_analysis.py
python analyze_results.py scores > recomputed.json
~~~

[All scores · 完整分数](scores/summary.csv) · [Paired analysis · 配对分析](analysis.json)
