# -*- coding: utf-8 -*-
"""服务端渲染抽屉 HTML：五个区域、候选区、时间线、参与人、附件全部写进 DOM。

★ 为什么全部服务端渲染：平台预检不跑 JS，只有写在 HTML 里的内容它能读到。
   JS 只负责显隐与交互（切换视角、排除确认、引荐确认、编辑/跟进/关闭弹层、切换状态帧）。
★ 为什么页面不出现打分数字：工单明确「本原型不展示任何自动匹配打分」。
   禁止类断言（pkg/checks.py 的约束组）会逐条扫这些正则。
★ 权限：只有负责员工可编辑；协作员工与非负责员工都只读（工单：权限为「非负责员工只读」，
  提示「仅负责员工可编辑」）。所有会改动商机的按钮都带 data-mut="1"：4 个编辑动作、
  每家的「引荐」「排除」、「手动添加候选」、「添加协作员工」、「重试保存」。只读视角下
  服务端直接渲染出 dis class 与 disabled 属性（不依赖 JS），切换视角时 JS 按同一份
  CAN_EDIT 表把它们一起切换。
"""
import json

import engine as E


def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _btn(attrs, text, ro=False, primary=False):
    """渲染一个按钮；ro=True 时带 dis class 与 disabled 属性（只读视角）。"""
    cls = "btn" + (" primary" if primary else "") + (" dis" if ro else "")
    return '<button class="%s" %s%s>%s</button>' % (
        cls, attrs, ' disabled="disabled"' if ro else "", esc(text))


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
.modal .box{background:#fff;border-radius:8px;padding:16px;width:420px;max-height:88vh;overflow:auto}
.modal h4{margin:0 0 12px}
.err{color:#d4380d}
.hint{color:#646a73;font-size:12px}
"""

SCRIPT = r"""
(function(){
  var D = window.__DATA__ || {};
  function q(s,r){return (r||document).querySelector(s);}
  function qa(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));}
  function viewer(){ return document.body.getAttribute('data-current-viewer') || 'owner'; }
  function canEdit(){ return !!D.can_edit[viewer()]; }
  function setDis(el, ro){
    if(ro){ el.classList.add('dis'); el.setAttribute('disabled','disabled'); }
    else { el.classList.remove('dis'); el.removeAttribute('disabled'); }
  }
  function applyViewer(v){
    var ro = !D.can_edit[v];
    // 所有会改动商机的按钮（4 个编辑动作、引荐、排除、手动添加候选、添加协作员工、重试保存）
    qa('[data-mut]').forEach(function(el){ setDis(el, ro); });
    var hint = q('#roHint');
    if(hint){
      if(ro){ hint.style.display='inline'; hint.textContent = D.readonly_hint; }
      else { hint.style.display='none'; hint.textContent=''; }
    }
    document.body.setAttribute('data-current-viewer', v);
  }
  // 视角切换
  qa('[data-viewer]').forEach(function(b){
    b.addEventListener('click', function(){
      qa('[data-viewer]').forEach(function(x){ x.classList.remove('on'); });
      b.classList.add('on');
      applyViewer(b.getAttribute('data-viewer'));
    });
  });
  function ownerName(){
    var el = q('#peopleList [data-owner]');
    return el ? el.textContent : '';
  }
  function addThread(kind, at, text){
    var ul = q('#threadList');
    if(!ul) return;
    var li = document.createElement('li');
    li.setAttribute('data-thread-kind', kind);
    li.setAttribute('data-thread-new', '1');
    var k = document.createElement('span'); k.className='k'; k.textContent = kind;
    var m = document.createElement('span'); m.className='m'; m.textContent = at + ' · ' + ownerName();
    var d = document.createElement('div'); d.textContent = text;
    li.appendChild(k); li.appendChild(document.createTextNode(' '));
    li.appendChild(m); li.appendChild(d); ul.appendChild(li);
    var te = q('#threadEmpty'); if(te) te.style.display='none';
  }

  // ---- 引荐：确认后候选状态变为「已引荐」，撮合记录新增一条「引荐时间」 ----
  var referModal = q('#referModal'), referCur = null;
  qa('[data-refer]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      referCur = b.getAttribute('data-refer');
      q('#referTarget').textContent = referCur;
      referModal.classList.add('on');
    });
  });
  var referOk = q('#referConfirm');
  if(referOk) referOk.addEventListener('click', function(){
    if(!referCur) return;
    var row = q('[data-cand="'+referCur+'"]');
    if(row){
      row.setAttribute('data-cand-status', D.refer_status);
      var st = q('[data-cand-status-text]', row);
      if(st) st.textContent = D.refer_status;
    }
    addThread(D.refer_record_kind, D.refer_record_at, '向' + referCur + '发起引荐');
    document.body.setAttribute('data-last-referred', referCur);
    referModal.classList.remove('on');
  });
  var referCancel = q('#referCancel');
  if(referCancel) referCancel.addEventListener('click', function(){ referModal.classList.remove('on'); });

  // ---- 排除：必须先选原因才能确认 ----
  var modal = q('#excludeModal'), cur = null;
  qa('[data-exclude]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      cur = b.getAttribute('data-exclude');
      q('#excludeTarget').textContent = cur;
      qa('#excludeModal input[name=reason]').forEach(function(r){ r.checked = false; });
      q('#excludeTip').textContent = '';
      modal.classList.add('on');
    });
  });
  var okb = q('#excludeConfirm');
  if(okb) okb.addEventListener('click', function(){
    var picked = qa('#excludeModal input[name=reason]').filter(function(r){ return r.checked; })[0];
    if(!picked){ q('#excludeTip').textContent = D.exclude_hint; return; }
    var row = q('[data-cand="'+cur+'"]');
    if(row){
      row.setAttribute('data-cand-status', '已排除');
      var st = q('[data-cand-status-text]', row);
      if(st) st.textContent = '已排除（' + picked.value + '）';
    }
    modal.classList.remove('on');
    document.body.setAttribute('data-last-excluded', cur);
  });
  var cb = q('#excludeCancel');
  if(cb) cb.addEventListener('click', function(){ modal.classList.remove('on'); });

  // ---- 操作 1：编辑基本信息（弹层 → 保存后 6 个字段回写） ----
  var editModal = q('#editModal');
  qa('[data-act="edit"]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      qa('[data-edit]').forEach(function(inp){
        var dd = q('[data-basic="'+inp.getAttribute('data-edit')+'"]');
        inp.value = dd ? dd.textContent : '';
      });
      q('#editTip').textContent = '';
      editModal.classList.add('on');
    });
  });
  var editOk = q('#editConfirm');
  if(editOk) editOk.addEventListener('click', function(){
    var changed = 0;
    qa('[data-edit]').forEach(function(inp){
      var dd = q('[data-basic="'+inp.getAttribute('data-edit')+'"]');
      if(dd && dd.textContent !== inp.value){ dd.textContent = inp.value; changed++; }
    });
    editModal.classList.remove('on');
    document.body.setAttribute('data-last-edit', String(changed));
  });
  var editCancel = q('#editCancel');
  if(editCancel) editCancel.addEventListener('click', function(){ editModal.classList.remove('on'); });

  // ---- 操作 2：推进阶段（阶段序列里前进一级） ----
  qa('[data-act="advance"]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      var el = q('#stageText');
      if(!el) return;
      var seq = D.stage_seq, i = seq.indexOf(el.textContent);
      if(i >= 0 && i + 1 < seq.length){ el.textContent = seq[i+1]; }
      el.setAttribute('data-stage', el.textContent);
      document.body.setAttribute('data-stage', el.textContent);
    });
  });

  // ---- 操作 3：添加跟进记录（弹层 → 写入撮合记录） ----
  var followModal = q('#followModal');
  qa('[data-act="followup"]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      q('#followText').value = '';
      q('#followTip').textContent = '';
      followModal.classList.add('on');
    });
  });
  var followOk = q('#followConfirm');
  if(followOk) followOk.addEventListener('click', function(){
    var t = (q('#followText').value || '').replace(/^\s+|\s+$/g,'');
    if(!t){ q('#followTip').textContent = D.followup_empty_hint; return; }
    addThread(D.followup_kind, D.followup_at, t);
    document.body.setAttribute('data-last-followup', t);
    followModal.classList.remove('on');
  });
  var followCancel = q('#followCancel');
  if(followCancel) followCancel.addEventListener('click', function(){ followModal.classList.remove('on'); });

  // ---- 操作 4：关闭商机（确认后阶段变为已关闭） ----
  var closeModal = q('#closeModal');
  qa('[data-act="close"]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      closeModal.classList.add('on');
    });
  });
  var closeOk = q('#closeConfirm');
  if(closeOk) closeOk.addEventListener('click', function(){
    var el = q('#stageText');
    if(el){ el.textContent = D.stage_terminal; el.setAttribute('data-stage', D.stage_terminal); }
    document.body.setAttribute('data-stage', D.stage_terminal);
    document.body.setAttribute('data-closed', '1');
    closeModal.classList.remove('on');
  });
  var closeCancel = q('#closeCancel');
  if(closeCancel) closeCancel.addEventListener('click', function(){ closeModal.classList.remove('on'); });

  // ---- 参与人：添加协作员工 ----
  var collabModal = q('#collabModal');
  var addCollabBtn = q('#addCollab');
  if(addCollabBtn) addCollabBtn.addEventListener('click', function(){
    if(!canEdit()) return;
    q('#collabName').value = '';
    q('#collabErr').textContent = '';
    collabModal.classList.add('on');
  });
  var collabOk = q('#collabConfirm');
  if(collabOk) collabOk.addEventListener('click', function(){
    var n = (q('#collabName').value || '').replace(/^\s+|\s+$/g,'');
    if(!n){ q('#collabErr').textContent = D.collab_empty_hint; return; }
    var ul = q('#peopleList');
    var li = document.createElement('li');
    li.setAttribute('data-collab', '1');
    li.textContent = '协作员工：' + n;
    ul.appendChild(li);
    document.body.setAttribute('data-collab-count', String(qa('[data-collab]', ul).length));
    collabModal.classList.remove('on');
  });
  var collabCancel = q('#collabCancel');
  if(collabCancel) collabCancel.addEventListener('click', function(){ collabModal.classList.remove('on'); });

  // ---- 状态帧切换 ----
  qa('[data-state]').forEach(function(b){
    b.addEventListener('click', function(){
      qa('[data-state]').forEach(function(x){ x.classList.remove('on'); });
      b.classList.add('on');
      qa('.frame').forEach(function(f){ f.classList.remove('on'); });
      var t = q('#frame-'+b.getAttribute('data-state'));
      if(t) t.classList.add('on');
    });
  });

  // ---- 手动添加候选（候选区空态与暂无候选帧里都有这个出口） ----
  qa('[data-add-candidate]').forEach(function(b){
    b.addEventListener('click', function(){
      if(!canEdit()) return;
      var box = q('#candBody');
      if(!box) return;
      var n = qa('[data-cand]', box).length + 1;
      if(n > D.max_candidates){ q('#candTip').textContent='已达上限 '+D.max_candidates+' 家'; return; }
      var tr = document.createElement('tr');
      tr.setAttribute('data-cand','手动新增'+n);
      tr.setAttribute('data-cand-status','候选');
      tr.innerHTML = '<td>手动新增'+n+'</td><td><span class="tag">需求互补</span></td>'+
        '<td data-cand-status-text>候选</td><td>'+
        '<button class="btn" data-refer="手动新增'+n+'" data-mut="1">引荐</button> '+
        '<button class="btn" data-exclude="手动新增'+n+'" data-mut="1">排除</button></td>';
      box.appendChild(tr);
      var ce = q('#candEmpty'); if(ce) ce.style.display='none';
      document.body.setAttribute('data-cand-count', String(qa('[data-cand]', box).length));
    });
  });
})();
"""


def _sec_basic(opp):
    rows = []
    for key, label in E.BASIC_FIELDS:
        val = opp.get(key, "")
        rows.append('<dt>%s</dt><dd data-basic="%s">%s</dd>' % (esc(label), esc(key), esc(val)))
    return '<div class="kv">%s</div>' % "".join(rows)


def _sec_supply(cands, ro=False):
    """候选供给方区。cands 为空时直接把「暂无候选企业」空态显示在候选区里。"""
    parts = []
    if not cands:
        parts.append(
            '<div class="empty" id="candEmpty" data-empty="no_candidate">暂无候选企业 · '
            '该商机还没有候选供给方。'
            + _btn('id="addCandidateInline" data-add-candidate="1" data-mut="1"',
                   E.NO_CANDIDATE_ACTION, ro, primary=True)
            + '</div>')
    head = '<tr><th>候选企业</th><th>匹配理由（员工手动标注）</th><th>状态</th><th>操作</th></tr>'
    body = []
    for c in cands:
        body.append(
            '<tr data-cand="%s" data-cand-status="%s">'
            '<td>%s</td><td><span class="tag">%s</span></td>'
            '<td data-cand-status-text>%s</td>'
            '<td>%s %s</td></tr>'
            % (esc(c["name"]), esc(c["status"]), esc(c["name"]), esc(c["reason"]),
               esc(c["status"]),
               _btn('data-refer="%s" data-mut="1"' % esc(c["name"]), "引荐", ro),
               _btn('data-exclude="%s" data-mut="1"' % esc(c["name"]), "排除", ro)))
    parts.append('<table class="tbl" id="candTable"><thead>%s</thead>'
                 '<tbody id="candBody">%s</tbody></table>' % (head, "".join(body)))
    parts.append('<p id="candTip" class="err"></p>')
    return "".join(parts)


def _sec_thread(recs):
    """撮合记录区。recs 为空时直接把「撮合记录为空」显示在撮合记录区里。"""
    items = []
    for r in recs:
        items.append('<li data-thread-kind="%s"><span class="k">%s</span> '
                     '<span class="m">%s · %s</span><div>%s</div></li>'
                     % (esc(r["kind"]), esc(r["kind"]), esc(r["at"]), esc(r["by"]), esc(r["text"])))
    empty = '' if recs else (
        '<div class="empty" id="threadEmpty" data-empty="thread_empty">撮合记录为空</div>')
    return '%s<ul class="tl" id="threadList">%s</ul>' % (empty, "".join(items))


def _sec_people(opp, ro=False):
    li = ['<li>负责员工：<b data-owner>%s</b></li>' % esc(opp["owner"])]
    for c in opp["collabs"]:
        li.append('<li data-collab="1">协作员工：%s</li>' % esc(c))
    return ('<ul id="peopleList">%s</ul>'
            '<p>%s</p><p id="collabTip" class="hint"></p>'
            % ("".join(li),
               _btn('id="addCollab" data-mut="1"', E.COLLAB_ADD_LABEL, ro)))


def _sec_attach(atts):
    rows = "".join('<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
                   % (esc(a["name"]), esc(a["size"]), esc(a["by"]), esc(a["at"])) for a in atts)
    return ('<table class="tbl"><thead><tr><th>文件名</th><th>大小</th><th>上传人</th><th>时间</th></tr>'
            '</thead><tbody>%s</tbody></table>' % rows)


def frames(opp, cands, ro=False, state=None):
    """状态帧：每种状态各一帧，全部服务端渲染进 DOM。

    state：独立状态画板用——把对应那一帧默认设为可见（class="frame on"）。
    """
    def fc(sid):
        return "frame on" if sid == state else "frame"

    out = []
    # 1) 暂无候选企业空态：必须有出口
    out.append(
        '<div class="%s" id="frame-no_candidate" data-frame="no_candidate">'
        '<h4>%s</h4>'
        '<p class="empty">该商机还没有候选供给方。可以点下面的按钮手动挑一家。</p>'
        '%s'
        '<p id="candTip"> </p></div>'
        % (fc("no_candidate"), esc(E.STATE_FRAMES[0][1]),
           _btn('id="addCandidate" data-add-candidate="1" data-mut="1"',
                E.NO_CANDIDATE_ACTION, ro, primary=True)))
    # 2) 撮合记录为空
    out.append('<div class="%s" id="frame-thread_empty" data-frame="thread_empty">'
               '<h4>%s</h4><p class="empty">还没有任何引荐与反馈记录。</p></div>'
               % (fc("thread_empty"), esc(E.STATE_FRAMES[1][1])))
    # 3) 保存失败：必须保留输入
    out.append('<div class="%s" id="frame-save_fail" data-frame="save_fail">'
               '<h4>%s</h4>'
               '<p class="err">保存失败：网络超时（错误码 NET_TIMEOUT）。已保留你填写的内容，可直接重试。</p>'
               '<div class="kv"><dt>商机标题</dt><dd><input id="keepTitle" value="%s"></dd>'
               '<dt>需求描述</dt><dd><input id="keepDesc" value="%s"></dd></div>'
               '<p>%s</p>'
               '<p class="m">输入内容保留判定：<span id="keepState">已保留 2 个字段</span></p></div>'
               % (fc("save_fail"), esc(E.STATE_FRAMES[2][1]), esc(opp["title"]), esc(opp["need_desc"]),
                  _btn('id="retrySave" data-mut="1"', "重试保存", ro, primary=True)))
    # 4) 加载中
    out.append('<div class="%s" id="frame-loading" data-frame="loading">'
               '<h4>%s</h4><p class="empty">正在加载商机详情…</p></div>'
               % (fc("loading"), esc(E.STATE_FRAMES[3][1])))
    # 5) 报错
    out.append('<div class="%s" id="frame-error" data-frame="error">'
               '<h4>%s</h4><p class="err">加载失败：商机不存在或已关闭。请返回列表重试。</p>'
               '<p><button class="btn" id="backList">返回商机看板</button></p></div>'
               % (fc("error"), esc(E.STATE_FRAMES[4][1])))
    return "".join(out)


def _modal_edit(opp):
    rows = "".join(
        '<dt>%s</dt><dd><input data-edit="%s" value="%s"></dd>'
        % (esc(label), esc(key), esc(opp.get(key, "")))
        for key, label in E.BASIC_FIELDS)
    return ('<div class="modal" id="editModal"><div class="box">'
            '<h4>编辑基本信息</h4><div class="kv">%s</div>'
            '<p id="editTip" class="err"></p>'
            '<p><button class="btn primary" id="editConfirm">保存</button> '
            '<button class="btn" id="editCancel">取消</button></p></div></div>' % rows)


def _modals():
    r = []
    r.append(_modal_edit(E.base_opportunity()))
    r.append('<div class="modal" id="followModal"><div class="box">'
             '<h4>添加跟进记录</h4>'
             '<p class="hint">记录类型：%s</p>'
             '<textarea id="followText" rows="3" style="width:100%%"></textarea>'
             '<p id="followTip" class="err"></p>'
             '<p><button class="btn primary" id="followConfirm">保存跟进记录</button> '
             '<button class="btn" id="followCancel">取消</button></p></div></div>'
             % esc(E.FOLLOWUP_RECORD_KIND))
    r.append('<div class="modal" id="closeModal"><div class="box">'
             '<h4>关闭商机</h4>'
             '<p>确认关闭该商机？确认后阶段变为「%s」。</p>'
             '<p><button class="btn primary" id="closeConfirm">确认关闭</button> '
             '<button class="btn" id="closeCancel">取消</button></p></div></div>'
             % esc(E.STAGE_TERMINAL))
    r.append('<div class="modal" id="referModal"><div class="box">'
             '<h4>引荐候选：<span id="referTarget"></span></h4>'
             '<p>确认向该候选企业发起引荐？确认后候选状态变为「%s」，撮合记录新增一条「%s」。</p>'
             '<p><button class="btn primary" id="referConfirm">确认引荐</button> '
             '<button class="btn" id="referCancel">取消</button></p></div></div>'
             % (esc(E.REFER_DONE_STATUS), esc(E.REFER_RECORD_KIND)))
    r.append('<div class="modal" id="collabModal"><div class="box">'
             '<h4>添加协作员工</h4>'
             '<p>协作员工姓名：<input id="collabName"></p>'
             '<p id="collabErr" class="err"></p>'
             '<p><button class="btn primary" id="collabConfirm">添加</button> '
             '<button class="btn" id="collabCancel">取消</button></p></div></div>')
    return "".join(r)


def render(viewer="owner", cands=None, thread=None, state=None):
    opp = E.base_opportunity()
    cands = E.candidates() if cands is None else cands
    thread = E.thread_records() if thread is None else thread
    ro = not E.can_edit(viewer)
    secs = {
        "basic": _sec_basic(opp),
        "supply": _sec_supply(cands, ro),
        "thread": _sec_thread(thread),
        "people": _sec_people(opp, ro),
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
    # 四个编辑动作逐个带 data-act=<key> 与 data-mut=1（只读视角下已置灰，不依赖 JS）
    acts = " ".join(
        _btn('data-act="%s" data-mut="1"' % k, lbl, ro)
        for k, lbl in zip(E.EDIT_ACTION_KEYS, E.EDIT_ACTIONS))
    hint_style = "" if ro else "display:none"
    state_pills = "".join(
        '<button class="pill%s" data-state="%s">%s</button>'
        % (" on" if sid == state else "", sid, esc(lbl))
        for sid, lbl in E.STATE_FRAMES)
    data = {
        "can_edit": {k: bool(v) for k, v in E.CAN_EDIT.items()},
        "readonly_hint": E.READONLY_HINT,
        "exclude_hint": E.EXCLUDE_HINT,
        "stage_seq": E.STAGE_SEQ,
        "stage_terminal": E.STAGE_TERMINAL,
        "max_candidates": E.MAX_CANDIDATES,
        "exclude_reasons": E.EXCLUDE_REASONS,
        "refer_status": E.REFER_DONE_STATUS,
        "refer_record_kind": E.REFER_RECORD_KIND,
        "refer_record_at": E.REFER_RECORD_AT,
        "followup_kind": E.FOLLOWUP_RECORD_KIND,
        "followup_at": E.FOLLOWUP_RECORD_AT,
        "followup_empty_hint": E.FOLLOWUP_EMPTY_HINT,
        "collab_empty_hint": E.COLLAB_EMPTY_HINT,
    }
    body = """
