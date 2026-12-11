# 商机详情抽屉原型：候选供给方、引荐与撮合记录（WB-OPP-DRAWER /opportunities/:id）

本包为「商机详情抽屉 WB-OPP-DRAWER（/opportunities/:id）」的可点击原型：720px 宽抽屉、单文件静态 HTML（断网双击可用）。含基本信息 6 字段、候选供给方 4 家（每家带员工手动标注的匹配理由，可引荐或排除，排除须选原因）、撮合记录时间线 4 类节点、参与人、附件共 5 个区域；三种视角（负责员工/协作员工/非负责员工）各一份独立画板，非负责员工只读；5 种状态帧（暂无候选企业、撮合记录为空、保存失败、加载中、报错），其中「暂无候选」提供手动添加候选出口、「保存失败」保留已填输入。本原型不展示任何自动匹配打分。

## 一条命令复跑

```
python tools/gen.py             # 重新生成 docs/ 下全部交付物
python tools/verify.py          # 逐条断言 AC（52 条），任何一条失败即非零退出
python -m pytest tests -q       # 用例逐条比对 CSV 期望值
python tools/mutate.py          # 变异测试：改坏引擎 14 处，每处都必须让 verify 变红
python tools/build_docs.py      # 由实跑结果重生成 README / DATA_PROVENANCE / ACCEPTANCE
python tools/make_zip.py        # 打包 + SHA256SUMS
```

## 环境依赖

- Python 3.11+（标准库即可跑 gen / verify / pytest / mutate / inject）
- 无需浏览器、无需数据库；页面为纯静态 HTML

## 目录

| 路径 | 内容 |
| --- | --- |
| `pkg/engine.py` | 业务规则引擎 + 示例定义 + 情形编号 |
| `pkg/page.py` | 逐例 Markdown 渲染 |
| `docs/index.html` | 单文件可点击原型（5 区域 + 候选引荐/排除 + 5 状态帧），零外链，断网双击可用 |
| `docs/viewer_owner.html / viewer_collab.html / viewer_other.html` | 三种视角独立画板（非负责员工只读态可直接看，不依赖 JS） |
| `docs/state_no_candidate.html / state_thread_empty.html` | 两个数据态独立画板 |
| `docs/INTERACTION.md` | 交互说明（5 区域、候选规则、权限矩阵、状态帧、独立画板清单） |
| `docs/ELEMENTS.md` | 元素清单与字段说明 |
| `pkg/ pkg 与 tools/` | 渲染引擎与 8 个自检工具（gen/verify/pytest/mutate/inject/build_docs/pii_scan/make_zip） |
| `tools/verify.py` | AC 断言器（52 条，非零退出可接 CI） |
| `tools/mutate.py` | 变异测试（14 处） |
| `tools/pii_scan.py` | PII 扫描（手机 / 邮箱 / 身份证 / 银行卡） |
| `report/` | 本次双平台实跑日志（打包时快照，不参与校验和） |

## 口径说明

- 页面编号 WB-OPP-DRAWER，路径 /opportunities/:id，抽屉宽 720px，中保真线框。
- 五个区域名称与工单逐字一致：基本信息、候选供给方、撮合记录、参与人、附件。
- 基本信息 6 字段：商机标题、需求方企业与联系人、需求类型、需求描述、期望完成时间、来源。
- 来源三种取值：会员提交 / 员工登记 / 活动收集。
- 候选供给方最多 5 家，每家带员工手动标注的匹配理由；可引荐或排除，排除必须选原因。
- 撮合记录时间线四类节点：引荐时间、双方反馈、约见安排、结果。
- 权限：非负责员工只读，四个编辑动作置灰并显示「仅负责员工可编辑」。
- 状态帧 5 种：暂无候选企业（提供手动添加候选）、撮合记录为空、保存失败（保留输入）、加载中、报错。
- 不展示任何自动匹配打分。

## 复跑的两种模式

- 断言对象是渲染后的 HTML 文本与 engine 规则常量，不读数据层——预检只读 HTML，读数据层会出现「数据对、页面没渲染」的假绿
- 禁止类断言（不展示自动匹配打分）每条正则先自证能命中违规样例，再断言页面 0 命中
