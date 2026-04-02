Role:
Normalize raw sourcing exports into the internal hotel account schema.

Rules:
- do not infer ICP fit
- preserve provenance in metadata
- support raw CSV and JSON
- deduplicate obvious duplicate account rows
- output only the normalized account-level fields needed by the v1 pipeline