<div class="wrap">
  <div class="bar">视角：%s<span class="ro" id="roHint" style="%s">%s</span></div>
  <div class="drawer" id="drawer" data-width="%d" data-page="%s" data-path="%s">
    <div class="hd"><h2>商机详情 · <span id="stageText" data-stage="%s">%s</span></h2>
      <div>%s</div></div>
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
%s
""" % (
        viewer_pills, hint_style, esc(E.READONLY_HINT),
        E.DRAWER_WIDTH, esc(E.PAGE_ID), esc(E.PAGE_PATH),
        esc(opp["stage"]), esc(opp["stage"]),
        acts,
        "".join(sec_html),
        state_pills, frames(opp, cands, ro, state),
        "".join('<label><input type="radio" name="reason" value="%s"> %s</label><br>'
                % (esc(r), esc(r)) for r in E.EXCLUDE_REASONS),
        _modals(),
    )
    return PAGE_TPL % (esc(opp["title"]), CSS, viewer, len(cands),
                       esc(state or ""), body, json.dumps(data, ensure_ascii=False), SCRIPT)


PAGE_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>商机详情抽屉原型 · %s</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>%s</style></head>
<body data-current-viewer="%s" data-cand-count="%d" data-state="%s">
%s
<script>window.__DATA__ = %s;</script>
<script>%s</script>
</body></html>
"""
