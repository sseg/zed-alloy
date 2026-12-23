# Zed Alloy extension plan

## Goal and decisions

Build a public Zed extension for the **Alloy 6 formal specification language** and `.als` files. The initial release is an editing extension with a practical, terminal-based Analyzer workflow (Option B). It must provide a useful Tree-sitter editing experience even when Alloy is not installed.

- Create a new Tree-sitter grammar, using the official Alloy sources as primary references rather than adopting an existing third-party grammar.
- Treat an `alloy` executable on `PATH` as optional. Missing Analyzer tooling must not impair editing; attempted execution should fail with actionable guidance.
- Target the latest Zed for now. Prepare for public catalog publication; the user will later create `https://github.com/sseg/zed-alloy`.
- The project uses Jujutsu with a colocated Git repository. Use `jj --no-pager` for Jujutsu commands. Do not create commits, branches, or remotes without explicit authorization.
- Use the user-installed Alloy 6.2+ CLI's `alloy lsp` as the primary language server. Tree-sitter editing must remain available without Java or Alloy; no Analyzer or server is downloaded automatically.
- Rich embedded instance/trace visualization is out of scope for the initial release. Zed's documented extension API does not appear to provide a general custom webview or panel API; reassess if the API changes.

## References

- [Zed extension development](https://zed.dev/docs/extensions/developing-extensions)
- [Zed language extensions and grammar registration](https://zed.dev/docs/extensions/languages)
- [Zed tasks and runnable bindings](https://zed.dev/docs/tasks)
- [Zed publishing prerequisites](https://zed.dev/docs/extensions/publishing/prerequisites)
- [Official Alloy CUP parser](https://github.com/AlloyTools/org.alloytools.alloy/blob/master/org.alloytools.alloy.core/parser/Alloy.cup)
- [Official Alloy lexer](https://github.com/AlloyTools/org.alloytools.alloy/blob/master/org.alloytools.alloy.core/parser/Alloy.lex)
- The CUP source warns that parsing also depends on `CompFilter.java`; locate and examine the corresponding file at the same upstream revision.
- Model corpus candidates: [PaxosAlgorithms](https://github.com/soaresCecilia/PaxosAlgorithms), [AlloyTools/models](https://github.com/AlloyTools/models), and [zk-rollup-security](https://github.com/StefanosChaliasos/zk-rollup-security). Check each repository's license before copying or redistributing fixtures; external checkout-based testing or original minimal cases are alternatives.
- Prior art: [s-arash VS Code Alloy extension](https://github.com/s-arash/VSCodeAlloyExtension) and [DongyuZhao syntax extension](https://github.com/DongyuZhao/vscode-alloy). These are inspiration, not dependencies.

## Implementation stages

### 1. Establish development and distribution architecture

1. Inspect the available local versions of Zed, Tree-sitter tooling, Node, Rust, Java, and `alloy`; do not assume any are installed or install anything without the necessary permissions.
2. Pin and record an upstream Alloy source revision and identify the appropriate Alloy 6 release behavior. Review the lexer, CUP parser, and token filter together, including precedence, temporal operators, scopes, comments, and ambiguities.
3. Determine a practical grammar layout for local Zed development and a publishable configuration. Zed documents grammar registration by Git repository and revision and permits `file://` repositories for local development. Verify whether a grammar inside this extension repository can be registered in a supported layout; otherwise plan a separate publicly accessible grammar repository. Do not assume the future remote exists or create nested repository metadata without permission.
4. Review source and fixture licensing and preserve applicable notices. The linked CUP and lexer files contain MIT permission notices, while the upstream root license file includes a warning that its Apache text is not yet valid; resolve applicable obligations rather than assuming the root file settles them. Select the extension's own license with the user before publication.
5. Check the current Zed extension catalog for a unique, descriptive ID; Grafana Alloy is a different language and may cause naming confusion. The intended GitHub repository name is `zed-alloy`, not necessarily the catalog ID.

### 2. Build and validate the new Tree-sitter grammar

1. Implement an Alloy 6 grammar with useful, stable named nodes and fields for declarations, expressions, modules/imports, command scopes, and `run`/`check`. Translate behavior, not Java parser actions, and account for the token filter's disambiguation.
2. Cover relational and temporal operators, precedence and associativity, quantifiers, multiplicities, comprehensions, signatures and fields, facts, predicates, functions, assertions, comments, literals, and incomplete editor input.
3. Add targeted Tree-sitter corpus tests, including expected tree structure—not just parse success. Include nested comprehensions, ambiguous quantifiers/multiplicities, temporal operators and primes, command variants, scopes, imports, malformed/incomplete input, and comment boundaries.
4. Evaluate against representative real-world Alloy 6 models, including the supplied repositories when available. Record upstream revision, file selection, failures, and any licensing limitations. Distinguish syntactic acceptance from semantic correctness and from correct tree shape.
5. Compare representative valid and invalid cases against the official Analyzer where available. Document any deliberate grammar differences, unsupported features, and error-recovery tradeoffs.

### 3. Implement Zed language support

1. Add the extension manifest and Alloy language configuration, registering `.als` and a tested grammar revision. Avoid Rust code unless required by an approved extension capability.
2. Provide and test queries/configuration for syntax highlighting, comments, brackets/autoclosing, indentation, and an outline of useful Alloy declarations. Investigate Markdown fenced-code highlighting and include it if it works reliably with Zed's injection/language resolution.
3. Install as a Zed dev extension and manually check behavior with Alloy installed and absent. Confirm incomplete code remains usable and the extension does not start or download a language server.
4. Document installation, supported features, known limitations, and development/test instructions.

### 4. Analyzer task and runnable feasibility spike

1. Establish the actual interface of user-installed `alloy` commands: available versions/distributions, subcommands and flags, selecting named or unnamed `run`/`check` commands, output, exit codes, paths with spaces, and imports/working-directory behavior. Do not invent a CLI invocation or assume the Analyzer JAR automatically provides an `alloy` executable.
2. Check Zed's support for language-provided task templates and Tree-sitter `runnables.scm`, including how tagged tasks receive command context and how missing executables are reported.
3. Prefer a tested inline `run`/`check` affordance when command selection is reliable. Otherwise provide a tested whole-file task if supported, or document a manual user-configured task and explicitly report the limitation. Do not claim functionality that has not been demonstrated.
4. Require an actionable error when `alloy` is absent. Avoid automatically downloading executables or modifying user files. Confirm buffer-save behavior, working directory, path handling, and cancellation/rerun behavior.
5. Present output in Zed's terminal; do not promise embedded visualizations or parsed editor diagnostics. Investigate an external Analyzer/visualizer handoff only if supported by the installed CLI and within scope.

### 5. Validate and prepare publication

1. Run grammar corpus and query tests and any relevant automated checks. Record commands and results, including unavailable dependencies or failures.
2. Manually test the dev extension in current Zed: file recognition; representative Alloy 6 syntax, editing, outline, and Markdown where supported; and task behavior with and without `alloy`.
3. Review current catalog rules, supported grammar hosting, manifest metadata, license notices, documentation, and the exact revision to be submitted. Zed requires manual testing of the submitted revision; platform-specific checks should reflect the actual functionality and current catalog rules rather than assumed requirements.
4. Ask the user to establish the public repository and supply author/organization and license details when needed. Do not publish or create remotes without permission.

## Acceptance criteria

- An `.als` file is recognized and has useful Alloy 6 syntax highlighting and basic editing features without `alloy` or any LSP installed.
- The new grammar has automated tests for syntax, tree structure, ambiguity, temporal features, and incomplete code, plus documented real-world corpus evaluation.
- The Analyzer workflow either works against a verified `alloy` CLI with clear missing-tool guidance, or its technical limitation and documented fallback are explicitly reported before release. Inline command execution is a goal, not a promise before the spike.
- A current Zed dev-extension smoke test is performed and documented; no unrun validation is reported as passing.
- Publication prerequisites, source attribution, grammar hosting, and remaining user decisions are documented.

## Future work, not required for the first release

- Validate the user-installed Alloy 6.2+ language server in Zed, including diagnostics, navigation, missing-tool behavior, and unsaved edits. Direct protocol tests show diagnostics may be published only when another request triggers parsing.
- Investigate richer result inspection, trace navigation, external visualization, and any future Zed UI capabilities as a separate design and feasibility project.
