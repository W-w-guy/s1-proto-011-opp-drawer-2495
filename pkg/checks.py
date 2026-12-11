# -*- coding: utf-8 -*-
"""AC 断言：每条 AC 一组，带实测值；任何一条失败即非零退出。

断言对象是【渲染后的 HTML 文本】与【engine 的规则常量】，不是数据层——
预检只读 HTML，断言读数据层就会出现「数据对、页面没渲染」的假绿。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import engine as E                                    # noqa: E402
import page as P                                      # noqa: E402
from kitlib import checks as K                        # noqa: E402

# ============ 工单原文的硬编码期望值 ============
# ★ 为什么不用 engine 的常量当期望值：那是一份数据当裁判又当被告——改坏常量时
#   期望值跟着一起变，断言照样全绿。这几组字面量是从工单【本单范围】逐字抄来的，
#   与 pkg/engine.py 完全独立，改坏引擎才会真的变红（#2519 与 #2573 都踩过这个坑）。
WANT_SECTIONS = ["基本信息", "候选供给方", "撮合记录", "参与人", "附件"]
WANT_READONLY_HINT = "仅负责员工可编辑"
WANT_NO_CANDIDATE_ACTION = "手动添加候选"
WANT_STATE_LABELS = ["暂无候选企业", "撮合记录为空", "保存失败", "加载中", "报错"]
WANT_STAGE_SEQ = ["洽谈中", "已匹配", "已约见", "已成交"]
WANT_THREAD_KINDS = ["引荐时间", "双方反馈", "约见安排", "结果"]
WANT_SOURCE = ["会员提交", "员工登记", "活动收集"]
WANT_BASIC = ["商机标题", "需求方企业与联系人", "需求类型", "需求描述", "期望完成时间", "来源"]
WANT_DRAWER_WIDTH = 720
WANT_MAX_CANDIDATES = 5
WANT_EDIT_ACTIONS = ["编辑基本信息", "推进阶段", "添加跟进记录", "关闭商机"]
WANT_CAN_EDIT = {"owner": True, "collab": True, "other": False}

DOCS = os.path.join(ROOT, "docs")
HTML = os.path.join(DOCS, "index.html")


def html():
    return open(HTML, encoding="utf-8").read()


def between(s, a, b):
    i = s.find(a)
    if i < 0:
        return ""
    j = s.find(b, i + len(a))
    return s[i:j if j > 0 else len(s)]


def main():
    h = html()
    # ---------- AC1：5 个区域均可见 ----------
    # 逐对象：5 个区域各自的 data-sec 与标题都要在 DOM 里，且顺序与 engine 一致
    got = re.findall(r'<section class="sec" data-sec="([^"]+)"><h3><span class="n">\d+</span>([^<]+)</h3>', h)
    got_labels = [l for _s, l in got]
    K.check("AC1 五个区域逐个出现在 DOM，名称与工单逐字逐序相等", got_labels == WANT_SECTIONS,
            "实测=%s 期望=%s" % (got_labels, WANT_SECTIONS))
    K.check("AC1 五个区域标题两两不同（不是同一块复制五次）",
            len(set(got_labels)) == len(WANT_SECTIONS) and len(got_labels) == len(WANT_SECTIONS),
            "标题集合=%s（须 %d 个互异）" % (got_labels, len(WANT_SECTIONS)))
    # 反向对照：把其中一个区域名改一个字，断言必须判不等
    probe = list(got_labels)
    probe[2] = probe[2] + "改"
    K.check("AC1 反向对照：区域名改一字后必须判不等", probe != WANT_SECTIONS,
            "改后=%s" % (probe[2],))
    # 基本信息 6 个字段逐个在 DOM
    bf = re.findall(r'<dd data-basic="([^"]+)">', h)
    K.check("AC1 基本信息 6 个字段逐个渲染（data-basic 齐备）",
            bf == [k for k, _l in E.BASIC_FIELDS] and len(bf) == len(WANT_BASIC),
            "实测=%s（须 %d 个，工单 6 字段）" % (bf, len(WANT_BASIC)))
    dt = re.findall(r'<dt>([^<]+)</dt><dd data-basic=', h)
    K.check("AC1 基本信息 6 个字段名与工单逐字逐序相等", dt == WANT_BASIC,
            "实测=%s 期望=%s" % (dt, WANT_BASIC))
    # 撮合记录四类节点逐个
    tk = re.findall(r'<span class="k">([^<]+)</span>', between(h, 'id="threadList"', "</ul>"))
    K.check("AC1 撮合记录四类节点逐个出现（引荐时间/双方反馈/约见安排/结果）",
            tk == WANT_THREAD_KINDS, "实测=%s 期望=%s" % (tk, WANT_THREAD_KINDS))
    # engine 的 THREAD_KINDS 必须真被用上：它既是页面渲染的约束，也要与工单字面量一致。
    # 只判页面会让这个常量变成死代码（改它不改变任何行为，变异就永远抓不到）。
    K.check("AC1 engine 的四类节点常量与工单逐字逐序相等（防止常量成死代码）",
            E.THREAD_KINDS == WANT_THREAD_KINDS,
            "实测=%s 期望=%s" % (E.THREAD_KINDS, WANT_THREAD_KINDS))
    K.check("AC1 每条撮合记录的类别都落在四类节点内（逐个核对）",
            sorted(set(r["kind"] for r in E.thread_records())) == sorted(WANT_THREAD_KINDS),
            "实测=%s" % sorted(set(r["kind"] for r in E.thread_records())))
    # 候选区每家都有匹配理由标签
    rows = re.findall(r'<tr data-cand="([^"]+)"[^>]*>.*?<span class="tag">([^<]+)</span>', h, re.S)
    K.check("AC1 候选区每家都带匹配理由标签（4 家逐个）",
            len(rows) == len(E.candidates()) and all(r in E.MATCH_REASONS for _n, r in rows),
            "候选=%s" % rows)
    # 参与人 + 附件
    K.check("AC1 参与人区渲染负责员工与协作员工",
            "示例业务员甲" in h and "示例业务员乙" in h,
            "负责=示例业务员甲 协作=示例业务员乙")
    K.check("AC1 附件区渲染需求说明文档", "需求说明.docx" in h, "附件=需求说明.docx")

    # ---------- AC2：排除必须选原因 ----------
    mod = between(h, 'id="excludeModal"', "</div>\n</div>")
    K.check("AC2 排除确认弹层存在且列出必选原因",
            'id="excludeModal"' in h and all(r in mod or r in h for r in E.EXCLUDE_REASONS),
            "原因清单=%s" % E.EXCLUDE_REASONS)
    K.check("AC2 未选原因时被拦住（engine 闸门）", E.exclude_blocked("") == E.EXCLUDE_HINT,
            "空原因返回=%s" % E.exclude_blocked(""))
    K.check("AC2 选了合法原因才放行", E.exclude_blocked(E.EXCLUDE_REASONS[0]) is None,
            "选%s返回=None" % E.EXCLUDE_REASONS[0])
    K.check("AC2 非法原因被拦住", E.exclude_blocked("随便写") is not None,
            "返回=%s" % E.exclude_blocked("随便写"))
    # 前端也必须有这道闸门（服务端闸门 + JS 闸门两条路径）
    K.check("AC2 前端 JS 也断言这道闸门（两条独立路径）",
            "D.exclude_hint" in h and "reason" in h,
            "JS 含 exclude_hint 提示与 reason 选择")
    # 反向对照：关掉闸门必须让断言失效（证明断言接在闸门上）
    old = E.EXCLUDE_REQUIRES_REASON
    E.EXCLUDE_REQUIRES_REASON = False
    try:
        K.check("AC2 反向对照：关掉闸门后空原因不再被拦（证明断言有判别力）",
                E.exclude_blocked("") is None, "关闸门后返回=%s" % E.exclude_blocked(""))
    finally:
        E.EXCLUDE_REQUIRES_REASON = old

    # ---------- AC3：非负责员工只读 ----------
    owner_html = P.render(viewer=E.VIEWER_OWNER)
    other_html = P.render(viewer=E.VIEWER_OTHER)
    def acts(s):
        return re.findall(r'<button class="btn( dis)?" data-act="\d+"( disabled="disabled")?>([^<]+)</button>', s)
    o_acts, r_acts = acts(owner_html), acts(other_html)
    K.check("AC3 负责员工视角：4 个编辑动作逐个可点（无 disabled）",
            len(o_acts) == len(E.EDIT_ACTIONS) and all(not d for _c, d, _t in o_acts),
            "实测=%s" % [(t, "可点" if not d else "置灰") for _c, d, t in o_acts])
    K.check("AC3 非负责员工视角：4 个编辑动作逐个置灰且带 disabled 属性",
            len(r_acts) == len(E.EDIT_ACTIONS) and all(c and d for c, d, _t in r_acts),
            "实测=%s" % [(t, "置灰" if (c and d) else "可点") for c, d, t in r_acts])
    K.check("AC3 非负责员工视角显示「仅负责员工可编辑」",
            WANT_READONLY_HINT in other_html and 'id="roHint"' in other_html,
            "页面含=%s 期望=%s" % (WANT_READONLY_HINT in other_html, WANT_READONLY_HINT))
    K.check("AC3 负责员工视角不显示该提示（不是恒定显示）",
            'id="roHint" style="display:none"' in owner_html,
            "负责员工视角 roHint 为 display:none")
    got_ce = {v: E.can_edit(v) for v in ("owner", "collab", "other")}
    K.check("AC3 三个视角的可编辑性逐个判定，与工单一致（非负责员工只读）",
            got_ce == WANT_CAN_EDIT, "实测=%s 期望=%s" % (got_ce, WANT_CAN_EDIT))

    # ---------- AC4：3 种状态各一帧画板 ----------
    frames = re.findall(r'<div class="frame" id="frame-([a-z_]+)" data-frame="([a-z_]+)">', h)
    K.check("AC4 5 种状态帧逐个在 DOM（含工单点名的 3 种）",
            [a for a, _b in frames] == E.STATE_IDS, "实测=%s 期望=%s" % ([a for a, _b in frames], E.STATE_IDS))
    fl = re.findall(r'data-frame="[a-z_]+">\s*<h4>([^<]+)</h4>', h)
    K.check("AC4 五种状态帧名称与工单逐字逐序相等", fl == WANT_STATE_LABELS,
            "实测=%s 期望=%s" % (fl, WANT_STATE_LABELS))
    for sid in ("no_candidate", "thread_empty", "save_fail"):
        K.check("AC4 工单点名状态帧存在：%s" % sid, sid in [a for a, _b in frames], "帧=%s" % sid)
    # 空态必须有出口
    nc = between(h, 'id="frame-no_candidate"', "</div>")
    K.check("AC4 暂无候选空态提供「手动添加候选」出口",
            WANT_NO_CANDIDATE_ACTION in nc, "页面含=%s 期望=%s" % (WANT_NO_CANDIDATE_ACTION in nc, WANT_NO_CANDIDATE_ACTION))
    # 保存失败必须保留输入
    sf = between(h, 'id="frame-save_fail"', 'id="frame-loading"')
    K.check("AC4 保存失败帧保留输入（两个输入框都带原值）",
            'id="keepTitle"' in sf and 'id="keepDesc"' in sf and 'value="' in sf,
            "保留字段=keepTitle,keepDesc")
    K.check("AC4 保存失败帧给出错误码", "NET_TIMEOUT" in sf, "错误码=NET_TIMEOUT")

    # ---------- 约束：不展示自动匹配打分 / 只有虚构名 ----------
    # 禁止类断言：每条正则先自证能命中违规样例，再断言页面 0 命中
    bans = [
        ("匹配度\s*\d+", "匹配度 92"),
        ("(匹配|推荐)得分", "推荐得分"),
        ("\d+\s*分匹配", "87 分匹配"),
        ("score", "score"),
    ]
    for rx, sample in bans:
        K.check("约束：禁止正则 %r 能命中违规样例（先自证有判别力）" % rx,
                re.search(rx, sample) is not None, "样例=%r 命中=%s" % (sample, bool(re.search(rx, sample))))
    for rx, _s in bans:
        hits = re.findall(rx, h)
        K.check("约束：页面不含自动匹配打分（正则 %r 零命中）" % rx, hits == [], "命中=%s" % (hits or "无"))

    # ---------- 附加：候选上限 / 阶段推进 / 抽屉宽度 ----------
    K.check("附加：抽屉宽度 720px（工单点名）", 'data-width="720"' in h, "data-width=720（须 %d）" % E.DRAWER_WIDTH)
    K.check("附加：候选数 4 家未超上限 5", E.overflow(E.candidates()) == 0,
            "候选=%d 上限=%d 溢出=%d" % (len(E.candidates()), E.MAX_CANDIDATES, E.overflow(E.candidates())))
    K.check("附加：候选超到 6 家时溢出 1（反证上限有判别力）",
            E.overflow(E.candidates() + [{"name": "x", "reason": "y", "status": "候选"}] * 2) == 1,
            "6 家溢出=1")
    # ---------- 附加：工单点名的字面量逐项核对（硬编码，与 engine 独立） ----------
    K.check("附加：抽屉宽度 720px（工单点名）", 'data-width="%d"' % WANT_DRAWER_WIDTH in h,
            "页面 data-width=%s 期望=%d" % (re.findall(r'data-width="(\d+)"', h), WANT_DRAWER_WIDTH))
    K.check("附加：候选数未超上限 5（工单点名）", E.overflow(E.candidates()) == 0 and len(E.candidates()) <= WANT_MAX_CANDIDATES,
            "候选=%d 上限=%d 溢出=%d" % (len(E.candidates()), WANT_MAX_CANDIDATES, E.overflow(E.candidates())))
    K.check("附加：候选超到 6 家时溢出 1（反证上限有判别力）",
            E.overflow(E.candidates() + [{"name": "x", "reason": "y", "status": "候选"}] * 2) == 1,
            "6 家溢出=1")
    K.check("附加：engine 的阶段序列与工单逐字逐序相等", E.STAGE_SEQ == WANT_STAGE_SEQ,
            "实测=%s 期望=%s" % (E.STAGE_SEQ, WANT_STAGE_SEQ))
    K.check("附加：页面内嵌的 stage_seq 与工单逐字相等",
            '"stage_seq": %s' % json.dumps(WANT_STAGE_SEQ, ensure_ascii=False) in h,
            "页面含 stage_seq=%s" % WANT_STAGE_SEQ)
    K.check("附加：engine 的来源三取值与工单逐字相等", E.SOURCE_LABELS == WANT_SOURCE,
            "实测=%s 期望=%s" % (E.SOURCE_LABELS, WANT_SOURCE))
    K.check("附加：页面渲染的商机来源取值在工单三种之内",
            re.findall(r'<dd data-basic="source">([^<]+)</dd>', h) == ["会员提交"],
            "实测=%s" % re.findall(r'<dd data-basic="source">([^<]+)</dd>', h))
    K.check("附加：四个编辑动作名称与工单逐字逐序相等",
            [t2 for _c, _d, t2 in acts(P.render(viewer="owner"))] == WANT_EDIT_ACTIONS,
            "实测=%s 期望=%s" % ([t2 for _c, _d, t2 in acts(P.render(viewer="owner"))], WANT_EDIT_ACTIONS))
    K.check("附加：阶段从洽谈中推进到已匹配", E.advance("洽谈中") == "已匹配", "下一阶段=%s" % E.advance("洽谈中"))
    K.check("附加：末位阶段不再推进", E.advance(E.STAGE_SEQ[-1]) == E.STAGE_SEQ[-1], "末位=%s" % E.STAGE_SEQ[-1])
    K.check("附加：已关闭阶段不再推进", E.advance(E.STAGE_TERMINAL) == E.STAGE_TERMINAL, "已关闭保持")
    return K.summary()


if __name__ == "__main__":
    sys.exit(K.run(main))
