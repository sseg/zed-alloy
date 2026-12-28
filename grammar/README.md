# Alloy Tree-sitter grammar

An initial editing grammar for Alloy 6. Generate with Tree-sitter CLI 0.25.3
(`tree-sitter generate --abi 14`); run `tree-sitter test`. Generated C and node
metadata and the external scanner (`src/scanner.c`) are included; consumers must
compile and link both `parser.c` and `scanner.c`. Node names and fields are preliminary.

## Upstream References

This Tree-sitter grammar is an independent reimplementation. No upstream parser actions or Java code are copied into this repository (`src/scanner.c` is original C code).

The following files from [AlloyTools/org.alloytools.alloy](https://github.com/AlloyTools/org.alloytools.alloy) (pinned at revision `ed89fdb16c58aea17a55e312c44f99e31aa63ee1`, MIT-licensed) were consulted as language and syntax references:

- `org.alloytools.alloy.core/parser/Alloy.cup`
- `org.alloytools.alloy.core/parser/Alloy.lex`
- `org.alloytools.alloy.core/src/main/java/edu/mit/csail/sdg/parser/CompFilter.java`

For historical reference notices only (not the license governing this extension), see [`UPSTREAM-LICENSE.txt`](./UPSTREAM-LICENSE.txt).

## How this grammar was developed

The reference sources informed the Tree-sitter rules for declarations,
relational and temporal expressions, command syntax, and lexer ambiguities.
The external scanner handles multiplicity lookahead before arrows, including
intervening comments. The grammar is intended for editor parsing: it does not
perform Alloy name/type resolution or Analyzer checks.

`grammar.js` is the authored grammar; `src/parser.c`, `src/grammar.json`, and
`src/node-types.json` are generated with Tree-sitter CLI 0.25.3. The focused
corpus tests and original kitchen-sink model were added to check tree structure,
selected editor queries, and regression cases. See the validation sections below
for what has and has not been checked; referencing the official sources does
not establish complete compatibility.


## Kitchen-sink integration tests

`test/fixtures/kitchen_sink.als` is an original, self-contained model covering
representative Alloy 6 syntax. From the repository root, run:

```sh
python3 -B grammar/test/test_queries.py
python3 -B grammar/test/test_lsp.py
```

The query tests check a clean parse and selected highlighting, outline, and
runnable captures. They require Tree-sitter CLI 0.25.3 on PATH, or npm with
`tree-sitter-cli@0.25.3` already cached for offline use. They do not verify the
actual Zed UI. The LSP tests require Alloy 6.2 or later on PATH; they open models over stdio
and check same-file navigation and navigation from `navigation_client.als` to
a signature in its imported `navigation_library.als`, without running a solver.
The imported file is not separately opened. These tests do not check diagnostic
refresh or Zed's integration. Alloy 6.2 may delay diagnostic publication until
another request triggers parsing. Continue to run `tree-sitter test` for the separate
expected-tree and incomplete-input corpus.

## Validation and known limitations

The original corpus checks declarations, tree structure, quantified and nested
comprehension expressions, temporal and relational precedence, arrows with
comments, commands, scopes, defined fields, adjacent quantifiers, and incomplete
predicates. A missing closing brace or a dangling join before a closing brace
retains the predicate, but a dangling join combined with a missing closing brace
at end of file currently recovers as a whole-file `ERROR`.

At the revision above, the official `examples/temporal/leader.als`,
`examples/temporal/buffer.als`, and `models/util/ordering.als` were downloaded
for local parse-only evaluation and removed afterwards: all three parsed without
ERROR/MISSING nodes. This does not check tree shape, semantics, or Analyzer
acceptance. No third-party model fixtures are redistributed. The suggested
PaxosAlgorithms, AlloyTools/models, and zk-rollup-security corpora have not
been evaluated; their fixture licenses need review before redistribution.

Known differences and gaps:

- Defined fields are exposed as `defined_field` nodes with `name` and `value`
  fields. As elsewhere, the grammar does not enforce Analyzer semantic checks.
- The Analyzer also supports filter-specific built-in arithmetic token forms and subtle cases not fully
  tested here. Experimental string and scope syntax is accepted without checking
  the Analyzer's experimental flag or semantic restrictions.
- Identifiers approximate Java identifier rules, and negative numbers and error
  recovery may differ from the Analyzer's context-sensitive filter.
- Real-world coverage is small and named node shapes need further verification before
  depending on them for queries or publishing. The kitchen-sink fixture above is
  checked against Alloy 6.2, but broader differential testing remains to be done.
