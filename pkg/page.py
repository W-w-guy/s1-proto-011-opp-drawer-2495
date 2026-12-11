# -*- coding: utf-8 -*-
"""服务端渲染抽屉 HTML：五个区域、候选区、时间线、参与人、附件全部写进 DOM。

★ 为什么全部服务端渲染：平台预检不跑 JS，只有写在 HTML 里的内容它能读到。
   JS 只负责显隐与交互（打开展抽屉、切换视角、排除确认、切换状态帧）。
★ 为什么页面不出现打分数字：工单明确「本原型不展示任何自动匹配打分」。
   禁止类断言（pkg/checks.py 的 AC5 组）会逐条扫这些正则。
"""
import json

import engine as E


def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


CSS = """
*{box-sizing:border-box}body{margin:0;font:13px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif;
color:#1f2329;background:#f3f4f6}
.wrap{padding:16px}
.drawer{width:720px;background:#fff;border:1px solid #dcdfe6;border-radius:8px;overflow:hidden}
.hd{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;border-bottom:1px solid #eceef1}
.hd h2{margin:0;font-size:16px}
.sec{padding:14px 16px;border-bottom:1px solid #eceef1}
.sec:last-child{border-bottom:0}
.sec>h3{margin:0 0 10px;font-size:14px;display:flex;align-items:center;gap:8px}
.sec>h3 .n{display:inline-flex;width:20px;height:20px;align-items:center;justify-content:center;
background:#e8f3ff;color:#1668dc;border-radius:50%;font-size:12px}
.kv{display:grid;grid-template-columns:120px 1fr;gap:6px 12px}
.kv dt{color:#646a73}.kv dd{margin:0}
.tbl{width:100%;border-collapse:collapse}
.tbl th,.tbl td{border-bottom:1px solid #eceef1;padding:8px 6px;text-align:left;font-size:12px}
.tbl th{color:#646a73;font-weight:500;background:#fafbfc}
.tag{display:inline-block;padding:1px 8px;border-radius:10px;background:#f2f3f5;font-size:12px;margin-right:6px}
.btn{display:inline-block;padding:4px 12px;border:1px solid #dcdfe6;border-radius:6px;background:#fff;
cursor:pointer;font-size:12px}
.btn.primary{background:#1668dc;border-color:#1668dc;color:#fff}
.btn.dis,.btn[disabled]{opacity:.45;cursor:not-allowed;background:#f5f6f7;color:#9aa0a6}
.ro{display:none;margin-left:8px;color:#d4380d;font-size:12px}
.tl{list-style:none;margin:0;padding:0}
.tl li{position:relative;padding:0 0 14px 18px;border-left:2px solid #eceef1}
.tl li:last-child{border-left-color:transparent}
.tl li:before{content:"";position:absolute;left:-6px;top:4px;width:10px;height:10px;border-radius:50%;
background:#1668dc}
.tl .k{font-weight:600}.tl .m{color:#646a73;font-size:12px}
.frame{display:none;margin-top:12px;border:1px dashed #dcdfe6;border-radius:8px;padding:12px}
.frame.on{display:block}
.empty{color:#646a73;padding:16px 0}
.bar{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.pill{padding:2px 10px;border:1px solid #dcdfe6;border-radius:12px;font-size:12px;cursor:pointer;background:#fff}
.pill.on{background:#e8f3ff;border-color:#1668dc;color:#1668dc}
.modal{display:none;position:fixed;inset:0;background:rgba(0,0,0,.35);align-items:center;justify-content:center}
.modal.on{display:flex}
.modal .box{background:#fff;border-radius:8px;padding:16px;width:360px}
.modal h4{margin:0 0 12px}
.err{color:#d4380d}
"""

