# -*- coding: utf-8 -*-
"""pytest 用例：与 tools/verify.py 互为独立路径（这里用 pytest 断言，verify 用 kitlib.checks）。"""
import os
import re
import struct
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "pkg"))
import engine as E    # noqa: E402
import page as P      # noqa: E402

HTML = os.path.join(ROOT, "docs", "index.html")


def h():
    return open(HTML, encoding="utf-8").read()


def _noscript(s):
    return re.sub(r"<script\b.*?</script>", "", s, flags=re.S)


def _btns(s):
    return [(m.group(1), m.group(2))
            for m in re.finditer(r"<button([^>]*)>([^<]*)</button>", _noscript(s))]


def _edit_acts(s):
    out = []
    for a, t in _btns(s):
        m = re.search(r'data-act="([a-z]+)"', a)
        if m:
            cls = re.search(r'class="([^"]*)"', a)
            cls = cls.group(1).split() if cls else []
            out.append((m.group(1), t.strip(), "disabled" in a, "dis" in cls))
    return out


def _mut_btns(s):
    out = []
    for a, t in _btns(s):
        if 'data-mut="1"' in a:
            cls = re.search(r'class="([^"]*)"', a)
            cls = cls.group(1).split() if cls else []
            out.append((t.strip(), "disabled" in a, "dis" in cls))
    return out


def test_five_sections_rendered():
    got = re.findall(r'data-sec="([a-z_]+)"><h3><span class="n">\d+</span>([^<]+)</h3>', h())
    assert [l for _s, l in got] == ["基本信息", "候选供给方", "撮合记录", "参与人", "附件"]


def test_basic_fields_rendered():
    assert re.findall(r'<dt>([^<]+)</dt><dd data-basic=', h()) == [
        "商机标题", "需求方企业与联系人", "需求类型", "需求描述", "期望完成时间", "来源"]


def test_thread_nodes_rendered():
    seg = h().split('id="threadList"')[1].split("</ul>")[0]
    assert re.findall(r'<span class="k">([^<]+)</span>', seg) == E.THREAD_KINDS


def test_candidates_have_reason_tag():
    rows = re.findall(r'<tr data-cand="([^"]+)"[^>]*>.*?<span class="tag">([^<]+)</span>', h(), re.S)
    assert len(rows) == len(E.candidates())
    assert all(r in E.MATCH_REASONS for _n, r in rows)


@pytest.mark.parametrize("viewer,editable", [("owner", True), ("collab", False), ("other", False)])
def test_viewer_can_edit(viewer, editable):
    """工单：权限为「非负责员工只读」+「仅负责员工可编辑」——只有负责员工可编辑，
    协作员工不是负责员工，所以也是只读。"""
    assert E.can_edit(viewer) is editable


def test_edit_actions_unique_and_keys():
    """页面上的编辑类按钮恰好 4 个，data-act 逐位是 edit/advance/followup/close。

    返工点 2：旧版 header 里额外渲染了一个 data-act="close" 的「关闭商机」（重复），
    而老测试正则只匹配 data-act="数字" 所以没测到。现在用通用解析覆盖页面全部按钮。
    """
    acts = _edit_acts(P.render(viewer="owner"))
    assert [(k, t) for k, t, _d, _c in acts] == list(zip(
        E.EDIT_ACTION_KEYS, ["编辑基本信息", "推进阶段", "添加跟进记录", "关闭商机"]))
    assert len(acts) == 4
    assert _noscript(h()).count('data-act=') == 4


def test_other_viewer_buttons_disabled():
    s = P.render(viewer="other")
    acts = _edit_acts(s)
    assert len(acts) == 4
    assert all(d and c for _k, _t, d, c in acts), acts


def test_collab_viewer_buttons_disabled():
    s = P.render(viewer="collab")
    acts = _edit_acts(s)
    assert len(acts) == 4
    assert all(d and c for _k, _t, d, c in acts), acts


def test_all_mutating_buttons_disabled_in_readonly():
    """返工点 3：只读视角下所有会改动商机的按钮都置灰
    （4 个编辑动作、引荐、排除、手动添加候选、添加协作员工、重试保存）。"""
    owner = _mut_btns(P.render(viewer="owner"))
    other = _mut_btns(P.render(viewer="other"))
    collab = _mut_btns(P.render(viewer="collab"))
    assert len(owner) >= 10
    assert all(not d and not c for _t, d, c in owner)
    assert len(other) == len(owner) and all(d and c for _t, d, c in other)
    assert len(collab) == len(owner) and all(d and c for _t, d, c in collab)
    labels = [t for t, _d, _c in other]
    assert "引荐" in labels and "排除" in labels and "手动添加候选" in labels
    assert "添加协作员工" in labels and "重试保存" in labels


def test_readonly_hint_only_for_other():
    assert "仅负责员工可编辑" in P.render(viewer="other")
    assert "仅负责员工可编辑" in P.render(viewer="collab")
    assert 'id="roHint" style="display:none"' in P.render(viewer="owner")


def test_viewer_switch_js_toggles_all_mut_buttons():
    s = h()
    assert "[data-mut]" in s and "applyViewer" in s and "D.can_edit" in s


def test_exclude_requires_reason():
    assert E.exclude_blocked("") == "请先选择排除原因"
    assert E.exclude_blocked("匹配度不足") is None
    assert E.exclude_blocked("随便写") is not None


