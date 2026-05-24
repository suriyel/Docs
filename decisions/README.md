# decisions/

> 架构决策记录（ADR），按时间线编号。重构或质疑现状前，先看「为什么这么决定」。

- template.md                 ADR 模板（新建决策时复制）
- 0001-example-decision.md    示例 ADR（占位）
- NNNN-<short-title>.md       具体决策，编号递增（0002-、0003- ...）

## 约定
- 新决策：复制 template.md → 下一个编号 NNNN-<短标题>.md
- 被推翻：旧 ADR 置 status: superseded，superseded_by 指向新 ADR
- 与版本对应关系靠 git tag（见 ../VERSIONS.md）
