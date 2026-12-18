# 商机详情抽屉原型：候选供给方、引荐与撮合记录（WB-OPP-DRAWER /opportunities/:id）

本包为「商机详情抽屉 WB-OPP-DRAWER（/opportunities/:id）」的可点击原型：720px 宽抽屉、单文件静态 HTML（断网双击可用）。含基本信息 6 字段、候选供给方 4 家（每家带员工手动标注的匹配理由，可「引荐」或「排除」，排除须选原因）、撮合记录时间线 4 类节点、参与人（负责员工 + 可添加协作员工）、附件共 5 个区域；三种视角（负责员工 / 协作员工 / 非负责员工）各一份独立画板，只有负责员工可编辑，协作员工与非负责员工只读并提示「仅负责员工可编辑」；四个编辑动作（编辑基本信息 / 推进阶段 / 添加跟进记录 / 关闭商机）各有弹层或阶段变化等可见效果；5 种状态帧（暂无候选企业、撮合记录为空、保存失败、加载中、报错），另附三个独立状态画板（候选区/撮合记录区直接显示对应状态、保存失败帧默认展开）；只读权限态截图 docs/shots/viewer_other_readonly.png 与 AC2 录屏 docs/shots/ac2_exclude_reason_gate.gif 也在包内。本原型不展示任何自动匹配打分。

## 一条命令复跑

```
python tools/gen.py             # 重新生成 docs/ 下全部交付物
python tools/verify.py          # 逐条断言 AC（80 条），任何一条失败即非零退出
python -m pytest tests -q       # pytest 用例（断言渲染后的 HTML 与 engine 常量）
python tools/mutate.py          # 变异测试：改坏引擎 19 处，每处都必须让 verify 变红
python tools/build_docs.py      # 由实跑结果重生成 README / DATA_PROVENANCE / ACCEPTANCE
python tools/make_zip.py        # 打包 + SHA256SUMS
python tools/e2e.py [--shots]   # 可选：需本机 Edge/Chromium + playwright，点一遍交互并重出截图与录屏
```

## 环境依赖

- Python 3.11+（标准库即可跑 gen / verify / pytest / mutate / build_docs / pii_scan / make_zip）
- 无需浏览器、无需数据库；页面为纯静态 HTML
- 可选：python tools/e2e.py 需要 playwright 与 Microsoft Edge/Chromium（本机真点一遍交互并重出截图与录屏）；缺任一项会打印 UNAVAILABLE 并退出 0，不改动已随包的产出物

## 目录

| 路径 | 内容 |
| --- | --- |
| `pkg/engine.py` | 业务规则引擎 + 示例定义 + 情形编号 |
| `pkg/page.py` | 服务端渲染抽屉 HTML（五个区域 / 候选表 / 时间线 / 状态帧 / 交互弹层全部写进 DOM） |
| `pkg/render.py` | 交互说明与元素清单的 Markdown 渲染 |
| `docs/index.html` | 单文件可点击原型（5 区域 + 候选引荐/排除/编辑/跟进/关闭 + 5 状态帧 + 6 个弹层），零外链，断网双击可用 |
| `docs/viewer_owner.html / viewer_collab.html / viewer_other.html` | 三种视角独立画板（只读视角的按钮置灰由服务端直接渲染，不依赖 JS） |
| `docs/state_no_candidate.html / state_thread_empty.html / state_save_fail.html` | 三个独立状态画板（候选区/撮合记录区直接显示空态；保存失败帧默认展开） |
| `docs/shots/viewer_other_readonly.png` | 非负责员工只读态截图（PNG，真实浏览器无头渲染） |
| `docs/shots/ac2_exclude_reason_gate.gif` | AC2 录屏（GIF）：点排除 → 未选原因确认被拦 → 选原因确认成功 |
| `docs/INTERACTION.md` | 交互说明（5 区域、候选引荐/排除、四个编辑动作、权限矩阵、状态帧、独立画板、截图与录屏清单） |
| `docs/ELEMENTS.md` | 元素清单与字段说明 |
| `pkg/` | engine.py（规则常量）、page.py（服务端渲染 HTML）、render.py（Markdown 渲染）、checks.py（80 条断言） |
| `tests/test_drawer.py` | 28 条 pytest 用例（与 verify 互为独立路径） |
| `tools/` | gen / verify / mutate / build_docs / pii_scan / make_zip / e2e |
| `tools/verify.py` | AC 断言器（80 条，非零退出可接 CI） |
| `tools/mutate.py` | 变异测试（19 处） |
| `tools/pii_scan.py` | PII 扫描（手机 / 邮箱 / 身份证 / 银行卡） |
| `report/` | 本次双平台实跑日志快照（随 zip 交付，不列入 SHA256SUMS） |

## 口径说明

- 页面编号 WB-OPP-DRAWER，路径 /opportunities/:id，抽屉宽 720px，中保真线框。
- 五个区域名称与工单逐字一致：基本信息、候选供给方、撮合记录、参与人、附件。
- 基本信息 6 字段：商机标题、需求方企业与联系人、需求类型、需求描述、期望完成时间、来源。
- 来源三种取值：会员提交 / 员工登记 / 活动收集。
- 候选供给方最多 5 家，每家带员工手动标注的匹配理由；可引荐（确认后状态变「已引荐」并新增「引荐时间」记录）或排除（必须选原因）。
- 撮合记录时间线四类节点：引荐时间、双方反馈、约见安排、结果；另有「添加跟进记录」追加「双方反馈」。
- 参与人：负责员工 1 人 + 协作员工，可点「添加协作员工」新增。
- 权限：只有负责员工可编辑；协作员工与非负责员工只读——所有会改动商机的按钮（4 个编辑动作、引荐、排除、手动添加候选、添加协作员工、重试保存）置灰并带 disabled，同时显示「仅负责员工可编辑」。
- 四个编辑动作各有可见效果：编辑基本信息（弹层回写 6 字段）、推进阶段（阶段前进一级）、添加跟进记录（撮合记录追加节点）、关闭商机（确认后阶段变为已关闭）。
- 状态帧 5 种：暂无候选企业（提供手动添加候选）、撮合记录为空、保存失败（保留输入）、加载中、报错；另有三个独立状态画板直接显示对应状态。
- 不展示任何自动匹配打分。

## 复跑的两种模式

- 断言对象是渲染后的 HTML 文本与 engine 规则常量，不读数据层——预检只读 HTML，读数据层会出现「数据对、页面没渲染」的假绿
- 禁止类断言（不展示自动匹配打分）每条正则先自证能命中违规样例，再断言页面 0 命中
