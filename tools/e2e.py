# -*- coding: utf-8 -*-
"""真实浏览器端到端交互验证 + 截图 / 录屏生成（可选工具）。

需要本机有 Microsoft Edge（或 Chromium）与 playwright 包；缺任一项会打印
UNAVAILABLE 并退出 0 —— 「没跑」不当作通过，只是如实说明这项没跑（交付包里
已附带产出物 docs/shots/*.png|gif，verify 的断言读的是它们）。

做三件事：
  1) 用真实浏览器打开 docs/index.html，逐个点：排除闸门 / 引荐 / 编辑基本信息 /
     推进阶段 / 添加跟进记录 / 关闭商机 / 添加协作员工 / 视角切换置灰 / 空态添加候选；
     每个动作断言 DOM 状态真的变了（点之前与点之后两个不同值）；
  2) 产出 docs/shots/viewer_other_readonly.png（非负责员工只读态截图）；
  3) 产出 docs/shots/ac2_exclude_reason_gate.gif（AC2 录屏：点排除 → 未选原因确认被拦 →
     选原因确认成功）。

用法：
    python tools/e2e.py            # 只跑交互断言（需要浏览器）
    python tools/e2e.py --shots    # 顺带重出截图与录屏
"""
import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SHOTS = os.path.join(DOCS, "shots")
URL = lambda name: "file:///" + os.path.join(DOCS, name).replace("\\", "/")

OUT = []


def check(name, cond, detail=""):
    OUT.append((name, bool(cond), detail))
    print("[%s] E2E %s %s" % ("PASS" if cond else "FAIL", name, detail))
    return bool(cond)


