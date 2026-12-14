# Primary Math KB · 小学数学材料复用审计

给整理数学学习资料的教师和开发者。输入由使用者在本地准备的任务关系，检查母题、子题、跨页、共享条件和题图依赖，输出逐项复核清单。示例完全自编。工具本身不提供教材或考试题库。

## 本地运行

Python 3.10 或更高版本，无需安装第三方依赖。

```sh
python test_audit.py
python audit.py example.json
```

第二条命令会输出两个任务。第一页的母题仍待复核，第二页的子题依赖第一页的票价表，归入 C。可以用自己的输入文件替换示例路径。请把真实输入和运行结果放在仓库之外。

## 输入约定

顶层字段为 items、contexts 和可选的 reviews。每个任务的 id 唯一，root 指向其所属的母题。母题的 root 指向自身，parent 为空。子题的 parent 指向直接上级。page 是原书页码，image 是本地资产代号。contexts 是引用的情境代号列表。

调用方提供布尔值 image_ok、has_text、has_answer、has_tag、fallback、shared_image。顶层 contexts 把情境代号映射到调用方核验过的可用状态。公共模块不打开图像，不执行 OCR。调用方需要先检查文件并如实提供核验结果。

每个复核条目记录 decision、evidence 和 needs。A 还需要 prompt。只有已经复核答案并显式传入 answer_checked 为 true 的 A 项才能输出 text_ready。B 项还要提供 clean_single_image 为 true 才会输出 image_ready。其他结果均保持关闭。源材料须有合法使用权限。

|标记|本次抽取的使用边界|
|---|---|
|pending|未对照原件作判断|
|A|可用独立文字，题图是否适合另判|
|B|题目需图，核查是否与其他题共图及是否带解答|
|C|须带共同题干、情境或前置条件|
|D|需要重排，或仅作为讲解、示范保存|
|E|证据不足或结构异常，暂停抽取|

复核信号允许重叠。母题内部断链会阻止该组放行。答案字段存在不能证明数学正确，建议保留算式复算、原件对照和教师确认各自的记录。

## 贡献边界

审计示例仅接收自编的虚构材料。请阅读 SECURITY.md。
