const vscode = require("vscode");

function activate(context) {
  const disposable = vscode.commands.registerCommand("lab12.explainSelection", async () => {
    const editor = vscode.window.activeTextEditor;
    if (!editor) {
      vscode.window.showWarningMessage("Open a file and select code first.");
      return;
    }

    const selected = editor.document.getText(editor.selection);
    if (!selected.trim()) {
      vscode.window.showWarningMessage("Select a code fragment first.");
      return;
    }

    const config = vscode.workspace.getConfiguration("lab12Explain");
    const prompt = config.get("customPrompt");
    const sourceName = editor.document.fileName;
    const doc = await vscode.workspace.openTextDocument({
      content: [
        "# AI Prompt Preview",
        "",
        `Source: \`${sourceName}\``,
        "",
        "## Prompt",
        "",
        prompt,
        "",
        "## Selected code",
        "",
        "```",
        selected,
        "```",
        "",
        "Manual AI request target: paste this prompt into Codex, Copilot Chat, Claude, Gemini, or a local Ollama chat.",
      ].join("\n"),
      language: "markdown",
    });
    await vscode.window.showTextDocument(doc, vscode.ViewColumn.Beside);
    await vscode.commands.executeCommand("markdown.showPreviewToSide", doc.uri);
  });

  context.subscriptions.push(disposable);
}

function deactivate() {}

module.exports = { activate, deactivate };
