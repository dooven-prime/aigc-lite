# Qualification and assurance

This guide describes how candidate research objects earn a versioned,
profile-specific qualification and how their evidence closure can be exported
for offline inspection. Qualification remains separate from execution
authorization.

## Qualification Plane

Qualification 不是 Artifact 属性，而是冻结关系：

```text
Q(ClaimRevision, QualificationProfile, EvidenceClosure, PolicyVersion)
```

系统中没有 `artifact.trusted=true` 或 `trusted_agent=true`。模型只能产生 candidate、Artifact、验证/复核
proposal 和反例；只有确定性的 `QualificationGate` 能写 `ADMITTED / BLOCKED / UNRESOLVED / STALE /
NOT_APPLICABLE` 评估，且只有 `ADMITTED` 才签发不可变 Qualification Receipt。它不会自动写入知识层：

```text
QualificationGate -> QualificationReceipt -> explicit KnowledgeAdmission -> CurrentUseBinding
```

显式 admission 由 workspace admin 在服务端注册的 `knowledge.default.v1` policy 下发起，形成不可变
KnowledgeAdmissionReceipt（包含 approver、policy hash 与 rationale），并与 CurrentUseBinding 原子提交。
Claim statement、scope、定义、负边界或依赖发生变化时 semantic hash 改变，旧证据继续作为历史记录
存在，但不会自动继承。

首个领域锁 `math.formal.v1` 要求 exact revision identity、formal proof Artifact、带 checker identity 与
executable hash 的 kernel certificate、无 `sorry`/额外公理、current dependency closure，以及非模型的
semantic-alignment review。资格与权力严格分账：发布或高风险执行仍需要独立、窄范围的
`AuthorizationGrant(action, target, scope, budget, expiry, max_calls)`。原始候选进入 `/api/search`；
知识使用面可走 `/api/qualification/search`，避免未资格化候选被下一轮 Agent 当成事实。
该查询先刷新 current-use binding，再只在已准入 Claim 中做文本排序；普通候选的搜索排名
不会挤掉可用的资格结果。

```json
POST /api/qualification/receipts/{qualification_receipt_id}/knowledge-admissions
{
  "admission_policy_id": "knowledge.default.v1",
  "rationale": "Reviewed for the workspace default theorem retrieval view."
}
```

`ADMITTED` 只回答“满足资格合同了吗”；Knowledge Admission 回答“当前组织是否选择它进入默认可复用
知识”。数据库拒绝任何没有匹配 KnowledgeAdmissionReceipt 的 current knowledge binding。历史 binding
升级后会变为 stale，必须显式重新 admission，不进行静默回填。

### 最小逻辑蕴含反例

`logic.propositional.ab.v1` 是 adversarial suite 使用的窄领域 Profile，不是自然语言推理引擎。
它只接受冻结的两个 A/B 命题前提 Artifact、各自的字节与语法核查，以及绑定精确
`ClaimRevision` 的四行真值表证书。通过来源与前提核查，只说明前提记录在该测试合同中有效；
并不说明它们在现实世界中为真，更不说明它们蕴含目标结论。

回归用例以 `E1: A⇒B`、`E2: B` 尝试资格化 `C: A`。`A=False, B=True` 同时满足两前提
而否定结论；Gate 返回 `BLOCKED / premises_do_not_entail_claim`，保留证据和失败记录，不签发
QualificationReceipt，也不建立 CurrentUseBinding。若缺少精确的 checker 证书，则返回
`UNRESOLVED / insufficient_entailment_evidence`。反模型仅证明“这些前提不蕴含 C”，**不是**
“C 在实际世界中为假”。正对照改用 `E1: A⇒B, E2: A, C: B`：每条前提单独都不蕴含 B，
两条合起来才蕴含；它可获资格 Receipt，但仍不会自动进入 qualified search。
当前实现只提供领域 verifier 与测试夹具，没有任意公式证明服务或公开的 checker 执行入口。
`logic.propositional.ab.v1` 的四行真值表、反模型和双前提规则由回归测试固定，Profile 元数据
hash 也已 pin；若改变可接受的公式或裁决语义，应另开 Profile／policy 版本，而不是静默扩张 v1。
这不是 checker 源码签名或独立代码鉴真。最小支持集尚未作为证书字段，不能把所有引用的
Evidence 自动计成必要贡献。HTTP 尝试记录入口使用已登录 session 派生的用户 ID，忽略伪造
系统身份的请求头，并拒绝请求体里的 `verifier_lineage`；这只验证当前公开传输边界，不能保护
同进程任意代码执行或恶意内部插件直接伪造 `RequestContext`。

执行 grant 的 `scope / conditions / budget` 不是说明性 metadata。Tool Catalog 在 provider dispatch
之前，用服务端派生的具体 invocation 逐项匹配，并只按匹配到的 grant ID 原子消费：

