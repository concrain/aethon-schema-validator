# Graph Report - schema-validator  (2026-06-14)

## Corpus Check
- 15 files · ~4,464 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 233 nodes · 310 edges · 17 communities (16 shown, 1 thin omitted)
- Extraction: 74% EXTRACTED · 26% INFERRED · 0% AMBIGUOUS · INFERRED: 81 edges (avg confidence: 0.72)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6b166a30`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]
- [[_COMMUNITY_Community 4|Community 4]]
- [[_COMMUNITY_Community 5|Community 5]]
- [[_COMMUNITY_Community 6|Community 6]]
- [[_COMMUNITY_Community 7|Community 7]]
- [[_COMMUNITY_Community 8|Community 8]]
- [[_COMMUNITY_Community 9|Community 9]]
- [[_COMMUNITY_Community 10|Community 10]]
- [[_COMMUNITY_Community 11|Community 11]]
- [[_COMMUNITY_Community 12|Community 12]]
- [[_COMMUNITY_Community 13|Community 13]]
- [[_COMMUNITY_Community 14|Community 14]]
- [[_COMMUNITY_Community 15|Community 15]]

## God Nodes (most connected - your core abstractions)
1. `SchemaNotFoundError` - 20 edges
2. `validate()` - 16 edges
3. `load_schema()` - 16 edges
4. `SchemaParseError` - 15 edges
5. `validate_file()` - 12 edges
6. `ValidationResult` - 11 edges
7. `load_schema_by_name()` - 11 edges
8. `TestValidationResult` - 10 edges
9. `TestLoadSchemaByName` - 9 edges
10. `TestValidate` - 9 edges

## Surprising Connections (you probably didn't know these)
- `TestLoadSchema` --uses--> `SchemaNotFoundError`  [INFERRED]
  tests/test_loader.py → src/aethon_schema_validator/models.py
- `TestLoadSchema` --uses--> `SchemaParseError`  [INFERRED]
  tests/test_loader.py → src/aethon_schema_validator/models.py
- `TestLoadSchemaByName` --uses--> `SchemaNotFoundError`  [INFERRED]
  tests/test_loader.py → src/aethon_schema_validator/models.py
- `TestLoadSchemaByName` --uses--> `SchemaParseError`  [INFERRED]
  tests/test_loader.py → src/aethon_schema_validator/models.py
- `TestLoadSchemaFixture` --uses--> `SchemaNotFoundError`  [INFERRED]
  tests/test_loader.py → src/aethon_schema_validator/models.py

## Communities (17 total, 1 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.08
Nodes (21): Validate *data* against a schema loaded from *schema_path*.      Combines :func:, validate_file(), _clear_cache(), Tests for aethon_schema_validator.validator., validate_file() tests., Loads schema from file and validates., Reports errors when data does not conform., Raises SchemaNotFoundError for a non-existent file. (+13 more)

### Community 1 - "Community 1"
Cohesion: 0.1
Nodes (18): Data models for schema validation results and errors.  Defines the core types re, Raised when a schema file cannot be located on disk.      Args:         path: Th, Raised when a schema file contains invalid JSON.      Args:         path: The fi, SchemaNotFoundError, SchemaParseError, FileNotFoundError, Tests for aethon_schema_validator.models., SchemaNotFoundError behaviour. (+10 more)

### Community 2 - "Community 2"
Cohesion: 0.09
Nodes (20): _discover_schemas(), Contract tests — validate every schema.json across the aethon schemas tree.  Dis, Contract tests for every schema.json in the repo., The schema file contains valid JSON., load_schema() successfully loads and caches the schema., A known-good payload validates successfully., A known-bad payload fails validation with at least one error., An empty dict fails when the schema has required fields. (+12 more)

### Community 3 - "Community 3"
Cohesion: 0.13
Nodes (13): _format_error(), Schema validation — validate data dicts against JSON Schemas.  Three entry point, Format a single jsonschema ValidationError into a readable string.      Args:, Validate *data* against a JSON Schema dict.      Uses ``Draft202012Validator`` (, validate(), Returns valid=True for conforming data., Reports missing required fields., Reports type mismatches. (+5 more)

### Community 4 - "Community 4"
Cohesion: 0.11
Nodes (15): clear_cache(), Discard all cached schemas.      Useful in tests or after modifying schema files, _clear_cache(), Reset the loader cache before each test., _clear_cache(), Tests for aethon_schema_validator.loader., Tests using the on-disk fixture schema., Loads the fixture schema from tests/fixtures/. (+7 more)

### Community 5 - "Community 5"
Cohesion: 0.14
Nodes (12): load_schema_by_name(), Schema loader — reads JSON Schema files from disk with caching.  Provides two en, Return the schemas directory from the explicit arg or env var.      Args:, Resolve and load a schema by logical name and version.      The schema path is `, _resolve_schemas_dir(), Falls back to AETHON_SCHEMAS_DIR when schemas_dir is None., SchemaNotFoundError when neither arg nor env var is set., load_schema_by_name() tests. (+4 more)

