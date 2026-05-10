# Lab12 AI Explain Selection

Минимальное расширение VS Code для задания 5 повышенной сложности.

## Возможности

- команда `Lab12: Explain Selected Code`;
- горячая клавиша `Ctrl+Alt+E`;
- берёт выделенный фрагмент кода;
- формирует prompt для AI-объяснения;
- открывает prompt в отдельной Markdown-панели;
- поддерживает настройку `lab12Explain.customPrompt`.

## Установка для проверки

```powershell
cd vscode-extension
npm install
code --extensionDevelopmentPath .
```

Расширение не вызывает внешний API напрямую, чтобы не хранить ключи внутри IDE-плагина. Это безопаснее для учебного проекта: пользователь сам отправляет сформированный prompt в выбранный AI-инструмент.