```json
{
  "scope": {
    "workspace_id": "workspace-a",
    "provider_id": "robot",
    "tool_name": "robot_navigate_to",
    "required_scopes": ["robot:motion"]
  },
  "conditions": {
    "arguments": {
      "frame_id": "map",
      "x": {"$gte": 0, "$lte": 5}
    }
  },
  "budget": {
    "arguments": {"action_timeout_seconds": 60}
  }
}
```

`scope` 和 `conditions` 使用递归子集匹配，并支持 `$eq / $in / $gte / $lte`；`budget` 的数字表示调用
实际请求的上限。无法从调用中证明的约束会失败关闭，不能用模型输出补齐。旧 grant 若把任意说明字段
放在这些对象里，升级后应由管理员按上述可执行合同重新签发。
Kernel attempt 还必须来自服务端持有的 `system:verifier:*` identity 且不能带 model route。真实
Lean 4/Coq process backend 只接受 proof source、固定 declaration 和 backend id；可执行文件、argv、
环境与 verifier identity 都由服务器配置，客户端不能上传 command 或用普通 JSON 冒充 certificate。
Lean 使用 `--trust=0` 并读取 `#print axioms`，Coq 读取 `Print Assumptions`；非零退出、超时、缺失
closure marker、`sorry`/`Admitted` 或任意额外公理都生成失败 Attempt，不能通过 Gate。
即使 kernel 通过也只满足 `orthogonal_verification` 并增加一条合格的 evidence edge，不满足
`independent_validation`，也不直接写 Qualification verdict；语义对齐 review、dependency closure 和
显式 `QualificationGate` 仍必须分别满足。

```dotenv
# 默认留空并失败关闭；生产环境建议固定到具体 toolchain 的绝对路径。
AIGC_LITE_LEAN_EXECUTABLE=C:\Users\you\.elan\toolchains\stable\bin\lean.exe
AIGC_LITE_COQ_EXECUTABLE=/usr/bin/coqc
AIGC_LITE_KERNEL_VERIFY_TIMEOUT_SECONDS=30
AIGC_LITE_KERNEL_VERIFY_MEMORY_MB=512
```

```json
POST /api/qualification/claims/{claim_revision_id}/kernel-verifications
{
  "backend": "lean4",
  "declaration_name": "add_zero_demo",
  "source": "theorem add_zero_demo (n : Nat) : n + 0 = n := by exact Nat.add_zero n"
}
```

当前 backend 使用无 shell、有限时间/输出的子进程和一次性工作目录，但这不是 OS 安全沙箱；Lean
metaprogram 与 Coq plugin 仍可能接触宿主文件系统/网络。因此该入口只开放给 workspace admin，
不应作为公开匿名 proof upload 服务。需要验证不可信任意代码时，应把同一 backend 放进独立容器/
VM，并把镜像、库闭包和网络策略纳入后续 Qualification Profile。

`math.formal.v1` 保持保守的 closed/single-proof profile，不扩张成万能 formal profile。
`math.formal.project.v2` 已作为[单条 case-003 vertical slice](MATH_PROJECT_003.md) 注册：
它分别绑定原始 PDF/challenge/solution 与 Lake 配置字节、项目依赖 checkout、Comparator
命题核对和 kernel 结果。它不是通用 formal 项目认证，且目前没有上游全项目真实重放 Receipt。
这里的 dependency closure 表示每个 pinned package checkout 已本地核对，而非零依赖；
commit/hash 仍不能独立认证远端 Git tree 或签名。

[Incremental Qualification v0](INCREMENTAL_QUALIFICATION_V0.md) 的 Gate 01 合同将数学/语义
依赖图与构建/验证依赖图分开，并定义 L0–L4 工作等级。独立
[casepack](../casepacks/math-003-incremental-v0/README.md) 只检查结构身份与工作等级预览，
不注册新 Profile，也不允许用局部编译、诊断缓存或发行 CI 替代现有资格合同的完整证据。

## Portable Assurance Bundle

管理员可以把一个 Research Case 只读导出为确定性 ZIP：

```text
GET /api/research-registry/cases/{case_id}/assurance-bundle

research-artifact/
├── artifact.json
├── claims.json
├── provenance.json
├── receipts.json
├── evidence.json
├── verification.json
├── qualification.json
├── reviews.json
├── limitations.json
├── manifest.json
├── payloads/
└── signatures/status.json
```

`manifest.json` 对每个 JSON 文档和 Artifact 原始 payload 保存 SHA-256 与字节长度，并对成员清单
再形成 `bundle_digest`。相同数据库快照会导出相同字节；ZIP 时间戳固定，不把导出时间伪装成研究
事件。当前版本明确标记 `unsigned`：哈希闭包可以发现导出后的改动，但不能冒充发布者签名。
通用离线 verifier 只检查基础设施闭包，不重新裁决数学定理、实验设计或领域事实；这些锁必须由
对应 profile 的领域验证器提供，包中会明确报告 `domain_semantics=not_evaluated_by_bundle_verifier`。

