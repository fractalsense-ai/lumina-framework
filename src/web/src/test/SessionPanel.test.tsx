import { render, screen } from '@testing-library/react'
import { describe, expect, it, vi, beforeEach } from 'vitest'

import { SessionPanel } from '../../components/sidebar/SessionPanel'
import type { TranscriptStore, SessionSummary } from '../../services/transcriptStore'

function makeStore(sessions: SessionSummary[]): TranscriptStore {
  return {
    listSessions: vi.fn().mockResolvedValue(sessions),
    saveSession: vi.fn().mockResolvedValue(undefined),
    loadSession: vi.fn().mockResolvedValue(null),
    deleteSession: vi.fn().mockResolvedValue(undefined),
  }
}

function makeSummary(overrides: Partial<SessionSummary> = {}): SessionSummary {
  return {
    sessionId: `sess-${Date.now()}`,
    turnCount: 3,
    updatedAt: Date.now(),
    domainId: 'domain/tmpl/example-module/v1',
    ...overrides,
  }
}

describe('SessionPanel delete', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  // Transcripts are client-owned, so every conversation is deletable.
  it('shows a delete button for module and module-less sessions', async () => {
    const sessions = [
      makeSummary({ sessionId: 'mod-1', moduleId: 'domain/tmpl/example-module/v1', label: 'Example', updatedAt: 2_000 }),
      makeSummary({ sessionId: 'legacy-1', moduleId: undefined, label: 'Legacy chat', updatedAt: 1_000 }),
    ]
    const onDelete = vi.fn()

    render(
      <SessionPanel
        store={makeStore(sessions)}
        activeSessionId={null}
        onSelect={vi.fn()}
        onNew={vi.fn()}
        onDelete={onDelete}
      />,
    )

    const buttons = await screen.findAllByTitle('Delete conversation')
    expect(buttons).toHaveLength(2)
    buttons[0].click()
    expect(onDelete).toHaveBeenCalledWith('mod-1')
  })
})
