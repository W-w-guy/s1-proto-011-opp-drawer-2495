# 交互说明 · 商机详情抽屉 WB-OPP-DRAWER（/opportunities/:id）

单文件静态 HTML，零外链，断网双击 `docs/index.html` 即可用。

## 一、五个区域
1. **基本信息**（`data-sec=basic`）
2. **候选供给方**（`data-sec=supply`）
3. **撮合记录**（`data-sec=thread`）
4. **参与人**（`data-sec=people`）
5. **附件**（`data-sec=attach`）

## 二、基本信息字段
- 商机标题（`data-basic=title`）
- 需求方企业与联系人（`data-basic=demander`）
- 需求类型（`data-basic=need_type`）
- 需求描述（`data-basic=need_desc`）
- 期望完成时间（`data-basic=due_date`）
- 来源（`data-basic=source`）

来源取值三种：会员提交 / 员工登记 / 活动收集。

## 三、候选供给方
- 最多 5 家；当前样例 4 家。
- 每家带一个**员工手动标注**的匹配理由，理由取值：同产业链上游 / 有同类合作案例 / 同园区邻近 / 需求互补 / 历史合作顺畅。
- **引荐**：点候选行「引荐」→ 弹出引荐确认层（`#referModal`）→ 点「确认引荐」后，该候选状态变为「已引荐」，撮合记录新增一条「引荐时间」节点（时间 2026-03-02 17:00，人 负责员工，内容「向该候选企业发起引荐」）。
- **排除**：点候选行「排除」→ 弹出排除确认层（`#excludeModal`），**必须选原因**（匹配度不足 / 对方已婉拒 / 地域不符 / 资质不符）；未选原因时「确认排除」只提示「请先选择排除原因」不放行，选了才把该候选状态改为「已排除（原因）」。
- **手动添加候选**：暂无候选空态里的「手动添加候选」按钮，点击后候选表新增一行（超过 5 家时提示已达上限）。
- 本原型不展示任何自动匹配打分。

## 四、撮合记录时间线
四类节点按时间排序：引荐时间 → 双方反馈 → 约见安排 → 结果。

- **添加跟进记录**：点「添加跟进记录」→ 打开输入框（`#followModal`）→ 填内容后点「保存跟进记录」，撮合记录追加一条「双方反馈」节点（时间 2026-03-02 17:30）；内容为空时提示「请填写跟进记录内容」。

## 五、参与人
- 负责员工 1 人（`data-owner`）、协作员工若干（`data-collab`）。
- **添加协作员工**：点「添加协作员工」按钮 → 打开弹层（`#collabModal`）输入姓名 → 点「添加」后参与人列表新增一条「协作员工：姓名」；姓名为空时提示「请填写协作员工姓名」。

## 六、操作（四个编辑动作，各绑一个 data-act）
| 按钮 | data-act | 点击后的可见效果 |
| --- | --- | --- |
| 编辑基本信息 | edit | 打开编辑弹层（`#editModal`，6 个字段可改）→「保存」后页面 6 个字段回写 |
| 推进阶段 | advance | 阶段按 洽谈中 → 已匹配 → 已约见 → 已成交 前进一级（到末位不再推进） |
| 添加跟进记录 | followup | 打开输入框（`#followModal`）→ 保存后撮合记录追加一条「双方反馈」 |
| 关闭商机 | close | 打开关闭确认（`#closeModal`）→ 确认后阶段变为「已关闭」 |

## 七、权限
| 视角 | 可编辑 |
| --- | --- |
| 负责员工 | 是 |
| 协作员工 | 否 |
| 非负责员工 | 否 |

**只有负责员工可编辑**；协作员工与非负责员工都是只读。这两个视角下，所有会改动商机的按钮（4 个编辑动作、引荐、排除、手动添加候选、添加协作员工、重试保存，均带 `data-mut="1"`）全部置灰并带 `disabled` 属性，同时显示提示「仅负责员工可编辑」。

## 八、状态帧与状态画板
- **暂无候选企业**（`data-frame=no_candidate`）
- **撮合记录为空**（`data-frame=thread_empty`）
- **保存失败**（`data-frame=save_fail`）
- **加载中**（`data-frame=loading`）
- **报错**（`data-frame=error`）

「暂无候选企业」帧里提供「手动添加候选」出口；「保存失败」帧保留已填写的两个字段并给出错误码 NET_TIMEOUT。

独立状态画板不依赖点状态胶囊：
- `docs/state_no_candidate.html`：候选区直接显示「暂无候选企业」空态与「手动添加候选」按钮（`data-empty=no_candidate`）
- `docs/state_thread_empty.html`：撮合记录区直接显示「撮合记录为空」（`data-empty=thread_empty`）
- `docs/state_save_fail.html`：保存失败帧默认展开（保留两个输入、错误码 NET_TIMEOUT）

## 九、独立画板文件
| 文件 | 内容 |
| --- | --- |
| `docs/index.html` | 主原型（负责员工视角） |
| `docs/viewer_owner.html` | 负责员工视角（只读态可直接看） |
| `docs/viewer_collab.html` | 协作员工视角（只读态可直接看） |
| `docs/viewer_other.html` | 非负责员工视角（只读态可直接看） |
| `docs/state_no_candidate.html` | 暂无候选企业空态（候选区内直接显示） |
| `docs/state_thread_empty.html` | 撮合记录为空（撮合记录区内直接显示） |
| `docs/state_save_fail.html` | 保存失败（默认展开，保留输入） |

## 十、截图与录屏
| 文件 | 内容 |
| --- | --- |
| `docs/shots/viewer_other_readonly.png` | 非负责员工只读态截图（真实浏览器无头渲染 `docs/viewer_other.html`） |
| `docs/shots/ac2_exclude_reason_gate.gif` | AC2 录屏：点「排除」→ 未选原因点确认被拦 → 选原因后确认成功 |