包的校验完全离线，不启动数据库、模型、MCP 或网络：

```bash
aigc-lite verify research-artifact.zip
aigc-lite verify research-artifact/ --require-authorized
```

命令输出 `identity / provenance / reproducibility / evidence_closure / verification /
independence / epistemic_state / authority_state` 状态包，而不是总分。普通 `verify` 只以格式、引用与
摘要闭包决定退出码；`--require-authorized` 要求包中存在仍绑定 current qualification 的有效
AuthorizationGrant，workflow 的 `release_ready` 不再冒充 authority。验证器
会重算 Artifact、Verification Plan、冻结 Execution Input 与 Promotion Gate 摘要；旧版只有
`independent=true`、没有重叠依据的记录会显示为 `undetermined`，不会被升级成独立验证。
导出前还会递归刷新每个 current-use binding；依赖资格已经换版或变 stale 时，Bundle 保存污染后的
状态并阻断 authority，而不是把数据库中尚未惰性刷新的旧 `current` 投影成可执行权。

## Verified Invalidation Decision

撤回公告、失败审查和本地资格失效是不同的事件。第一版仅支持 `openai/math` 的固定 40 位
commit 中的 `history.md`：workspace 管理员调用
`POST /api/qualification/invalidation-notices/verify` 提交 `source_commit`，服务端从固定的
`raw.githubusercontent.com/openai/math/{commit}/history.md` 获取内容，保存带 SHA-256 的 Artifact，
并写入不可变的 `NoticeVerification`。这只核对 HTTPS 来源及该 commit 路径下的实际字节；**不验证
Git tree 签名，也不自动判定公告中的数学结论与本地 ClaimRevision 对应**。

第二次、独立的管理员请求 `POST /api/qualification/invalidation-decisions` 必须指定
`notice_verification_id`、目标 `ClaimRevision` 与当前 semantic hash、作用范围、原因和理由：

```json
{
  "notice_verification_id": "<verified-notice-id>",
  "target_claim_revision_id": "<exact-old-revision-id>",
  "target_claim_semantic_hash": "<64-hex-semantic-hash>",
  "target_scope": "claim_revision",
  "reason_code": "WITHDRAWN_UPSTREAM_CONSTRUCTION",
  "rationale": "Pinned withdrawal notice names the invalid construction.",
  "evidence_artifact_ids": []
}
```

管理员也可将 `RECEIPT_DEFECT` 限定到一个 `receipt`，或将 `PROOF_INVALIDATED` 限定到
`proof_attempt`，后者必须同时指定它实际被选用的 receipt 与 attempt。服务校验同一 workspace、
revision semantic hash、receipt 归属、attempt 在冻结 closure 中且为该 receipt 精确选中或历史上可能选中的证明。
决定和当前 binding 的 `STALE`/`REVOKED` 变更在同一事务中提交；已存在的 current 硬依赖
binding 在该事务中递归标为 `STALE`，资格读取仍会重算依赖状态；仅更换引文不构成硬依赖。
同一 ClaimRevision 的两个 Receipt 若选中了同一个 kernel Attempt，
针对该 Attempt 的决定会使两者的当前使用资格一并失效；选用另一个 Attempt 的新 Receipt 不受牵连。
新 Receipt 发行时冻结被选中的 Attempt ID；迁移对历史 Receipt 从原有 criteria 与 evaluation closure
重建版本化索引，并修正旧版本遗漏的 current binding，而不改写历史 Receipt/Decision。早期
`math.formal.v1` verifier 曾在未改 Profile 版本的情况下改变证书选择顺序；若两个合格 Attempt
复用同一份被选证书，历史冻结数据无法辨明当时实际选了哪一个。该索引会明确标记为
`historical-possible-kernel-attempts.v1` 并保守记录全部可能的 Attempt；任一被正式失效时，
当前使用资格会失效。这可能使歧义历史 Receipt 被保守阻断，但不会把猜测的选择冒充精确来源。
数据库阻止已失效的 Receipt/revision/所选或可能所选 Attempt 重新绑定为 `CURRENT`。Grant 签发与消费在写事务内
再次核对精确 Receipt 的当前绑定；PostgreSQL 将该 Claim 上的失效与消费串行化，已合法消费的历史不
会被后来失效追溯抹去。

历史 QualificationReceipt 保持原判决不变；其是否可用于**现在**的知识检索或授权，应看 binding
与 `GET /api/qualification/claims/{claim_id}/invalidation-decisions`。修订命题是新 revision，
必须有新证据、新评估和显式 Knowledge Admission。普通 `FAILED` review 不能自行撤销资格。
本版仍由管理员人工完成公告到精确 claim 的语义映射；没有自动解析整个撤稿目录，也没有把这两个
新记录纳入离线 Assurance Bundle。
