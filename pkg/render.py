# -*- coding: utf-8 -*-
"""Markdown 交付物渲染：交互说明与元素清单。与 pkg/page.py 分开，
页面归页面、文档归文档，任一改坏只影响自己那部分产物。"""
import engine as E


def interaction_md():
    # INTERACTION.md
    L = []
    L.append("# 交互说明 · 商机详情抽屉 %s（%s）" % (E.PAGE_ID, E.PAGE_PATH))
    L.append("")
    L.append("单文件静态 HTML，零外链，断网双击 `docs/index.html` 即可用。")
    L.append("")
    L.append("## 一、五个区域")
    for i, (sid, lbl) in enumerate(E.SECTIONS, 1):
        L.append("%d. **%s**（`data-sec=%s`）" % (i, lbl, sid))
    L.append("")
    L.append("## 二、基本信息字段")
    for k, lbl in E.BASIC_FIELDS:
        L.append("- %s（`data-basic=%s`）" % (lbl, k))
    L.append("")
    L.append("来源取值三种：%s。" % " / ".join(E.SOURCE_LABELS))
    L.append("")
    L.append("## 三、候选供给方")
    L.append("- 最多 %d 家；当前样例 %d 家。" % (E.MAX_CANDIDATES, len(E.candidates())))
    L.append("- 每家带一个**员工手动标注**的匹配理由，理由取值：%s。" % " / ".join(E.MATCH_REASONS))
    L.append("- **引荐**：点候选行「引荐」→ 弹出引荐确认层（`#referModal`）→ 点「确认引荐」后，"
             "该候选状态变为「%s」，撮合记录新增一条「%s」节点（时间 %s，人 负责员工，内容「向该候选企业发起引荐」）。"
             % (E.REFER_DONE_STATUS, E.REFER_RECORD_KIND, E.REFER_RECORD_AT))
    L.append("- **排除**：点候选行「排除」→ 弹出排除确认层（`#excludeModal`），**必须选原因**"
             "（%s）；未选原因时「确认排除」只提示「%s」不放行，选了才把该候选状态改为「已排除（原因）」。"
             % (" / ".join(E.EXCLUDE_REASONS), E.EXCLUDE_HINT))
    L.append("- **手动添加候选**：暂无候选空态里的「%s」按钮，点击后候选表新增一行（超过 %d 家时提示已达上限）。"
             % (E.NO_CANDIDATE_ACTION, E.MAX_CANDIDATES))
    L.append("- 本原型不展示任何自动匹配打分。")
    L.append("")
    L.append("## 四、撮合记录时间线")
    L.append("四类节点按时间排序：%s。" % " → ".join(E.THREAD_KINDS))
    L.append("")
    L.append("- **添加跟进记录**：点「%s」→ 打开输入框（`#followModal`）→ 填内容后点「保存跟进记录」，"
             "撮合记录追加一条「%s」节点（时间 %s）；内容为空时提示「%s」。"
             % (E.EDIT_ACTIONS[2], E.FOLLOWUP_RECORD_KIND, E.FOLLOWUP_RECORD_AT, E.FOLLOWUP_EMPTY_HINT))
    L.append("")
    L.append("## 五、参与人")
    L.append("- 负责员工 1 人（`data-owner`）、协作员工若干（`data-collab`）。")
    L.append("- **添加协作员工**：点「%s」按钮 → 打开弹层（`#collabModal`）输入姓名 → 点「添加」后"
             "参与人列表新增一条「协作员工：姓名」；姓名为空时提示「%s」。"
             % (E.COLLAB_ADD_LABEL, E.COLLAB_EMPTY_HINT))
    L.append("")
    L.append("## 六、操作（四个编辑动作，各绑一个 data-act）")
    L.append("| 按钮 | data-act | 点击后的可见效果 |")
    L.append("| --- | --- | --- |")
    L.append("| 编辑基本信息 | edit | 打开编辑弹层（`#editModal`，6 个字段可改）→「保存」后页面 6 个字段回写 |")
    L.append("| 推进阶段 | advance | 阶段按 %s 前进一级（到末位不再推进） |" % " → ".join(E.STAGE_SEQ))
    L.append("| 添加跟进记录 | followup | 打开输入框（`#followModal`）→ 保存后撮合记录追加一条「%s」 |" % E.FOLLOWUP_RECORD_KIND)
    L.append("| 关闭商机 | close | 打开关闭确认（`#closeModal`）→ 确认后阶段变为「%s」 |" % E.STAGE_TERMINAL)
    L.append("")
    L.append("## 七、权限")
    L.append("| 视角 | 可编辑 |")
    L.append("| --- | --- |")
    for v in (E.VIEWER_OWNER, E.VIEWER_COLLAB, E.VIEWER_OTHER):
        L.append("| %s | %s |" % (E.VIEWER_LABELS[v], "是" if E.can_edit(v) else "否"))
    L.append("")
    L.append("**只有负责员工可编辑**；协作员工与非负责员工都是只读。这两个视角下，所有会改动商机的按钮"
             "（4 个编辑动作、引荐、排除、手动添加候选、添加协作员工、重试保存，均带 `data-mut=\"1\"`）"
             "全部置灰并带 `disabled` 属性，同时显示提示「%s」。" % E.READONLY_HINT)
    L.append("")
    L.append("## 八、状态帧与状态画板")
    for sid, lbl in E.STATE_FRAMES:
        L.append("- **%s**（`data-frame=%s`）" % (lbl, sid))
    L.append("")
    L.append("「暂无候选企业」帧里提供「%s」出口；「保存失败」帧保留已填写的两个字段并给出错误码 NET_TIMEOUT。"
             % E.NO_CANDIDATE_ACTION)
    L.append("")
    L.append("独立状态画板不依赖点状态胶囊：")
    L.append("- `docs/state_no_candidate.html`：候选区直接显示「暂无候选企业」空态与「%s」按钮（`data-empty=no_candidate`）" % E.NO_CANDIDATE_ACTION)
    L.append("- `docs/state_thread_empty.html`：撮合记录区直接显示「撮合记录为空」（`data-empty=thread_empty`）")
    L.append("- `docs/state_save_fail.html`：保存失败帧默认展开（保留两个输入、错误码 NET_TIMEOUT）")
    L.append("")
    L.append("## 九、独立画板文件")
    L.append("| 文件 | 内容 |")
    L.append("| --- | --- |")
    L.append("| `docs/index.html` | 主原型（负责员工视角） |")
    for v in (E.VIEWER_OWNER, E.VIEWER_COLLAB, E.VIEWER_OTHER):
        L.append("| `docs/viewer_%s.html` | %s视角（只读态可直接看） |" % (v, E.VIEWER_LABELS[v]))
    L.append("| `docs/state_no_candidate.html` | 暂无候选企业空态（候选区内直接显示） |")
    L.append("| `docs/state_thread_empty.html` | 撮合记录为空（撮合记录区内直接显示） |")
    L.append("| `docs/state_save_fail.html` | 保存失败（默认展开，保留输入） |")
    L.append("")
    L.append("## 十、截图与录屏")
    L.append("| 文件 | 内容 |")
    L.append("| --- | --- |")
    L.append("| `docs/shots/viewer_other_readonly.png` | 非负责员工只读态截图（真实浏览器无头渲染 `docs/viewer_other.html`） |")
    L.append("| `docs/shots/ac2_exclude_reason_gate.gif` | AC2 录屏：点「排除」→ 未选原因点确认被拦 → 选原因后确认成功 |")
    return "\n".join(L) + "\n"


