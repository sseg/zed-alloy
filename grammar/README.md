# Alloy Tree-sitter grammar

An initial editing grammar for Alloy 6. Generate with Tree-sitter CLI 0.25.3
(`tree-sitter generate --abi 14`); run `tree-sitter test`. Generated C and node
metadata and the external scanner (`src/scanner.c`) are included; consumers must
compile and link both `parser.c` and `scanner.c`. Node names and fields are preliminary.

## How this grammar was developed

This is an independently implemented Tree-sitter grammar targeting the **Alloy 6
specification language**. Its primary references were the official AlloyTools
parser sources at revision
[`ed89fdb16c58aea17a55e312c44f99e31aa63ee1`](https://github.com/AlloyTools/org.alloytools.alloy/tree/ed89fdb16c58aea17a55e312c44f99e31aa63ee1):

- [`Alloy.cup`](https://github.com/AlloyTools/org.alloytools.alloy/blob/ed89fdb16c58aea17a55e312c44f99e31aa63ee1/org.alloytools.alloy.core/parser/Alloy.cup), the CUP parser grammar.
- [`Alloy.lex`](https://github.com/AlloyTools/org.alloytools.alloy/blob/ed89fdb16c58aea17a55e312c44f99e31aa63ee1/org.alloytools.alloy.core/parser/Alloy.lex), the lexer and token definitions.
- [`CompFilter.java`](https://github.com/AlloyTools/org.alloytools.alloy/blob/ed89fdb16c58aea17a55e312c44f99e31aa63ee1/org.alloytools.alloy.core/src/main/java/edu/mit/csail/sdg/parser/CompFilter.java), which transforms tokens before the CUP parser sees them.

We used these sources to inform the Tree-sitter rules, including declarations,
relational and temporal expressions, command syntax, and lexer ambiguities;
the Java parser actions are not used by Tree-sitter. The custom external scanner
in `src/scanner.c` handles multiplicity lookahead before arrows, including
intervening comments. It is part of this Tree-sitter implementation, not a copy
of the upstream Java filter. The grammar is intended for editor parsing: it does
not perform Alloy name/type resolution or Analyzer checks.

`grammar.js` is the authored grammar; `src/parser.c`, `src/grammar.json`, and
`src/node-types.json` are generated with Tree-sitter CLI 0.25.3. The focused
corpus tests and original kitchen-sink model were added to check tree structure,
selected editor queries, and regression cases. See the validation sections below
for what has and has not been checked; referencing the official sources does
not establish complete compatibility.

### Upstream notices

The upstream parser and lexer files retain an "Alloy Analyzer 4" copyright
heading even though the pinned sources include Alloy 6 temporal additions.
`Alloy.cup` and `Alloy.lex` carry Felix Chang's 2006–2008 notice;
`CompFilter.java` carries his 2006–2009 notice. Both notices and their MIT
permission text are reproduced in [UPSTREAM-LICENSE.txt](UPSTREAM-LICENSE.txt).
We retain them as attribution for the source material consulted. That file is
not a license selection for this extension. The upstream repository's
[license file at the pinned revision](https://github.com/AlloyTools/org.alloytools.alloy/blob/ed89fdb16c58aea17a55e312c44f99e31aa63ee1/LICENSE)
states that the Apache text below its warning is not yet valid and that the code
is currently under the MIT license. Review applicable notices and choose the
extension's own license before publication.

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
actual Zed UI. The LSP test requires Alloy 6.2 or later on PATH; it opens the
model over stdio and checks one same-file go-to-definition response without
running a solver. It does not test cross-file imports, diagnostic refresh, or
Zed's integration. Continue to run `tree-sitter test` for the separate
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
