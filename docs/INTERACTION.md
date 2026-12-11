# 交互说明 · 商机详情抽屉 WB-OPP-DRAWER（/opportunities/:id）

单文件静态 HTML，零外链，断网双击 `docs/index.html` 即可用。

## 一、五个区域
1. **基本信息**（`data-sec=basic`）
2. **候选供给方**（`data-sec=supply`）
3. **撮合记录**（`data-sec=thread`）
4. **参与人**（`data-sec=people`）
5. **附件**（`data-sec=attach`）

## 二、基本信息字段
- 商机标题（`data-basic=title`）
- 需求方企业与联系人（`data-basic=demander`）
- 需求类型（`data-basic=need_type`）
- 需求描述（`data-basic=need_desc`）
- 期望完成时间（`data-basic=due_date`）
- 来源（`data-basic=source`）

来源取值三种：会员提交 / 员工登记 / 活动收集。

## 三、候选供给方
- 最多 5 家；当前样例 4 家。
- 每家带一个**员工手动标注**的匹配理由，理由取值：同产业链上游 / 有同类合作案例 / 同园区邻近 / 需求互补 / 历史合作顺畅。
- 每家可「引荐」或「排除」；排除**必须选原因**（匹配度不足 / 对方已婉拒 / 地域不符 / 资质不符），原因为空时确认按钮不放行。
- 本原型不展示任何自动匹配打分。

## 四、撮合记录时间线
四类节点按时间排序：引荐时间 → 双方反馈 → 约见安排 → 结果。

## 五、权限
| 视角 | 可编辑 |
| --- | --- |
| 负责员工 | 是 |
| 协作员工 | 是 |
| 非负责员工 | 否 |

非负责员工视角下四个编辑动作（编辑基本信息 / 推进阶段 / 添加跟进记录 / 关闭商机）全部置灰并带 `disabled` 属性，同时显示提示「仅负责员工可编辑」。

## 六、状态帧
- **暂无候选企业**（`data-frame=no_candidate`）
- **撮合记录为空**（`data-frame=thread_empty`）
- **保存失败**（`data-frame=save_fail`）
- **加载中**（`data-frame=loading`）
- **报错**（`data-frame=error`）

「暂无候选企业」帧里提供「手动添加候选」出口；「保存失败」帧保留已填写的两个字段并给出错误码 NET_TIMEOUT。

## 七、独立画板文件
| 文件 | 内容 |
| --- | --- |
| `docs/index.html` | 主原型（负责员工视角） |
| `docs/viewer_owner.html` | 负责员工视角（只读态可直接看） |
| `docs/viewer_collab.html` | 协作员工视角（只读态可直接看） |
| `docs/viewer_other.html` | 非负责员工视角（只读态可直接看） |
| `docs/state_no_candidate.html` | 暂无候选企业空态 |
| `docs/state_thread_empty.html` | 撮合记录为空 |