def elements_md():
    # ELEMENTS.md（元素清单）
    M = []
    M.append("# 元素清单与字段说明 · %s" % E.PAGE_ID)
    M.append("")
    M.append("抽屉宽 %dpx，页面编号 %s，路径 %s。" % (E.DRAWER_WIDTH, E.PAGE_ID, E.PAGE_PATH))
    M.append("")
    M.append("| 区块 | data-sec | 内容 |")
    M.append("| --- | --- | --- |")
    M.append("| 基本信息 | basic | %d 个字段 |" % len(E.BASIC_FIELDS))
    M.append("| 候选供给方 | supply | 最多 %d 家，每家带匹配理由与引荐/排除 |" % E.MAX_CANDIDATES)
    M.append("| 撮合记录 | thread | %d 类节点 + 添加跟进记录 |" % len(E.THREAD_KINDS))
    M.append("| 参与人 | people | 负责员工 1 人 + 协作员工 %d 人 + 添加协作员工入口 |" % len(E.base_opportunity()["collabs"]))
    M.append("| 附件 | attach | %d 个需求说明文档 |" % len(E.attachments()))
    M.append("")
    M.append("阶段序列：%s；终态：%s。" % (" → ".join(E.STAGE_SEQ), E.STAGE_TERMINAL))
    M.append("")
    M.append("四个编辑动作（data-act）：%s。" % " / ".join(
        "%s=%s" % (k, l) for k, l in zip(E.EDIT_ACTION_KEYS, E.EDIT_ACTIONS)))
    M.append("")
    M.append("弹层：`#excludeModal` 排除、`#referModal` 引荐、`#editModal` 编辑基本信息、"
             "`#followModal` 添加跟进记录、`#closeModal` 关闭商机、`#collabModal` 添加协作员工。")
    return "\n".join(M) + "\n"
