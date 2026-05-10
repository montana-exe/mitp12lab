# Lab12 AI Explain Selection

Small VS Code extension for task 5 of the advanced lab.

## Features

- Registers command `Lab12: Explain Selected Code`.
- Reads the current editor selection.
- Builds a markdown prompt preview with the source file name and selected code block.
- Opens the generated document and then opens Markdown preview to the side.
- Supports custom prompt text through `lab12Explain.customPrompt`.

## Local Check

```powershell
cd vscode-extension
npm install
code --extensionDevelopmentPath .
```

The extension does not call external APIs directly. This avoids storing AI keys inside a classroom IDE extension; the generated prompt can be pasted into Codex, Copilot Chat, Claude, Gemini or a local Ollama chat.