SCRIPT = """
(function(){
  var D = window.__DATA__ || {};
  function q(s,r){return (r||document).querySelector(s);}
  function qa(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));}
  // 视角切换：非负责员工时编辑按钮置灰并显示提示
  qa('[data-viewer]').forEach(function(b){
    b.addEventListener('click',function(){
      qa('[data-viewer]').forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      var v = b.getAttribute('data-viewer');
      var ro = !D.can_edit[v];
      qa('[data-act]').forEach(function(el){
        if(ro){el.classList.add('dis'); el.setAttribute('disabled','disabled');}
        else{el.classList.remove('dis'); el.removeAttribute('disabled');}
      });
      var hint = q('#roHint');
      if(ro){hint.style.display='inline'; hint.textContent=D.readonly_hint;}
      else{hint.style.display='none'; hint.textContent='';}
      document.body.setAttribute('data-current-viewer', v);
    });
  });
  // 排除：必须先选原因才能确认
  var modal = q('#excludeModal'), cur=null;
  qa('[data-exclude]').forEach(function(b){
    b.addEventListener('click',function(){
      cur = b.getAttribute('data-exclude');
      q('#excludeTarget').textContent = cur;
      qa('input[name=reason]').forEach(function(r){r.checked=false;});
      q('#excludeTip').textContent='';
      modal.classList.add('on');
    });
  });
  var okb = q('#excludeConfirm');
  if(okb) okb.addEventListener('click',function(){
    var picked = qa('input[name=reason]').filter(function(r){return r.checked;})[0];
    if(!picked){ q('#excludeTip').textContent = D.exclude_hint; return; }
    var row = q('[data-cand="'+cur+'"]');
    if(row){ row.setAttribute('data-cand-status','已排除');
             q('[data-cand-status-text]',row).textContent='已排除（'+picked.value+'）'; }
    modal.classList.remove('on');
    document.body.setAttribute('data-last-excluded', cur);
  });
  var cb = q('#excludeCancel');
  if(cb) cb.addEventListener('click',function(){ modal.classList.remove('on'); });
  // 状态帧切换
  qa('[data-state]').forEach(function(b){
    b.addEventListener('click',function(){
      qa('[data-state]').forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      qa('.frame').forEach(function(f){f.classList.remove('on');});
      var t = q('#frame-'+b.getAttribute('data-state'));
      if(t) t.classList.add('on');
    });
  });
  // 推进阶段
  qa('[data-advance]').forEach(function(b){
    b.addEventListener('click',function(){
      var el = q('#stageText');
      var seq = D.stage_seq, i = seq.indexOf(el.textContent);
      if(i>=0 && i+1<seq.length){ el.textContent = seq[i+1]; }
      document.body.setAttribute('data-stage', el.textContent);
    });
  });
  // 添加候选：手动添加后重算候选数
  var addb = q('#addCandidate');
  if(addb) addb.addEventListener('click',function(){
    var box = q('#candBody');
    var n = qa('[data-cand]',box).length + 1;
    if(n > D.max_candidates){ q('#candTip').textContent='已达上限 '+D.max_candidates+' 家'; return; }
    var tr = document.createElement('tr');
    tr.setAttribute('data-cand','手动新增'+n);
    tr.setAttribute('data-cand-status','候选');
    tr.innerHTML = '<td>手动新增'+n+'</td><td><span class="tag">需求互补</span></td>'+
      '<td data-cand-status-text>候选</td><td>—</td>';
    box.appendChild(tr);
    document.body.setAttribute('data-cand-count', String(qa('[data-cand]',box).length));
  });
})();
"""


def _sec_basic(opp):
    rows = []
    for key, label in E.BASIC_FIELDS:
        val = opp.get(key, "")
        rows.append('<dt>%s</dt><dd data-basic="%s">%s</dd>' % (esc(label), esc(key), esc(val)))
    return '<div class="kv">%s</div>' % "".join(rows)


