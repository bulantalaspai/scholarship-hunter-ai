import { useCallback, useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'
import { calendarDate } from '../display'
import { useResource } from '../hooks'
import {
  confirmReviewProposals, fieldLabel, loadReviewProposals, ReviewRequestError, valueLabel,
} from '../review'
import type { DraftProposals, FieldDecision, FieldProposal, ProposalCitation, ResearchProposal } from '../review'
import { ErrorState, LoadingState, SourceLink } from './ui'

const proposalLabels: Record<FieldDecision, string> = {
  accepted: 'Suggest accept', rejected: 'Suggest reject', unresolved: 'Suggest unresolved',
}

const reviewerLabels: Record<FieldDecision, string> = {
  accepted: 'Accept', rejected: 'Reject', unresolved: 'Mark unresolved',
}

interface Choice {
  selected: boolean
  decision: FieldDecision
  rationale: string
}

function defaultChoice(proposal: FieldProposal): Choice {
  return { selected: false, decision: proposal.decision, rationale: proposal.rationale }
}

function canSelect(proposal: FieldProposal, decision: FieldDecision) {
  return decision === proposal.decision ? proposal.can_confirm :
    decision !== 'accepted' && (proposal.can_confirm || proposal.can_override === true)
}

function proposalKey(draftId: string, field: string) {
  return draftId + '/' + field
}

export default function ReviewProposals({ accessKey, onLock, onRecorded }: {
  accessKey: string
  onLock: () => void
  onRecorded: () => void
}) {
  const [notice, setNotice] = useState('')
  const heading = useRef<HTMLHeadingElement>(null)
  const loader = useCallback(async (signal: AbortSignal) => {
    try {
      return await loadReviewProposals(accessKey, signal)
    } catch (error) {
      if (!signal.aborted && error instanceof ReviewRequestError && error.status === 401) onLock()
      throw error
    }
  }, [accessKey, onLock])
  const { resource, retry } = useResource('review-proposals', loader)
  useEffect(() => { heading.current?.focus() }, [])

  return <section className="review-proposals" aria-labelledby="proposal-heading">
    <header>
      <h2 id="proposal-heading" ref={heading} tabIndex={-1}>Scholarship proposals</h2>
      <p>Inspect machine-generated suggestions and their sources. Select the field decisions you want to record together.</p>
    </header>
    {notice && <p role="status" className="review-feedback">{notice}</p>}
    {resource.status === 'loading' ? <LoadingState>Loading review proposals…</LoadingState>
      : resource.status === 'error' ? <ErrorState message={resource.message} retry={retry} />
        : resource.data.revision && resource.data.drafts.length ? <ProposalBatch
          key={resource.data.revision} drafts={resource.data.drafts} revision={resource.data.revision}
          accessKey={accessKey} onLock={onLock} onRefresh={retry}
          onRecorded={(count) => {
            setNotice(`${count} field ${count === 1 ? 'decision' : 'decisions'} recorded. Drafts are still pending.`)
            onRecorded()
            retry()
          }}
        /> : <p>No proposal bundle is configured for this review queue.</p>}
  </section>
}

function ProposalBatch({ drafts, revision, accessKey, onLock, onRefresh, onRecorded }: {
  drafts: DraftProposals[]
  revision: string
  accessKey: string
  onLock: () => void
  onRefresh: () => void
  onRecorded: (count: number) => void
}) {
  const [draftId, setDraftId] = useState(drafts[0].draft_id)
  const [choices, setChoices] = useState<Record<string, Choice>>({})
  const [reviewer, setReviewer] = useState('')
  const [attested, setAttested] = useState(false)
  const [busy, setBusy] = useState(false)
  const [feedback, setFeedback] = useState('')
  const pending = useRef<AbortController | null>(null)
  useEffect(() => () => pending.current?.abort(), [])

  const current = drafts.find((draft) => draft.draft_id === draftId) ?? drafts[0]
  const available = drafts.flatMap((draft) => draft.fields.map((field) => {
    const key = proposalKey(draft.draft_id, field.field)
    return { draft, field, key, choice: choices[key] ?? defaultChoice(field) }
  })).filter(({ field, choice }) => canSelect(field, choice.decision))
  const selected = available.filter(({ choice }) => choice.selected)
  const canRecord = selected.length > 0 && selected.every(({ choice }) => !!choice.rationale.trim()) &&
    !!reviewer.trim() && attested && !busy

  function changeChoice(key: string, field: FieldProposal, update: Partial<Choice>) {
    setChoices((previous) => {
      const choice = { ...(previous[key] ?? defaultChoice(field)), ...update }
      return { ...previous, [key]: { ...choice, selected: choice.selected && canSelect(field, choice.decision) } }
    })
    setAttested(false)
  }

  function selectAvailable(supportedOnly: boolean) {
    setChoices((previous) => ({ ...previous, ...Object.fromEntries(available.map(({ choice, key }) => [
      key, { ...choice, selected: !supportedOnly || choice.decision === 'accepted' },
    ])) }))
    setAttested(false)
  }

  function clearSelections() {
    setChoices((previous) => Object.fromEntries(Object.entries(previous).map(([key, choice]) => [
      key, { ...choice, selected: false },
    ])))
    setAttested(false)
  }

  async function record(event: FormEvent) {
    event.preventDefault()
    if (!canRecord || pending.current) return
    const request = new AbortController()
    pending.current = request
    setBusy(true)
    setFeedback('')
    try {
      const items = selected.map(({ draft, field, choice }) => ({
        draft_id: draft.draft_id, field: field.field, decision: choice.decision, rationale: choice.rationale.trim(),
      }))
      const response = await confirmReviewProposals(revision, reviewer.trim(), items, accessKey, request.signal)
      if (!request.signal.aborted) onRecorded(response.recorded)
    } catch (error) {
      if (request.signal.aborted) return
      if (error instanceof ReviewRequestError && error.status === 401) onLock()
      else {
        setAttested(false)
        setFeedback(error instanceof Error ? error.message : 'Review confirmation failed. Refresh proposals before retrying.')
      }
    } finally {
      pending.current = null
      if (!request.signal.aborted) setBusy(false)
    }
  }

  return <div className="review-layout review-proposal-layout">
    <section className="review-queue" aria-labelledby="proposal-programmes">
      <div className="review-queue-header"><h3 id="proposal-programmes">Proposal programmes</h3></div>
      <ul>{drafts.map((draft) => <li key={draft.draft_id}>
        <button type="button" aria-pressed={draft.draft_id === current.draft_id} onClick={() => setDraftId(draft.draft_id)}>
          <span className="review-queue-name">{draft.name}</span>
          <span className="review-queue-source">{available.filter((entry) => entry.draft.draft_id === draft.draft_id).length} available</span>
        </button>
      </li>)}</ul>
    </section>
    <article className="review-draft review-proposal-draft" aria-label={current.name}>
      <h3>{current.name}</h3>
      <div className="review-proposal-tools">
        <button type="button" className="button-secondary" disabled={busy || !available.some(({ choice }) => choice.decision === 'accepted')}
          onClick={() => selectAvailable(true)}>Select supported fields</button>
        <button type="button" className="button-text" disabled={!available.length || busy} onClick={() => selectAvailable(false)}>Select all available</button>
        <button type="button" className="button-text" disabled={!selected.length || busy} onClick={clearSelections}>Clear selections</button>
        <span aria-live="polite">{selected.length} selected across all programmes</span>
        <a href="#proposal-confirmation-heading" onClick={(event) => {
          event.preventDefault()
          document.getElementById('proposal-confirmation-heading')?.focus()
        }}>Go to confirmation</a>
      </div>
      <details className="review-disclosure" key={current.draft_id}>
        <summary>Research worksheet</summary>
        <div className="review-disclosure-body">
          <p>Read the broader research here. Fields available for recording use the staged evidence below.</p>
          <ul className="review-research-list">{current.research.map((item, index) => <li key={item.field + index}>
            <strong>{fieldLabel(item.field)}</strong> <ProposalBadge decision={item.decision} />
            <ProposalEvidence proposal={item} />
          </li>)}</ul>
        </div>
      </details>
      <section className="review-proposal-fields" aria-label="Staged field proposals">
        {current.fields.map((proposal) => {
          const key = proposalKey(current.draft_id, proposal.field)
          return <ProposalRow key={key} proposal={proposal} choice={choices[key] ?? defaultChoice(proposal)} busy={busy}
            onChange={(update) => changeChoice(key, proposal, update)} />
        })}
      </section>
      <form className="review-proposal-confirm" aria-label="Batch confirmation" onSubmit={record}>
        <h4 id="proposal-confirmation-heading" tabIndex={-1}>Confirm field decisions</h4>
        <fieldset disabled={busy}>
          {selected.length > 0 ? <details className="review-disclosure">
            <summary>Inspect {selected.length} selected {selected.length === 1 ? 'decision' : 'decisions'}</summary>
            <ul className="review-disclosure-body review-selected-list">{selected.map(({ draft, field, choice, key }) => <li key={key}>
              <strong>{draft.name}</strong> · {fieldLabel(field.field)} · {reviewerLabels[choice.decision]}
              {choice.decision === 'accepted' && field.value !== null && <p>{valueLabel(field.value)}</p>}
              <p>{choice.rationale || 'Enter your rationale for this change.'}</p>
            </li>)}</ul>
          </details> : <p>Select the fields you want to record.</p>}
          <label className="review-control">
            <span>Confirming reviewer name or ID</span>
            <input value={reviewer} onChange={(event) => { setReviewer(event.target.value); setAttested(false) }} maxLength={100} required />
          </label>
          <label className="review-check">
            <input type="checkbox" checked={attested} disabled={!selected.length} onChange={(event) => setAttested(event.target.checked)} required />
            <span>I have reviewed the selected evidence and confirm these field decisions</span>
          </label>
          {feedback && <div role="alert" className="review-inline-error">
            {feedback} <button type="button" className="button-text" onClick={onRefresh}>Refresh proposals</button>
          </div>}
          <button type="submit" disabled={!canRecord}>{busy ? 'Recording decisions…' : 'Record selected decisions'}</button>
        </fieldset>
      </form>
    </article>
  </div>
}

function ProposalRow({ proposal, choice, busy, onChange }: {
  proposal: FieldProposal
  choice: Choice
  busy: boolean
  onChange: (update: Partial<Choice>) => void
}) {
  const label = fieldLabel(proposal.field)
  const selectable = canSelect(proposal, choice.decision)
  return <div className="review-proposal-row">
    <label className="review-check review-proposal-select">
      <input type="checkbox" aria-label={'Select ' + label} checked={selectable && choice.selected}
        disabled={!selectable || busy} onChange={(event) => onChange({ selected: event.target.checked })} />
      <span>{label}</span>
    </label>
    <details>
      <summary aria-label={'Inspect ' + label}><ProposalBadge decision={proposal.decision} /></summary>
      <ProposalEvidence proposal={proposal} staged={proposal.evidence} />
      {(proposal.can_confirm || proposal.can_override) && <div className="review-proposal-edit">
        <label className="review-control">
          <span>Decision for {label}</span>
          <select value={choice.decision} disabled={busy} onChange={(event) => {
            const decision = event.target.value as FieldDecision
            onChange({ decision, rationale: decision === proposal.decision ? proposal.rationale : '' })
          }}>
            {proposal.decision === 'accepted' && <option value="accepted" disabled={!proposal.can_confirm}>Accept</option>}
            <option value="rejected">Reject</option>
            <option value="unresolved">Mark unresolved</option>
          </select>
        </label>
        <label className="review-control">
          <span>Rationale for {label}</span>
          <textarea value={choice.rationale} disabled={busy} rows={2} maxLength={2000}
            onChange={(event) => onChange({ rationale: event.target.value })} />
        </label>
      </div>}
    </details>
    {proposal.blocked_reason && <p className="review-small review-proposal-blocked">{proposal.blocked_reason}</p>}
  </div>
}

function ProposalBadge({ decision }: { decision: FieldDecision }) {
  const tone = { accepted: 'review-success', rejected: 'review-danger', unresolved: 'review-warning' }[decision]
  return <span className={'badge review-badge ' + tone}>{proposalLabels[decision]}</span>
}

function ProposalEvidence({ proposal, staged = [] }: { proposal: ResearchProposal; staged?: string[] }) {
  return <div className="review-proposal-evidence">
    {proposal.value !== null && <p><strong>Proposed value</strong> {valueLabel(proposal.value)}</p>}
    <p>{proposal.rationale}</p>
    {staged.map((quote, index) => <blockquote key={index} className="review-quote">{quote}</blockquote>)}
    {proposal.citations.length > 0 && <ul>{proposal.citations.map((citation, index) =>
      <Citation key={index} citation={citation} showQuote={!!citation.quote && !staged.includes(citation.quote)} />,
    )}</ul>}
  </div>
}

function Citation({ citation, showQuote }: { citation: ProposalCitation; showQuote: boolean }) {
  return <li>
    <SourceLink url={citation.source_url} /> <span className="review-small">Retrieved {calendarDate(citation.retrieved_on)}</span>
    {showQuote && <blockquote className="review-quote">{citation.quote}</blockquote>}
  </li>
}
