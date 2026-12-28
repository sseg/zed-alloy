# Alloy Specification for Zed

Support for the [Alloy 6 formal specification language](https://alloytools.org/) in [Zed](https://zed.dev/). This extension is for `.als` models, not Grafana Alloy.

- Syntax highlighting, bracket matching, indentation, comments, and an outline
- Diagnostics, hover, and go to definition through the Alloy language server
- Run and check commands from the gutter or Zed's task picker

Grammar-based editing works without Alloy installed. Language-server features and Analyzer tasks require an installed Alloy CLI.

## Installation

A Zed Extensions catalog release is planned. Until then, clone this repository, open Zed's Extensions view, choose **Install Dev Extension**, and select the cloned directory.

## Alloy setup

Install the Alloy Analyzer **6.2 or later** and ensure its `alloy` launcher is on the PATH available to Zed and its task shell. Check your installation with `alloy version`. The extension starts `alloy lsp`; it does not install Alloy for you. An Alloy JAR alone may not provide the `alloy` launcher.

If the language server does not start, check **zed: open log**. Syntax highlighting and other grammar-based editing features remain available without it. To disable the language server, set `"language_servers": ["!alloy-lsp", "..."]` under the `Alloy` language in Zed settings.

## Run and check

Click the gutter button beside a top-level `run` or `check`. Named commands run directly; anonymous commands open a terminal prompt to select an index. You can also use **task: spawn** to list commands or run **Alloy: Run or check command**. Press Enter at the index prompt to cancel. Tasks save edited buffers before running.

Results are written to a fresh temporary directory, whose path is printed in the terminal. It contains `receipt.json` and any XML instances and is not automatically removed.

A gutter checkmark means the task process completed, **not** that an Alloy property passed or an `expect` clause matched. Read the terminal output: `SAT` for a `run` means an instance was found; `SAT` for a `check` means a counterexample was found. `UNSAT` means none was found within the analysis bounds.

Alloy's name selector can run multiple commands with the same name. A stale selector that runs nothing is reported as an error. With command-level `implies`, Alloy 6.2's listing and execution can refer to different parts of the command. Some Java versions also print native-access warnings from the Alloy launcher.

You can bind the index-picker task in your Zed keymap (**zed: open keymap**), choosing a shortcut that does not conflict with your existing bindings:

```json
[
  {
    "context": "Workspace",
    "bindings": {
      "alt-shift-a": ["task::Spawn", { "task_name": "Alloy: Run or check command" }]
    }
  }
]
```

## Development

Zed fetches the grammar revision pinned in `extension.toml`, not uncommitted grammar changes. After changing the grammar, publish a revision containing the generated parser and update the pin. See [grammar/README.md](grammar/README.md) for grammar development, tests, and upstream references.

Run the grammar corpus with Tree-sitter CLI 0.25.3:

```sh
cd grammar
tree-sitter test
```

From the repository root, run the integration tests:

```sh
python3 -B grammar/test/test_queries.py
python3 -B grammar/test/test_lsp.py
python3 -B grammar/test/test_tasks.py
```

The query tests require Tree-sitter CLI 0.25.3, or a cached npm copy. The LSP and task tests require Alloy 6.2 or later on PATH. These tests do not replace manual testing in Zed.

## License

[MIT](LICENSE), copyright Steven Seguin. Grammar source references and notices are documented in [grammar/README.md](grammar/README.md).