def test_exclude_gate_can_be_disabled():
    """反证：关掉闸门后空原因不再被拦 —— 证明上一条真的接在闸门上。"""
    old = E.EXCLUDE_REQUIRES_REASON
    E.EXCLUDE_REQUIRES_REASON = False
    try:
        assert E.exclude_blocked("") is None
    finally:
        E.EXCLUDE_REQUIRES_REASON = old


def test_all_state_frames_rendered():
    got = re.findall(r'<div class="frame" id="frame-([a-z_]+)" data-frame="[a-z_]+">', h())
    assert got == E.STATE_IDS


def test_no_candidate_frame_has_action():
    seg = h().split('id="frame-no_candidate"')[1].split("</div>")[0]
    assert "手动添加候选" in seg


def test_save_fail_keeps_input():
    seg = h().split('id="frame-save_fail"')[1].split('id="frame-loading"')[0]
    assert 'id="keepTitle"' in seg and 'id="keepDesc"' in seg and "NET_TIMEOUT" in seg


def test_state_boards_show_state_by_default():
    """返工点 8：两个独立状态画板不点状态胶囊也要能看到对应状态。"""
    nc = open(os.path.join(ROOT, "docs", "state_no_candidate.html"), encoding="utf-8").read()
    sup = nc.split('data-sec="supply"')[1].split("</section>")[0]
    assert 'data-empty="no_candidate"' in sup and "暂无候选企业" in sup and "手动添加候选" in sup
    te = open(os.path.join(ROOT, "docs", "state_thread_empty.html"), encoding="utf-8").read()
    thr = te.split('data-sec="thread"')[1].split("</section>")[0]
    assert 'data-empty="thread_empty"' in thr and "撮合记录为空" in thr
    sf = open(os.path.join(ROOT, "docs", "state_save_fail.html"), encoding="utf-8").read()
    assert '<div class="frame on" id="frame-save_fail"' in sf
    assert 'id="keepTitle"' in sf and 'id="keepDesc"' in sf


def test_refer_interaction_wired():
    """返工点 5：引荐按钮必须有处理：确认后候选状态变「已引荐」+ 撮合记录新增「引荐时间」。"""
    s = h()
    assert s.count('data-refer="') >= 4
    assert 'id="referModal"' in s and 'id="referConfirm"' in s
    assert "refer_status" in s and "refer_record_kind" in s
    assert E.REFER_DONE_STATUS == "已引荐" and E.REFER_RECORD_KIND == "引荐时间"


def test_add_collab_interaction_wired():
    """返工点 6：参与人区有「添加协作员工」入口与弹层。"""
    s = h()
    assert "添加协作员工" in s and 'id="addCollab"' in s
    assert 'id="collabModal"' in s and 'id="collabName"' in s and 'id="collabConfirm"' in s


def test_four_operations_have_handlers_and_modals():
    """返工点 7：四个操作各绑处理且各有可见效果（弹层 / 阶段变化）。"""
    s = h()
    for k in E.EDIT_ACTION_KEYS:
        assert ('data-act="%s"' % k) in s
        assert ('[data-act="%s"]' % k) in s
    assert 'id="editModal"' in s and len(re.findall(r'data-edit="[a-z_]+"', s)) == 6
    assert 'id="followModal"' in s and 'id="followText"' in s
    assert 'id="closeModal"' in s and 'id="closeConfirm"' in s
    assert 'id="editConfirm"' in s and 'id="followConfirm"' in s


def test_stage_advance():
    assert E.advance("洽谈中") == "已匹配"
    assert E.advance("已成交") == "已成交"
    assert E.advance("已关闭") == "已关闭"


def test_candidate_overflow():
    assert E.overflow(E.candidates()) == 0
    assert E.overflow(E.candidates() + [{"name": "x", "reason": "y", "status": "候选"}] * 2) == 1


def test_no_match_score_on_page():
    for rx in (r"匹配度\s*\d+", r"score", r"(匹配|推荐)得分"):
        assert re.search(rx, h()) is None, rx


def test_fiction_prefix():
    """全部企业与人名都以「示例」前缀标识，不含真实名称。"""
    names = [c["name"] for c in E.candidates()] + [E.base_opportunity()["owner"]]
    assert all(n.startswith("示例") for n in names)


def test_shots_present_in_package():
    """返工点 1 / 4：只读态截图（PNG）与 AC2 录屏（GIF）都在包里，且是真图不是空壳。"""
    png = os.path.join(ROOT, "docs", "shots", "viewer_other_readonly.png")
    b = open(png, "rb").read(33)
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    w, hh = struct.unpack(">II", b[16:24])
    assert w >= 800 and hh >= 600 and os.path.getsize(png) >= 20000
    gif = os.path.join(ROOT, "docs", "shots", "ac2_exclude_reason_gate.gif")
    gb = open(gif, "rb").read(6)
    assert gb[:4] == b"GIF8" and os.path.getsize(gif) >= 20000


def test_interaction_md_documents_new_interactions():
    im = open(os.path.join(ROOT, "docs", "INTERACTION.md"), encoding="utf-8").read()
    assert "已引荐" in im and "确认引荐" in im and "引荐时间" in im
    assert "添加协作员工" in im and "添加跟进记录" in im and "关闭商机" in im
    assert "协作员工 | 否" in im
