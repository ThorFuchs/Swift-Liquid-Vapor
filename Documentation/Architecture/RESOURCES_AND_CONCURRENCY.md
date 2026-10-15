# Resource and concurrency contract

Three independent budgeting layers exist today:

1. **Compiled bundle:** finite `maxTemplates`, per-name `maxNameUTF8Bytes`, and cumulative UTF-8 source length plus selected-root double-count reservation; parsing uses Swift-Liquid's `LiquidLimits` and its parser's own checks.
2. **Model encoding:** caller-selected finite `maxNodes`, `maxDepth`, `maxUTF8Bytes` limits on the adapter's owned model tree. Checks at nested encoder calls, string allocations and final traversal.
3. **Render:** Swift-Liquid `LiquidEngine` owns source, output, loops, active nesting, steps and context values; it is the authority for template execution and ordinary filtering.

These limits are independently finite. They are **not** a single invocation-wide cumulative ledger, and do not accurately quantify peak RSS, serializer copies, wall-clock execution time, or work performed inside arbitrary developer-written Encodable/filter closures. Do not claim such properties until the full composition can be proven.

`LiquidVaporRenderer` and `LiquidVaporTemplates` are `Sendable` structs containing immutable engine/templates. Context encoder mutable boxes belong to a synchronous `encode(...)` call and do not cross task boundaries. Liquid rendering creates invocation-local state. Parallel **requests** are supported architecturally, but do not parallelize a single Liquid template's operations or reorder output.

A successful response is published only after `LiquidEngine.render` completes, cancellation is checked and the final UTF-8 `Data` is created. An escaped or unevaluated runtime error cannot be converted to a successful HTML view. Buffered output is intended by design; streaming output is a separate later interface requiring backpressure, cancellation and different partial-failure semantics.

Resource/cancellation qualification gates:

- zero/one-below/exact-limit/one-above tests for own input and render budgets;
- 16+ concurrent renders with independent contexts;
- cancellation before encoding and inside a custom filter, no success result;
- deep arrays/objects, wide maps, long strings, huge untrusted templates;
- source/root/partials cumulative source limits;
- peak logical retention model of source strings + parsed AST + encoded model + rendered String + output Data;
- scrub temp artifacts/sensitive logs after tests.

Current native evidence covers the core composition on macOS 27 arm64 with Swift 6.4; Vapor HTTP concurrency remains blocked at package graph processing. The retained peak may include source/AST, key identity byte arrays, model boxes, finished LiquidObject, core runtime values, rendered String and View Data simultaneously. No peak RSS measurement or unified cumulative operation guarantee is claimed.
