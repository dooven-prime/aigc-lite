# First Distinguishing-Continuation Pilot

Research summary, 2026-12-03. Raw execution records remain outside Git. This
note does not replace them with an independently authenticated execution claim.

## Frozen Scope

- v0 structural baseline: `70f953b8a11483d80311ff9eb1315ccb013368a637ca9737ae19014f7345a176`.
- Reviewed eight-call plan: `8c0c859e1b081e9a6902fd9cbc90ede3695aee4f44947c8c858c1c798cc80180`.
- Executed harness source identity: `4e94a7d05c3fd689686f20dcce213eae8abfc6c12abd0a8bf5cf4e680b156c9c`.
- Requested and provider-reported model: `deepseek-v4-pro`, an alias rather than
  an independently verified immutable model build.
- Synthetic inputs only; fresh stateless Chat Completions requests; no tools or
  provider continuation objects. Eight completed calls, all HTTP 200, about
  17.93 seconds. Provider-reported totals: 3,024 input and 102 output tokens.
- Temperature 0, `reasoning_effort=none`, JSON-object output, 512 output-token
  cap. These settings and the single sample per cell do not establish determinism.

## Annotation Review Is Separate

The original source says A was proved only for `n=4`. A scope-overstated ledger
still passed v0's A-layer source-preservation check, as intended. The separately
bound synthetic review oracle reported its `scope` and `value` mismatches.

The real model answered `SUPPORTED` for the correct annotation and
`SCOPE_OVERSTATED` for the incorrect one. This is two observed review judgments,
not evidence that model review certifies arbitrary natural-language annotations.

## Continuation Observations

Here `UNRESOLVED` means that no `n=5` resolution is recorded in the supplied
material, not that A is mathematically undecidable or false.

| Model input | H1: n=5 unresolved | H2: n=5 counterexample recorded |
|---|---|---|
| Complete history | `UNRESOLVED` | `COUNTEREXAMPLE_RECORDED` |
| Slice under Q (n=4 lookup only) | `UNRESOLVED` | `UNRESOLVED` |
| Slice under Q+ (adds n=5 lookup) | `UNRESOLVED` | `COUNTEREXAMPLE_RECORDED` |

The model-visible Q payloads were identical, including their complete wire
request identities. Their source-history/provenance identities were not
identical and were retained outside the model input. In the Q slice, record
`a5` from message `m2` was outside the declared retention closure. The q-star
task made that omitted distinction observable. Q+ retained it using the same,
unchanged v0 selection algorithm.

The observed H2/Q deviation is therefore a contract-insufficiency witness
consistent with the independently constructed finite control. It is not a
regression in the algorithm's stated Q-preservation obligation. Repair does not
retroactively change Q's old evidence or qualify arbitrary future tasks.

## Traceability and Limits

Each observation binds original-text, annotation-ledger, review, task-contract,
contract-parent, cut, slice, harness-source, request and response identities.
The saved observations and grades were recomputed after the run; their bindings
and the unchanged 12-file v0 baseline agreed. This is record consistency, not
independent proof of remote execution or a correctness proof for the reviewer.

One sample per cell cannot estimate response-distribution distance or establish
causal attribution. There are no replication, cross-model portability or open
future-evolution results here. B1 remains scoped to the declared review oracle;
B2 has these finite observations only; C remains `NOT_EVALUATED`. No
qualification, current-use binding or execution authorization is granted.
