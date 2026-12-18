# -*- coding: utf-8 -*-
"""商机详情抽屉的领域模型与规则常量。

★ 所有可被变异测试改动的行为都收敛在本文件（spec.engine_rel 指向这里）：
  区块名单、候选上限、排除原因清单、权限文案、阶段序列、状态帧名单。
   改坏这里的任何一个常量，pkg/checks.py 的断言必须变红。

数据全部虚构：企业与联系人以「示例」前缀标识，站点号 SITE-DEMO，不含真实信息。
不展示任何自动匹配打分——本原型只呈现员工手动标注的匹配理由。
"""

# ---- 区块：抽屉里必须出现的 5 个区域（AC1 逐字对齐工单） ----
SECTIONS = [
    ("basic", "基本信息"),
    ("supply", "候选供给方"),
    ("thread", "撮合记录"),
    ("people", "参与人"),
    ("attach", "附件"),
]
SECTION_LABELS = [s[1] for s in SECTIONS]

# ---- 基本信息字段 ----
BASIC_FIELDS = [
    ("title", "商机标题"),
    ("demander", "需求方企业与联系人"),
    ("need_type", "需求类型"),
    ("need_desc", "需求描述"),
    ("due_date", "期望完成时间"),
    ("source", "来源"),
]
BASIC_LABELS = [f[1] for f in BASIC_FIELDS]

# 来源：工单点名三种取值
SOURCE_LABELS = ["会员提交", "员工登记", "活动收集"]

# ---- 阶段推进 ----
STAGE_SEQ = ["洽谈中", "已匹配", "已约见", "已成交"]
STAGE_TERMINAL = "已关闭"

# ---- 候选供给方 ----
MAX_CANDIDATES = 5            # 工单：最多 5 家候选企业
MATCH_REASONS = ["同产业链上游", "有同类合作案例", "同园区邻近", "需求互补", "历史合作顺畅"]
EXCLUDE_REASONS = ["匹配度不足", "对方已婉拒", "地域不符", "资质不符"]
EXCLUDE_REQUIRES_REASON = True   # 排除必须选原因才能确认（AC2）
# 排除原因不选时的提示
EXCLUDE_HINT = "请先选择排除原因"

# ---- 权限 ----
READONLY_HINT = "仅负责员工可编辑"     # 工单原文，AC3 逐字断言
EDIT_ACTIONS = ["编辑基本信息", "推进阶段", "添加跟进记录", "关闭商机"]
# 四个编辑动作在页面上的 data-act 取值（与 EDIT_ACTIONS 逐位对应）
EDIT_ACTION_KEYS = ["edit", "advance", "followup", "close"]

# ---- 引荐 / 跟进 / 协作员工（工单点名：可引荐、可添加协作员工） ----
REFER_DONE_STATUS = "已引荐"           # 引荐确认后候选状态
REFER_RECORD_KIND = "引荐时间"         # 引荐确认后撮合记录新增的节点类别
REFER_RECORD_AT = "2026-03-02 17:00"   # 固定基准日下的引荐时间（可复现）
FOLLOWUP_RECORD_KIND = "双方反馈"      # 跟进记录写入撮合记录的节点类别
FOLLOWUP_RECORD_AT = "2026-03-02 17:30"
FOLLOWUP_EMPTY_HINT = "请填写跟进记录内容"
COLLAB_ADD_LABEL = "添加协作员工"      # 参与人区的入口
COLLAB_EMPTY_HINT = "请填写协作员工姓名"

# ---- 状态帧：工单点名 3 种，另加油载与报错两种 ----
STATE_FRAMES = [
    ("no_candidate", "暂无候选企业"),
    ("thread_empty", "撮合记录为空"),
    ("save_fail", "保存失败"),
    ("loading", "加载中"),
    ("error", "报错"),
]
STATE_IDS = [s[0] for s in STATE_FRAMES]
NO_CANDIDATE_ACTION = "手动添加候选"   # 空态必须提供的出口

# ---- 抽屉尺寸（工单：宽 720px） ----
DRAWER_WIDTH = 720
PAGE_ID = "WB-OPP-DRAWER"
PAGE_PATH = "/opportunities/:id"

