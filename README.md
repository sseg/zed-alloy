# Alloy Specification for Zed

A Zed extension in development for the **Alloy 6 formal specification language** and `.als` files. This is not Grafana Alloy.

It provides grammar-based highlighting, bracket matching, indentation, comment toggling and an outline, plus optional language-server integration, Analyzer tasks and experimental command gutters.

## Installation and release status

A Zed Extensions catalog release is planned, not available from this repository as a confirmed published release. Once published, search for **Alloy Specification** in Zed's Extensions view and install it there.

The repository is currently private. The manifest fetches the grammar from a pinned revision over SSH, so development installation requires GitHub access to the repository and working SSH authentication. Before catalog publication, the repository must be public and the grammar URL must use public HTTPS.

### Development installation

1. Clone this repository locally. Zed fetches the grammar revision pinned in `extension.toml`, not uncommitted grammar changes. After changing the grammar, publish a revision containing the generated parser and update the pin to that revision.
2. In Zed, open the Extensions view, choose **Install Dev Extension**, and select the local repository directory.
3. Open an `.als` file to try the editing features. If installation fails, use **zed: open log** for details.

See [Zed's extension development documentation](https://zed.dev/docs/extensions/developing-extensions) and [language extension documentation](https://zed.dev/docs/extensions/languages).

The grammar is an independent Alloy 6 Tree-sitter implementation based on the official parser sources. It is preliminary: see [grammar/README.md](grammar/README.md) for validation, attribution, and known parsing and error-recovery limitations. Basic editing support works without Java, Alloy, or a language server. Markdown highlighting has not yet been verified.

## Alloy language server

For language-server features, install the Alloy specification-language Analyzer **6.2 or later** and ensure its `alloy` CLI launcher is on the PATH available to Zed. The extension starts `alloy lsp`; it does not download Alloy. An Alloy JAR by itself may not provide an `alloy` launcher, and Grafana Alloy is a different tool with the same command name. Use `alloy version` to check the launcher. The extension does not currently verify the version itself.

The server integration is a prototype. Diagnostics, hover, and go to definition have been exercised in Zed with Alloy 6.2; broader compatibility remains to be verified. In a direct protocol test, the server published and cleared a diagnostic when asked for document symbols, but did not do so immediately on document open or change; diagnostics may therefore not update as you type. If Alloy is missing or fails to start, check **zed: open log**; highlighting and other grammar-based editing features remain available. To disable the language server, set `"language_servers": ["!alloy-lsp", "..."]` under the `Alloy` language in Zed settings.

## Optional Analyzer tasks

With an Alloy specification-language CLI launcher named `alloy` on the Zed task shell's `PATH`, open an `.als` file and use **task: spawn** → **Alloy: List commands in current file**. The task invokes `alloy commands` and saves all edited buffers first. If `alloy` is missing, the task shell reports that the command was not found; install Alloy 6.2 or later and put an Alloy CLI launcher named `alloy` on the task shell's `PATH`. Windows support has not yet been verified. An Alloy JAR alone does not necessarily provide an `alloy` launcher, and Grafana Alloy is a different tool with the same executable name.

To execute a command, choose **Alloy: Run or check command** from **task: spawn**. The task lists the current file's commands and prompts for a numeric index in the terminal; press Enter without an index to cancel. It runs the selected command with Alloy's CLI and prints the location of a newly created temporary directory containing `receipt.json` and any XML instances. The directory is not automatically removed; your operating system may eventually clean it up. The task saves all edited buffers before listing commands. Command selection can become stale if the model changes after the list is printed. This workflow has been tested with the Alloy 6.2 CLI from zsh, but not yet inside Zed. No Analyzer or language server is downloaded automatically.


### Run commands from the gutter

The experimental gutter runnable appears beside top-level `run` and `check` commands. For a labeled or named command, it runs the corresponding Alloy CLI name selector directly. For an anonymous block such as `run { some A }`, it opens the index picker instead. Results go to a fresh temporary directory, as with the task above. Named runnables have been exercised in Zed; anonymous runnables still need verification.

A gutter checkmark indicates that the task process completed successfully, **not** that an Alloy property passed. Check the terminal for `SAT` or `UNSAT`: for a `run`, SAT means an instance was found; for a `check`, SAT means a counterexample was found. UNSAT means none was found within the analysis bounds. The checkmark does not indicate whether an `expect` clause matched.

Some Java versions print native-access warnings when Alloy runs. These come from the Java runtime used by the `alloy` launcher and are not suppressed by the extension.

**Limitations:** Alloy's name selector can execute multiple commands with the same name. The task reports an error if Alloy produces no receipt, as can happen when a selector no longer matches. For commands using `implies` between commands, Alloy 6.2's listing and execution can refer to different parts of the command. Check the terminal output and do not rely on the gutter to distinguish these cases. Editing the model before a task runs or reruns can also make the captured selector stale.

You can bind the task in your Zed keymap (**zed: open keymap**); choose a shortcut that does not conflict with your existing bindings:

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

Zed extensions do not currently expose a documented way to install arbitrary keybindings or supply a dynamic task parameter picker, so the selection prompt appears in the task terminal.

## License

The extension is licensed under the [MIT License](LICENSE), copyright Steven Seguin. The grammar's upstream source attribution and notices are documented in [grammar/README.md](grammar/README.md).

## Development and testing

With Tree-sitter CLI 0.25.3 installed, run the grammar corpus tests from the repository root:

```sh
cd grammar
tree-sitter test
```

Regenerate with `tree-sitter generate --abi 14` in `grammar/` after editing `grammar.js`; consumers need both `src/parser.c` and `src/scanner.c`.

From the repository root, run the separate integration tests:

```sh
python3 -B grammar/test/test_queries.py
python3 -B grammar/test/test_lsp.py
python3 -B grammar/test/test_tasks.py
```

The query tests require Tree-sitter CLI 0.25.3 on PATH, or npm with `tree-sitter-cli@0.25.3` already cached. They check selected parsing and query captures, not the Zed UI. The LSP tests require an Alloy 6.2 or later `alloy` launcher on PATH and check same-file and imported-signature definitions over stdio; they do not test diagnostic refresh or Zed integration. The task tests exercise named execution and stale selectors using the installed Alloy CLI. See [grammar/README.md](grammar/README.md) for details and [PLAN.md](PLAN.md) for remaining work.
