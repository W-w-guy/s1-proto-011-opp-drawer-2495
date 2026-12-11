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
    L.append("- 每家可「引荐」或「排除」；排除**必须选原因**（%s），原因为空时确认按钮不放行。" % " / ".join(E.EXCLUDE_REASONS))
    L.append("- 本原型不展示任何自动匹配打分。")
    L.append("")
    L.append("## 四、撮合记录时间线")
    L.append("四类节点按时间排序：%s。" % " → ".join(E.THREAD_KINDS))
    L.append("")
    L.append("## 五、权限")
    L.append("| 视角 | 可编辑 |")
    L.append("| --- | --- |")
    for v in (E.VIEWER_OWNER, E.VIEWER_COLLAB, E.VIEWER_OTHER):
        L.append("| %s | %s |" % (E.VIEWER_LABELS[v], "是" if E.can_edit(v) else "否"))
    L.append("")
    L.append("非负责员工视角下四个编辑动作（%s）全部置灰并带 `disabled` 属性，"
             "同时显示提示「%s」。" % (" / ".join(E.EDIT_ACTIONS), E.READONLY_HINT))
    L.append("")
    L.append("## 六、状态帧")
    for sid, lbl in E.STATE_FRAMES:
        L.append("- **%s**（`data-frame=%s`）" % (lbl, sid))
    L.append("")
    L.append("「暂无候选企业」帧里提供「%s」出口；「保存失败」帧保留已填写的两个字段并给出错误码 NET_TIMEOUT。"
             % E.NO_CANDIDATE_ACTION)
    L.append("")
    L.append("## 七、独立画板文件")
    L.append("| 文件 | 内容 |")
    L.append("| --- | --- |")
    L.append("| `docs/index.html` | 主原型（负责员工视角） |")
    for v in (E.VIEWER_OWNER, E.VIEWER_COLLAB, E.VIEWER_OTHER):
        L.append("| `docs/viewer_%s.html` | %s视角（只读态可直接看） |" % (v, E.VIEWER_LABELS[v]))
    L.append("| `docs/state_no_candidate.html` | 暂无候选企业空态 |")
    L.append("| `docs/state_thread_empty.html` | 撮合记录为空 |")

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
    M.append("| 撮合记录 | thread | %d 类节点 |" % len(E.THREAD_KINDS))
    M.append("| 参与人 | people | 负责员工 1 人 + 协作员工 %d 人 |" % len(E.base_opportunity()["collabs"]))
    M.append("| 附件 | attach | %d 个需求说明文档 |" % len(E.attachments()))
    M.append("")
    M.append("阶段序列：%s；终态：%s。" % (" → ".join(E.STAGE_SEQ), E.STAGE_TERMINAL))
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
    M.append("| 撮合记录 | thread | %d 类节点 |" % len(E.THREAD_KINDS))
    M.append("| 参与人 | people | 负责员工 1 人 + 协作员工 %d 人 |" % len(E.base_opportunity()["collabs"]))
    M.append("| 附件 | attach | %d 个需求说明文档 |" % len(E.attachments()))
    M.append("")
    M.append("阶段序列：%s；终态：%s。" % (" → ".join(E.STAGE_SEQ), E.STAGE_TERMINAL))
    return "\n".join(M) + "\n"