# ---- 撮合记录时间线的四类节点（工单：引荐时间、双方反馈、约见安排、结果） ----
THREAD_KINDS = ["引荐时间", "双方反馈", "约见安排", "结果"]

# ---- 视角：负责员工 / 协作员工 / 非负责员工 ----
VIEWER_OWNER = "owner"
VIEWER_COLLAB = "collab"
VIEWER_OTHER = "other"
VIEWER_LABELS = {VIEWER_OWNER: "负责员工", VIEWER_COLLAB: "协作员工", VIEWER_OTHER: "非负责员工"}
# ★ 只有负责员工可编辑；协作员工与非负责员工都是只读（工单：非负责员工只读，
#   提示「仅负责员工可编辑」——协作员工不是负责员工，所以这里也是 False）。
CAN_EDIT = {VIEWER_OWNER: True, VIEWER_COLLAB: False, VIEWER_OTHER: False}


def base_opportunity():
    """一个虚构商机。字段值全部虚构。"""
    return {
        "id": "OPP-DEMO-0001",
        "title": "示例·新能源电池材料上游原料对接",
        "demander": "示例新材料科技有限公司 / 联系人 示例张工",
        "need_type": "供应链对接",
        "need_desc": "需在 30 天内找到磷酸铁锂前驱体的稳定供应方，月需求约 40 吨，要求可提供批次检测报告。",
        "due_date": "2026-03-31",
        "source": "会员提交",
        "stage": "洽谈中",
        "owner": "示例业务员甲",
        "collabs": ["示例业务员乙"],
    }


def candidates():
    """候选供给方：4 家（不超过上限 5），每家一个手动标注的匹配理由。"""
    return [
        {"name": "示例化工一厂", "reason": "同产业链上游", "status": "候选"},
        {"name": "示例材料二厂", "reason": "有同类合作案例", "status": "候选"},
        {"name": "示例新材三厂", "reason": "同园区邻近", "status": "候选"},
        {"name": "示例资源四厂", "reason": "需求互补", "status": "候选"},
    ]


def thread_records():
    """撮合记录时间线：四类节点各一条（引荐时间 / 双方反馈 / 约见安排 / 结果）。"""
    return [
        {"kind": "引荐时间", "at": "2026-03-02 10:15", "by": "示例业务员甲",
         "text": "向示例化工一厂发起引荐"},
        {"kind": "双方反馈", "at": "2026-03-03 09:40", "by": "示例化工一厂",
         "text": "对方表示可以接单，需先看批次检测报告模板"},
        {"kind": "约见安排", "at": "2026-03-05 14:00", "by": "示例业务员甲",
         "text": "安排线上会议，双方技术与采购各一人参加"},
        {"kind": "结果", "at": "2026-03-06 16:20", "by": "示例业务员甲",
         "text": "双方确认试样方案，等待样品寄送"},
    ]


def attachments():
    return [{"name": "需求说明.docx", "size": "38 KB", "by": "示例张工", "at": "2026-03-01"}]


def can_edit(viewer):
    return bool(CAN_EDIT.get(viewer, False))


def exclude_blocked(reason):
    """排除流程的闸门：开了 EXCLUDE_REQUIRES_REASON 时，原因为空必须拦住。"""
    if not EXCLUDE_REQUIRES_REASON:
        return None
    if not reason:
        return EXCLUDE_HINT
    if reason not in EXCLUDE_REASONS:
        return "排除原因不在清单内：%s" % reason
    return None


def advance(stage):
    """推进阶段：返回下一阶段；已到末位或已关闭则不动。"""
    if stage == STAGE_TERMINAL:
        return stage
    if stage not in STAGE_SEQ:
        return stage
    i = STAGE_SEQ.index(stage)
    return STAGE_SEQ[i + 1] if i + 1 < len(STAGE_SEQ) else stage


def candidate_count(cands):
    return len(cands)


def overflow(cands):
    """超过上限的候选必须被拦住（最多 5 家）。"""
    return max(0, candidate_count(cands) - MAX_CANDIDATES)
