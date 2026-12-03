# Math 003 Incremental Qualification v0

Gate 01 contract-only casepack for the frozen zeta `7/8` case. It uses the
standard library, installs separately and has no `app` dependency, HTTP/MCP
route, database writes, executor or automatic profile registration. The core
wheel does not include it. Importing or running it changes no qualification,
knowledge-use binding or execution authorization.

The [normative contract](CONTRACT.md) fixes the acceptance predicate and the
seam for future work. Its machine-readable counterpart is packaged as
`aigc_lite_casepacks.math_003_incremental_v0/contract-v0.json`. The existing
`math.formal.project.v2` remains unchanged; cache-assisted profile/policy names
are reserved only, not registered or compatible with its cold-build receipt.

## Run

From the repository root:

```bash
python -m pip install -e ./casepacks/math-003-incremental-v0
python -m aigc_lite_casepacks.math_003_incremental_v0
python -m pytest -q casepacks/math-003-incremental-v0/tests
python -m ruff check casepacks/math-003-incremental-v0/src casepacks/math-003-incremental-v0/tests
```

The module command reports `CONTRACT_ONLY`, the packaged contract identity,
all Python checker-source identities, and the actually loaded Python version.
It performs no Lean build or cache/receipt admission. Those reported hashes
are not authentication: an approved caller must pin the checker, contract and
execution environment from outside candidate inputs.

After building and installing the wheel into a fresh environment, run
`python -I /absolute/path/to/casepacks/math-003-incremental-v0/smoke_installed.py`
from outside the checkout. It checks installed metadata/origin, packaged
contract identity, rejection of an invalid graph, and absence of host imports.
The same smoke also works with `python -I -O`; contract checks use exceptions,
not Python assertions. This is a packaging/control smoke, not execution proof.

## Helpers

Versioned API module: `aigc_lite_casepacks.math_003_incremental_v0.contract`.

| Helper | What it checks | What it does not check |
|---|---|---|
| `graph_identity` | Separate graph types, bounded typed inventories, revisions, references, cycles and canonical identity | Mathematical meaning or dependency completeness |
| `correspondence_identity` | Both current graph identities, exact obligation coverage and declaration/context/evidence references | Truth or authenticity of supplied mapping evidence |
| `level_plan` | Work-level floors and impact preview for an externally classified change | Actual change classification, evidence reuse, execution or qualification |
| `check_resource_limits` | Positive finite numeric limits against declared capacity and policy | Actual host capacity, sandbox enforcement or permission to launch |

Every helper requires an externally expected contract SHA-256. Graph lists are
order-independent after normalization; node ids and edges cannot repeat.
Graph A and Graph B never share an untyped hash domain. This v0 correspondence
has exactly one subject claim and maps only the frozen declaration; a broader
case needs a new contract. Unchanged declaration text alone does not justify
the `proof_source` change classification.

## Acceptance Scope

Tests are synthetic structural and policy controls. They are not proof that
a domain function ran, a cache was produced safely, or Challenge preceded
Solution. Operational negative controls are fixed in `contract-v0.json` and
must run against the Gate 02/03 executor and receipt verifier before reuse is
eligible. No such verifier is delivered here. Diagnostic caches v1/v2 retain
their historical identities and `qualification_use="forbidden"`.

The root compatibility test checks the unchanged source allowlist and cold
profile identity. A dedicated CI job runs this optional package's tests,
because the core `tests/` command does not discover casepack-local tests.
