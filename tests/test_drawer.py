# -*- coding: utf-8 -*-
"""pytest 用例：与 tools/verify.py 互为独立路径（这里用 pytest 断言，verify 用 kitlib.checks）。"""
import os
import re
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


@pytest.mark.parametrize("viewer,editable", [("owner", True), ("collab", True), ("other", False)])
def test_viewer_can_edit(viewer, editable):
    assert E.can_edit(viewer) is editable


def test_other_viewer_buttons_disabled():
    s = P.render(viewer="other")
    acts = re.findall(r'<button class="btn( dis)?" data-act="\d+"( disabled="disabled")?>', s)
    assert len(acts) == 4
    assert all(a and b for a, b in acts), acts


def test_readonly_hint_only_for_other():
    assert "仅负责员工可编辑" in P.render(viewer="other")
    assert 'id="roHint" style="display:none"' in P.render(viewer="owner")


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