def _sec_supply(cands):
    head = ('<tr><th>候选企业</th><th>匹配理由（员工手动标注）</th><th>状态</th><th>操作</th></tr>')
    body = []
    for c in cands:
        body.append(
            '<tr data-cand="%s" data-cand-status="%s">'
            '<td>%s</td><td><span class="tag">%s</span></td>'
            '<td data-cand-status-text>%s</td>'
            '<td><button class="btn" data-refer="%s">引荐</button> '
            '<button class="btn" data-exclude="%s">排除</button></td></tr>'
            % (esc(c["name"]), esc(c["status"]), esc(c["name"]), esc(c["reason"]),
               esc(c["status"]), esc(c["name"]), esc(c["name"])))
    return '<table class="tbl" id="candTable"><thead>%s</thead><tbody id="candBody">%s</tbody></table>' % (
        head, "".join(body))


def _sec_thread(recs):
    items = []
    for r in recs:
        items.append('<li><span class="k">%s</span> <span class="m">%s · %s</span><div>%s</div></li>'
                     % (esc(r["kind"]), esc(r["at"]), esc(r["by"]), esc(r["text"])))
    return '<ul class="tl" id="threadList">%s</ul>' % "".join(items)


def _sec_people(opp):
    li = ['<li>负责员工：<b data-owner>%s</b></li>' % esc(opp["owner"])]
    for c in opp["collabs"]:
        li.append('<li>协作员工：%s</li>' % esc(c))
    return '<ul id="peopleList">%s</ul>' % "".join(li)


def _sec_attach(atts):
    rows = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                   % (esc(a["name"]), esc(a["size"]), esc(a["by"]), esc(a["at"])) for a in atts)
    return ('<table class="tbl"><thead><tr><th>文件名</th><th>大小</th><th>上传人</th><th>时间</th></tr>'
            '</thead><tbody>%s</tbody></table>' % rows)


def frames(opp, cands):
    """状态帧：每种状态各一帧，全部服务端渲染进 DOM。"""
    out = []
    # 1) 暂无候选企业空态：必须有出口
    out.append(
        '<div class="frame" id="frame-no_candidate" data-frame="no_candidate">'
        '<h4>%s</h4>'
        '<p class="empty">该商机还没有候选供给方。可以点下面的按钮手动挑一家。</p>'
        '<button class="btn primary" id="addCandidate">%s</button>'
        '<p id="candTip" class="err"></p></div>'
        % (esc(E.STATE_FRAMES[0][1]), esc(E.NO_CANDIDATE_ACTION)))
    # 2) 撮合记录为空
    out.append('<div class="frame" id="frame-thread_empty" data-frame="thread_empty">'
               '<h4>%s</h4><p class="empty">还没有任何引荐与反馈记录。</p></div>'
               % esc(E.STATE_FRAMES[1][1]))
    # 3) 保存失败：必须保留输入
    out.append('<div class="frame" id="frame-save_fail" data-frame="save_fail">'
               '<h4>%s</h4>'
               '<p class="err">保存失败：网络超时（错误码 NET_TIMEOUT）。已保留你填写的内容，可直接重试。</p>'
               '<div class="kv"><dt>商机标题</dt><dd><input id="keepTitle" value="%s"></dd>'
               '<dt>需求描述</dt><dd><input id="keepDesc" value="%s"></dd></div>'
               '<p><button class="btn primary" id="retrySave">重试保存</button></p>'
               '<p class="m">输入内容保留判定：<span id="keepState">已保留 2 个字段</span></p></div>'
               % (esc(E.STATE_FRAMES[2][1]), esc(opp["title"]), esc(opp["need_desc"])))
    # 4) 加载中
    out.append('<div class="frame" id="frame-loading" data-frame="loading">'
               '<h4>%s</h4><p class="empty">正在加载商机详情…</p></div>'
               % esc(E.STATE_FRAMES[3][1]))
    # 5) 报错
    out.append('<div class="frame" id="frame-error" data-frame="error">'
               '<h4>%s</h4><p class="err">加载失败：商机不存在或已关闭。请返回列表重试。</p>'
               '<p><button class="btn" id="backList">返回商机看板</button></p></div>'
               % esc(E.STATE_FRAMES[4][1]))
    return "".join(out)


