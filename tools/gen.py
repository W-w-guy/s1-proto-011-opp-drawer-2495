# -*- coding: utf-8 -*-
"""生成交付物：docs/index.html（主原型）+ 各视角/状态独立画板 + INTERACTION.md + ELEMENTS.md。

产品全部由 pkg/ 渲染，本脚本只负责落盘；重复执行产出逐字节一致
（无随机、无当前时间、基准日固定，写文件统一 newline="\n"）。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "pkg"))
import engine as E                                    # noqa: E402
import page as P                                      # noqa: E402
import render as R                                    # noqa: E402

DOCS = os.path.join(ROOT, "docs")


def w(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("WROTE %s %d bytes" % (os.path.relpath(path, ROOT).replace(os.sep, "/"),
                                 os.path.getsize(path)))


def main():
    os.makedirs(DOCS, exist_ok=True)
    # 主原型（默认负责员工视角）
    w(os.path.join(DOCS, "index.html"), P.render(viewer=E.VIEWER_OWNER))
    # 三个视角各一份独立画板：买家不点 JS 也能直接看到只读态
    for v in (E.VIEWER_OWNER, E.VIEWER_COLLAB, E.VIEWER_OTHER):
        w(os.path.join(DOCS, "viewer_%s.html" % v), P.render(viewer=v))
    # 三个数据态各一份独立画板，直接显示在对应区域里（不点状态胶囊也能看到）
    w(os.path.join(DOCS, "state_no_candidate.html"),
      P.render(viewer=E.VIEWER_OWNER, cands=[], state="no_candidate"))
    w(os.path.join(DOCS, "state_thread_empty.html"),
      P.render(viewer=E.VIEWER_OWNER, thread=[], state="thread_empty"))
    w(os.path.join(DOCS, "state_save_fail.html"),
      P.render(viewer=E.VIEWER_OWNER, state="save_fail"))

    w(os.path.join(DOCS, "INTERACTION.md"), R.interaction_md())
    w(os.path.join(DOCS, "ELEMENTS.md"), R.elements_md())
    print("sections=%d candidates=%d thread=%d frames=%d"
          % (len(E.SECTIONS), len(E.candidates()), len(E.thread_records()), len(E.STATE_FRAMES)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