### Community 6 - "Community 6"
Cohesion: 0.2
Nodes (9): Outcome of validating data against a JSON Schema.      Args:         valid: Whet, ValidationResult, ValidationResult dataclass behaviour., A valid result has empty errors and no schema_id., An invalid result carries error messages., schema_id is stored when provided., ValidationResult is immutable., Two results with the same fields are equal (dataclass default). (+1 more)

### Community 7 - "Community 7"
Cohesion: 0.21
Nodes (8): load_schema(), Load a JSON Schema from *path* and return the parsed dict.      Results are cach, Loads and parses a valid JSON Schema file., SchemaNotFoundError for a non-existent path., SchemaParseError for a file with broken JSON., Second call returns the same object (cache hit)., After clear_cache(), the schema is re-read from disk., TestLoadSchema

### Community 8 - "Community 8"
Cohesion: 0.15
Nodes (12): aethon-schema-validator, code:toml (# pixi.toml), code:python (from aethon_schema_validator import validate, ValidationErro), code:mermaid (graph TD), Configuration, Dependency graph, Error handling, Install (+4 more)

### Community 9 - "Community 9"
Cohesion: 0.21
Nodes (8): Validate *data* against a schema resolved by name and version.      Combines :fu, validate_by_name(), validate_by_name() tests., Resolves schema by name and validates., Reports errors via named schema resolution., Raises SchemaNotFoundError for unknown name., Resolves schemas_dir from AETHON_SCHEMAS_DIR env var., TestValidateByName

### Community 10 - "Community 10"
Cohesion: 0.2
Nodes (6): Quality gate tests — enforce code health invariants.  These tests guard against, Quality checks applied to every source file., No TODO/FIXME/HACK/XXX markers in production code., No bare print() calls in production code., Every source module has a module-level docstring., TestQualityGates

### Community 11 - "Community 11"
Cohesion: 0.2
Nodes (9): Isolation test — verify package has zero aethon sibling dependencies.  Story 2-4, Production code must not import any aethon-* sibling packages., pyproject.toml must not depend on any aethon-* packages., pixi.toml must not depend on any aethon-* packages (except self)., Verify the package only depends on stdlib + jsonschema (no aethon siblings)., test_no_aethon_deps_in_pixi(), test_no_aethon_deps_in_pyproject(), test_no_aethon_sibling_imports() (+1 more)

### Community 12 - "Community 12"
Cohesion: 0.25
Nodes (7): Smoke tests — package imports, version string, and public API surface., Version is a non-empty string., All 9 public symbols are in __all__ and importable., Package is importable., test_all_public_symbols_exported(), test_import(), test_version()

### Community 13 - "Community 13"
Cohesion: 0.5
Nodes (3): fixtures_dir(), Shared fixtures for aethon-schema-validator tests., Return the path to the tests/fixtures directory.

### Community 14 - "Community 14"
Cohesion: 0.5
Nodes (3): [0.1.0] — 2026-06-14, Added, Changelog

## Knowledge Gaps
- **113 isolated node(s):** `Shared fixtures for aethon-schema-validator tests.`, `Return the path to the tests/fixtures directory.`, `Quality gate tests — enforce code health invariants.  These tests guard against`, `Quality checks applied to every source file.`, `No TODO/FIXME/HACK/XXX markers in production code.` (+108 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `SchemaNotFoundError` connect `Community 1` to `Community 0`, `Community 3`, `Community 4`, `Community 5`, `Community 6`, `Community 7`, `Community 9`?**
  _High betweenness centrality (0.196) - this node is a cross-community bridge._
- **Why does `load_schema()` connect `Community 7` to `Community 0`, `Community 1`, `Community 2`, `Community 4`, `Community 5`?**
  _High betweenness centrality (0.164) - this node is a cross-community bridge._
- **Why does `validate()` connect `Community 3` to `Community 0`, `Community 9`, `Community 2`, `Community 6`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `SchemaNotFoundError` (e.g. with `TestLoadSchema` and `TestLoadSchemaByName`) actually correct?**
  _`SchemaNotFoundError` has 16 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `validate()` (e.g. with `.test_good_payload_passes()` and `.test_bad_payload_fails()`) actually correct?**
  _`validate()` has 11 INFERRED edges - model-reasoned connections that need verification._
- **Are the 13 inferred relationships involving `load_schema()` (e.g. with `.test_loads_valid_schema()` and `.test_missing_file_raises()`) actually correct?**
  _`load_schema()` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Are the 11 inferred relationships involving `SchemaParseError` (e.g. with `TestLoadSchema` and `TestLoadSchemaByName`) actually correct?**
  _`SchemaParseError` has 11 INFERRED edges - model-reasoned connections that need verification._