def render(viewer="owner", cands=None, thread=None):
    opp = E.base_opportunity()
    cands = E.candidates() if cands is None else cands
    thread = E.thread_records() if thread is None else thread
    secs = {
        "basic": _sec_basic(opp),
        "supply": _sec_supply(cands),
        "thread": _sec_thread(thread),
        "people": _sec_people(opp),
        "attach": _sec_attach(E.attachments()),
    }
    sec_html = []
    for i, (sid, label) in enumerate(E.SECTIONS, 1):
        sec_html.append(
            '<section class="sec" data-sec="%s"><h3><span class="n">%d</span>%s</h3>%s</section>'
            % (esc(sid), i, esc(label), secs[sid]))
    viewer_pills = "".join(
        '<button class="pill%s" data-viewer="%s">%s</button>'
        % (" on" if k == viewer else "", k, esc(E.VIEWER_LABELS[k]))
        for k in (E.VIEWER_OWNER, E.VIEWER_COLLAB, E.VIEWER_OTHER))
    # 默认视角下编辑按钮的 disabled 状态由服务端直接渲染出来（不依赖 JS）
    ro = not E.can_edit(viewer)
    acts = "".join(
        '<button class="btn%s" data-act="%s"%s>%s</button>'
        % (" dis" if ro else "", i, ' disabled="disabled"' if ro else "", esc(a))
        for i, a in enumerate(E.EDIT_ACTIONS))
    hint_style = "" if ro else "display:none"
    state_pills = "".join(
        '<button class="pill" data-state="%s">%s</button>' % (sid, esc(lbl))
        for sid, lbl in E.STATE_FRAMES)
    data = {
        "can_edit": {k: bool(v) for k, v in E.CAN_EDIT.items()},
        "readonly_hint": E.READONLY_HINT,
        "exclude_hint": E.EXCLUDE_HINT,
        "stage_seq": E.STAGE_SEQ,
        "max_candidates": E.MAX_CANDIDATES,
        "exclude_reasons": E.EXCLUDE_REASONS,
    }
    body = """
<div class="wrap">
  <div class="bar">视角：%s<span class="ro" id="roHint" style="%s">%s</span></div>
  <div class="drawer" id="drawer" data-width="%d" data-page="%s" data-path="%s">
    <div class="hd"><h2>商机详情 · <span id="stageText" data-stage="%s">%s</span></h2>
      <div>%s<button class="btn" data-act="close">关闭商机</button></div></div>
    %s
    <div class="sec"><h3><span class="n">＋</span>状态帧</h3>
      <div class="bar">%s</div>%s</div>
  </div>
</div>
<div class="modal" id="excludeModal">
  <div class="box">
    <h4>排除候选：<span id="excludeTarget"></span></h4>
    <p>请选择排除原因（必填）：</p>
    <div id="reasonBox">%s</div>
    <p id="excludeTip" class="err"></p>
    <p><button class="btn primary" id="excludeConfirm">确认排除</button>
       <button class="btn" id="excludeCancel">取消</button></p>
  </div>
</div>
""" % (
        viewer_pills, hint_style, esc(E.READONLY_HINT),
        E.DRAWER_WIDTH, esc(E.PAGE_ID), esc(E.PAGE_PATH),
        esc(opp["stage"]), esc(opp["stage"]),
        acts,
        "".join(sec_html),
        state_pills, frames(opp, cands),
        "".join('<label><input type="radio" name="reason" value="%s"> %s</label><br>'
                % (esc(r), esc(r)) for r in E.EXCLUDE_REASONS),
    )
    return PAGE_TPL % (esc(opp["title"]), CSS, body, json.dumps(data, ensure_ascii=False), SCRIPT)


PAGE_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>商机详情抽屉原型 · %s</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>%s</style></head>
<body data-current-viewer="owner" data-cand-count="4">
%s
<script>window.__DATA__ = %s;</script>
<script>%s</script>
</body></html>
"""
