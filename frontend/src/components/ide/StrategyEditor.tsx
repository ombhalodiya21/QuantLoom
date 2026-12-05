'use client'

import Editor, { type BeforeMount } from '@monaco-editor/react'
import { Code2 } from 'lucide-react'
import { STRATEGY_TEMPLATES, type StrategyTemplateId } from './templates'

interface StrategyEditorProps {
  code: string
  theme: 'dark' | 'light'
  activeTemplateId: StrategyTemplateId
  onChangeCode: (value: string) => void
  onSelectTemplate: (templateId: StrategyTemplateId) => void
}

const registerQuantLoomTheme: BeforeMount = (monaco) => {
  monaco.editor.defineTheme('quantloom-obsidian', {
    base: 'vs-dark',
    inherit: true,
    rules: [
      { token: '', foreground: 'E2E8F0', background: '0D1117' },
      { token: 'comment', foreground: '64748B', fontStyle: 'italic' },
      { token: 'keyword', foreground: '06B6D4', fontStyle: 'bold' },
      { token: 'string', foreground: 'D97706' },
      { token: 'number', foreground: '38BDF8' },
      { token: 'type.identifier', foreground: '93C5FD' },
      { token: 'identifier', foreground: 'E2E8F0' },
    ],
    colors: {
      'editor.background': '#0D1117',
      'editor.foreground': '#E2E8F0',
      'editor.selectionBackground': '#2563EB55',
      'editor.inactiveSelectionBackground': '#2563EB33',
      'editor.lineHighlightBackground': '#161B22',
      'editorGutter.background': '#0D1117',
      'editorLineNumber.foreground': '#475569',
      'editorLineNumber.activeForeground': '#06B6D4',
      'editorCursor.foreground': '#06B6D4',
      'editorIndentGuide.background': '#30363D',
      'editorIndentGuide.activeBackground': '#2563EB',
    },
  })
}

export function StrategyEditor({
  code,
  theme,
  activeTemplateId,
  onChangeCode,
  onSelectTemplate,
}: StrategyEditorProps) {
  const activeTemplate =
    STRATEGY_TEMPLATES.find((item) => item.id === activeTemplateId) ?? STRATEGY_TEMPLATES[0]

  return (
    <div className="flex h-full min-h-0 flex-col bg-[var(--ql-bg)]">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--ql-border)] bg-[var(--ql-surface)] px-3 py-1.5 text-xs">
        <div className="flex items-center gap-2">
          <Code2 className="h-3.5 w-3.5 text-[#06B6D4]" />
          <span className="font-mono text-[var(--ql-text)]">{activeTemplate.filename}</span>
          <span className="hidden font-mono text-[11px] text-[var(--ql-muted)] xl:inline">
            Python 3.11+ • AST Sandboxed
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-1">
          {STRATEGY_TEMPLATES.map((tpl) => {
            const active = tpl.id === activeTemplateId
            return (
              <button
                key={tpl.id}
                type="button"
                title={tpl.summary}
                onClick={() => onSelectTemplate(tpl.id)}
                className={`rounded px-2 py-0.5 font-mono text-[11px] transition ${
                  active
                    ? 'bg-[#2563EB] text-white'
                    : 'border border-[var(--ql-border)] bg-[var(--ql-bg)] text-[var(--ql-muted)] hover:text-[var(--ql-text)]'
                }`}
              >
                {tpl.label}
              </button>
            )
          })}
        </div>
      </div>

      <div className="min-h-0 flex-1">
        <Editor
          height="100%"
          defaultLanguage="python"
          beforeMount={registerQuantLoomTheme}
          theme={theme === 'dark' ? 'quantloom-obsidian' : 'light'}
          value={code}
          onChange={(val) => onChangeCode(val ?? '')}
          options={{
            fontFamily: 'JetBrains Mono, ui-monospace, monospace',
            fontSize: 12.5,
            lineHeight: 19,
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            automaticLayout: true,
            padding: { top: 10, bottom: 10 },
          }}
        />
      </div>
    </div>
  )
}
