use zed_extension_api::{self as zed, LanguageServerId, Result};

struct AlloyExtension;

impl zed::Extension for AlloyExtension {
    fn new() -> Self {
        Self
    }

    fn language_server_command(
        &mut self,
        language_server_id: &LanguageServerId,
        worktree: &zed::Worktree,
    ) -> Result<zed::Command> {
        if language_server_id.as_ref() != "alloy-lsp" {
            return Err(format!("Unknown language server: {language_server_id}"));
        }

        let command = worktree.which("alloy").ok_or_else(|| {
            "Alloy language server not found. Install Alloy 6.2 or later and ensure its \
             `alloy` launcher is on Zed's PATH. Grafana Alloy is a different tool."
                .to_string()
        })?;

        Ok(zed::Command {
            command,
            args: vec!["lsp".into()],
            env: worktree.shell_env(),
        })
    }
}

zed::register_extension!(AlloyExtension);
