# 元素清单与字段说明 · WB-OPP-DRAWER

抽屉宽 720px，页面编号 WB-OPP-DRAWER，路径 /opportunities/:id。

| 区块 | data-sec | 内容 |
| --- | --- | --- |
| 基本信息 | basic | 6 个字段 |
| 候选供给方 | supply | 最多 5 家，每家带匹配理由与引荐/排除 |
| 撮合记录 | thread | 4 类节点 + 添加跟进记录 |
| 参与人 | people | 负责员工 1 人 + 协作员工 1 人 + 添加协作员工入口 |
| 附件 | attach | 1 个需求说明文档 |

阶段序列：洽谈中 → 已匹配 → 已约见 → 已成交；终态：已关闭。

四个编辑动作（data-act）：edit=编辑基本信息 / advance=推进阶段 / followup=添加跟进记录 / close=关闭商机。

弹层：`#excludeModal` 排除、`#referModal` 引荐、`#editModal` 编辑基本信息、`#followModal` 添加跟进记录、`#closeModal` 关闭商机、`#collabModal` 添加协作员工。