def drive_interactions(pg):
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL("index.html"))
    # ---- 排除闸门 ----
    pg.click('[data-exclude="示例化工一厂"]')
    modal_on = pg.evaluate("document.querySelector('#excludeModal').classList.contains('on')")
    pg.click("#excludeConfirm")
    tip = pg.inner_text("#excludeTip").strip()
    st0 = pg.get_attribute('tr[data-cand="示例化工一厂"]', "data-cand-status")
    check("排除 点排除弹出确认层；未选原因点确认被拦住（提示原文 + 候选状态未变）",
          modal_on and tip == "请先选择排除原因" and st0 == "候选",
          "modal_on=%s tip=%r status=%r" % (modal_on, tip, st0))
    pg.check('#excludeModal input[name="reason"][value="匹配度不足"]')
    pg.click("#excludeConfirm")
    st1 = pg.get_attribute('tr[data-cand="示例化工一厂"]', "data-cand-status")
    txt1 = pg.inner_text('tr[data-cand="示例化工一厂"] td[data-cand-status-text]').strip()
    check("排除 选了原因才确认成功（候选状态变为 已排除（原因））",
          st1 == "已排除" and txt1 == "已排除（匹配度不足）",
          "status=%r text=%r" % (st1, txt1))

    # ---- 引荐 ----
    n_before = pg.evaluate("document.querySelectorAll('#threadList li').length")
    pg.click('[data-refer="示例材料二厂"]')
    ref_on = pg.evaluate("document.querySelector('#referModal').classList.contains('on')")
    pg.click("#referConfirm")
    st2 = pg.get_attribute('tr[data-cand="示例材料二厂"]', "data-cand-status")
    n_after = pg.evaluate("document.querySelectorAll('#threadList li').length")
    last_kind = pg.evaluate("(document.querySelectorAll('#threadList li')[document.querySelectorAll('#threadList li').length-1]||{}).getAttribute ? document.querySelectorAll('#threadList li')[document.querySelectorAll('#threadList li').length-1].getAttribute('data-thread-kind') : ''")
    check("引荐 点引荐弹出确认层，确认后候选变已引荐且撮合记录新增一条「引荐时间」",
          ref_on and st2 == "已引荐" and n_after == n_before + 1 and last_kind == "引荐时间",
          "modal_on=%s status=%r thread %d->%d last_kind=%r" % (ref_on, st2, n_before, n_after, last_kind))

    # ---- 编辑基本信息 ----
    title0 = pg.inner_text('[data-basic="title"]').strip()
    pg.click('[data-act="edit"]')
    ed_on = pg.evaluate("document.querySelector('#editModal').classList.contains('on')")
    pg.fill('[data-edit="title"]', "示例·已编辑的商机标题")
    pg.click("#editConfirm")
    title1 = pg.inner_text('[data-basic="title"]').strip()
    check("编辑基本信息 弹层打开，保存后页面标题回写为新值",
          ed_on and title0 != title1 and title1 == "示例·已编辑的商机标题",
          "before=%r after=%r" % (title0, title1))

    # ---- 推进阶段 ----
    s0 = pg.inner_text("#stageText").strip()
    pg.click('[data-act="advance"]')
    s1 = pg.inner_text("#stageText").strip()
    check("推进阶段 点击后阶段从 洽谈中 前进到 已匹配",
          s0 == "洽谈中" and s1 == "已匹配", "before=%r after=%r" % (s0, s1))

    # ---- 添加跟进记录 ----
    n0 = pg.evaluate("document.querySelectorAll('#threadList li').length")
    pg.click('[data-act="followup"]')
    fo_on = pg.evaluate("document.querySelector('#followModal').classList.contains('on')")
    pg.click("#followConfirm")
    tip2 = pg.inner_text("#followTip").strip()
    pg.fill("#followText", "已电话回访，对方下周给答复")
    pg.click("#followConfirm")
    n1 = pg.evaluate("document.querySelectorAll('#threadList li').length")
    last2 = pg.evaluate("document.querySelectorAll('#threadList li')[document.querySelectorAll('#threadList li').length-1].getAttribute('data-thread-kind')")
    check("添加跟进记录 空内容被拦，填写后撮合记录新增一条「双方反馈」",
          fo_on and tip2 == "请填写跟进记录内容" and n1 == n0 + 1 and last2 == "双方反馈",
          "modal=%s tip=%r thread %d->%d kind=%r" % (fo_on, tip2, n0, n1, last2))

    # ---- 关闭商机 ----
    pg.click('[data-act="close"]')
    cl_on = pg.evaluate("document.querySelector('#closeModal').classList.contains('on')")
    pg.click("#closeConfirm")
    s2 = pg.inner_text("#stageText").strip()
    check("关闭商机 确认弹层 → 确认后阶段变为「已关闭」",
          cl_on and s2 == "已关闭", "modal=%s stage=%r" % (cl_on, s2))

    # ---- 添加协作员工 ----
    p0 = pg.evaluate("document.querySelectorAll('#peopleList li').length")
    pg.click("#addCollab")
    pg.click("#collabConfirm")
    cerr = pg.inner_text("#collabErr").strip()
    pg.fill("#collabName", "示例业务员丙")
    pg.click("#collabConfirm")
    p1 = pg.evaluate("document.querySelectorAll('#peopleList li').length")
    ptxt = pg.inner_text("#peopleList")
    check("添加协作员工 空姓名被拦，填姓名后参与人列表新增一条",
          cerr == "请填写协作员工姓名" and p1 == p0 + 1 and "示例业务员丙" in ptxt,
          "err=%r people %d->%d" % (cerr, p0, p1))

    # ---- 视角切换：协作员工 / 非负责员工全只读 ----
    pg.click('[data-viewer="other"]')
    r1 = pg.evaluate("document.querySelectorAll('[data-mut]:not([disabled])').length")
    r2 = pg.evaluate("document.querySelectorAll('[data-mut].dis').length")
    r3 = pg.evaluate("document.querySelectorAll('[data-mut]').length")
    hint = pg.inner_text("#roHint").strip()
    check("视角切换 非负责员工：全部 data-mut 按钮置灰（可点 0 个）并显示提示",
          r1 == 0 and r2 == r3 and r3 >= 10 and hint == "仅负责员工可编辑",
          "total=%d disabled=%d disclass=%d enabled=%d hint=%r" % (r3, r3 - r1, r2, r1, hint))
    pg.click('[data-viewer="collab"]')
    c1 = pg.evaluate("document.querySelectorAll('[data-mut]:not([disabled])').length")
    check("视角切换 协作员工：同样全部置灰（协作员工不是负责员工）",
          c1 == 0, "enabled=%d" % c1)
    pg.click('[data-viewer="owner"]')
    c2 = pg.evaluate("document.querySelectorAll('[data-mut]:not([disabled])').length")
    check("视角切换 切回负责员工：全部按钮恢复可点（反向对照：不是一律置灰）",
          c2 == r3, "enabled=%d / total=%d" % (c2, r3))
    check("全程无 JS 报错", not errs, "errors=%s" % (errs or "无"))
    return errs


def drive_empty_board(pg):
    pg.goto(URL("state_no_candidate.html"))
    vis = pg.is_visible("#candEmpty")
    txt = pg.inner_text("#candEmpty")
    n0 = pg.evaluate("document.querySelectorAll('#candBody tr[data-cand]').length")
    pg.click("#addCandidateInline")
    n1 = pg.evaluate("document.querySelectorAll('#candBody tr[data-cand]').length")
    check("空态画板 state_no_candidate.html：候选区默认显示「暂无候选企业」，点「手动添加候选」新增一行",
          vis and "暂无候选企业" in txt and n0 == 0 and n1 == 1,
          "visible=%s rows %d->%d" % (vis, n0, n1))
    pg.goto(URL("state_thread_empty.html"))
    check("空态画板 state_thread_empty.html：撮合记录区默认显示「撮合记录为空」",
          pg.is_visible("#threadEmpty") and "撮合记录为空" in pg.inner_text("#threadEmpty"),
          "visible=%s" % pg.is_visible("#threadEmpty"))
    pg.goto(URL("state_save_fail.html"))
    check("状态画板 state_save_fail.html：保存失败帧默认展开且保留两个输入",
          pg.is_visible("#frame-save_fail") and pg.input_value("#keepTitle") != ""
          and pg.input_value("#keepDesc") != "",
          "visible=%s" % pg.is_visible("#frame-save_fail"))


def shoot_readonly(pw):
    os.makedirs(SHOTS, exist_ok=True)
    b = pw.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 1100})
    pg.goto(URL("viewer_other.html"))
    out = os.path.join(SHOTS, "viewer_other_readonly.png")
    pg.screenshot(path=out, full_page=True)
    b.close()
    print("[ OK ] 截图 %s %d bytes" % (os.path.relpath(out, ROOT).replace(os.sep, "/"),
                                     os.path.getsize(out)))


def _cap(im, text):
    """给一帧加一行说明文字（Windows 用微软雅黑；没有字体就不加字，绝不伪造画面）。"""
    try:
        from PIL import Image, ImageDraw, ImageFont
    except Exception:
        return im
    W, H = im.size
    bar = 42
    out = Image.new("RGB", (W, H + bar), "white")
    out.paste(im.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(out)
    font = None
    for f in (r"C:\Windows\Fonts\msyh.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
              "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"):
        if os.path.exists(f):
            try:
                font = ImageFont.truetype(f, 20)
                break
            except Exception:
                pass
    d.text((10, H + 9), text, fill=(20, 20, 20), font=font)
    return out


def record_gif(pw):
    """AC2 录屏：点排除 → 未选原因确认被拦 → 选原因后确认成功。"""
    from PIL import Image
    os.makedirs(SHOTS, exist_ok=True)
    b = pw.chromium.launch(channel="msedge", headless=True)
    pg = b.new_page(viewport={"width": 1100, "height": 780})
    pg.goto(URL("index.html"))
    pg.locator("#candTable").scroll_into_view_if_needed()
    frames = []
    caps = []

    def snap(cap):
        raw = os.path.join(SHOTS, "_frame_tmp.png")
        pg.screenshot(path=raw)
        frames.append(Image.open(raw).convert("RGB").copy())
        caps.append(cap)

    snap("1. 初始：候选供给方 4 家（负责员工视角）")
    pg.click('[data-exclude="示例化工一厂"]')
    snap("2. 点「排除」→ 弹出排除确认层，4 个原因单选，未选原因")
    pg.click("#excludeConfirm")
    snap("3. 未选原因点「确认排除」→ 只提示「请先选择排除原因」，候选状态不变")
    pg.check('#excludeModal input[name="reason"][value="匹配度不足"]')
    snap("4. 选中原因「匹配度不足」")
    pg.click("#excludeConfirm")
    snap("5. 点「确认排除」→ 候选状态变为「已排除（匹配度不足）」")
    b.close()
    ims = [_cap(im, c) for im, c in zip(frames, caps)]
    out = os.path.join(SHOTS, "ac2_exclude_reason_gate.gif")
    ims[0].save(out, save_all=True, append_images=ims[1:],
                duration=[1800, 1500, 1600, 1500, 2200], loop=0)
    for f in ("_frame_tmp.png",):
        p = os.path.join(SHOTS, f)
        if os.path.exists(p):
            os.remove(p)
    print("[ OK ] 录屏 %s %d bytes %d 帧" % (os.path.relpath(out, ROOT).replace(os.sep, "/"),
                                         os.path.getsize(out), len(ims)))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", action="store_true", help="顺带重出截图（PNG）与录屏（GIF）")
    a = ap.parse_args(argv)
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        print("UNAVAILABLE: 未安装 playwright（%s）——本工具未运行，不算通过" % e)
        return 0
    pw = sync_playwright().start()
    try:
        b = pw.chromium.launch(channel="msedge", headless=True)
    except Exception as e:
        print("UNAVAILABLE: 本机起不了 Edge/Chromium 无头浏览器（%s）——未运行" % str(e)[:200])
        pw.stop()
        return 0
    try:
        pg = b.new_page(viewport={"width": 1100, "height": 780})
        drive_interactions(pg)
        drive_empty_board(pg)
        b.close()
        if a.shots:
            shoot_readonly(pw)
            record_gif(pw)
    finally:
        pw.stop()
    bad = [x for x in OUT if not x[1]]
    print("E2E SUMMARY %d/%d PASS" % (len(OUT) - len(bad), len(OUT)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
