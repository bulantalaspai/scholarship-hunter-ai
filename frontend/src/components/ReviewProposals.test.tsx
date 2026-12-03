import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, expect, it, vi } from 'vitest'
import type { FieldProposal, ReviewProposals } from '../review'
import ReviewProposalsPanel from './ReviewProposals'

const firstId = 'a'.repeat(64)
const secondId = 'b'.repeat(64)
const revision = 'c'.repeat(64)
const endpoint = '/api/review/proposals'
const citation = { source_url: 'https://example.edu/scholarship', retrieved_on: '2026-11-25', quote: 'Master’s degree' }
const degree: FieldProposal = {
  field: 'degree_level', decision: 'accepted', value: 'master', evidence: ['Master’s degree'],
  rationale: 'The exact span identifies the degree.', citations: [citation], can_confirm: true, blocked_reason: null,
}
const provider: FieldProposal = {
  field: 'university_or_provider', decision: 'unresolved', value: null, evidence: [],
  rationale: 'The excerpt does not name the provider.', citations: [], can_confirm: true, blocked_reason: null,
}
const bundle: ReviewProposals = { revision, drafts: [
  { draft_id: firstId, name: 'Synthetic North Award', fields: [degree, provider, {
    ...provider, field: 'living_stipend', decision: 'accepted', value: '500', evidence: ['Conflicting amount'],
    can_confirm: false, can_override: true, blocked_reason: 'Funding terms conflict.',
  }], research: [{ ...degree, field: 'Outdated cutoff', decision: 'rejected', value: null }] },
  { draft_id: secondId, name: 'Synthetic South Award', fields: [degree], research: [] },
] }

describe('review proposals', () => {
  it('inspects evidence, selects across programmes and only records after explicit review', async () => {
    const fetch = vi.fn((path: string) => Promise.resolve(Response.json(
      path === endpoint ? bundle : { recorded: 2 },
    )))
    vi.stubGlobal('fetch', fetch)
    const user = userEvent.setup()
    const onRecorded = vi.fn()
    render(<ReviewProposalsPanel accessKey="synthetic-key" onLock={vi.fn()} onRecorded={onRecorded} />)

    expect(await screen.findByRole('heading', { name: 'Synthetic North Award' })).toBeVisible()
    expect(screen.getByRole('checkbox', { name: 'Select Living stipend' })).toBeDisabled()
    expect(screen.getByText('Funding terms conflict.')).toBeVisible()
    await user.click(screen.getByText('Research worksheet'))
    expect(screen.getByText('Suggest reject')).toBeVisible()
    await user.click(screen.getByLabelText('Inspect Degree level'))
    expect(screen.getAllByText('Master’s degree')).toHaveLength(2)
    expect(screen.getAllByRole('link', { name: /View official source/ })[0]).toHaveAttribute('href', citation.source_url)

    await user.click(screen.getByRole('button', { name: 'Select supported fields' }))
    expect(screen.getByRole('checkbox', { name: 'Select Degree level' })).toBeChecked()
    expect(screen.getByRole('checkbox', { name: 'Select Provider' })).not.toBeChecked()
    await user.click(screen.getByRole('button', { name: /Synthetic South Award/ }))
    expect(screen.getByRole('checkbox', { name: 'Select Degree level' })).toBeChecked()
    expect(screen.getByText('2 selected across all programmes')).toBeVisible()
    const record = screen.getByRole('button', { name: 'Record selected decisions' })
    expect(record).toBeDisabled()
    expect(fetch).toHaveBeenCalledTimes(1)

    await user.type(screen.getByRole('textbox', { name: 'Confirming reviewer name or ID' }), 'Synthetic reviewer')
    expect(record).toBeDisabled()
    await user.click(screen.getByRole('checkbox', { name: 'I have reviewed the selected evidence and confirm these field decisions' }))
    expect(record).toBeEnabled()
    await user.click(record)

    expect(await screen.findByText('2 field decisions recorded. Drafts are still pending.')).toBeVisible()
    expect(onRecorded).toHaveBeenCalledOnce()
    expect(fetch).toHaveBeenCalledWith(endpoint + '/confirm', expect.objectContaining({
      method: 'POST',
      body: JSON.stringify({ revision, reviewer: 'Synthetic reviewer', confirm: true,
        items: [firstId, secondId].map((draft_id) => ({
          draft_id, field: 'degree_level', decision: 'accepted', rationale: degree.rationale,
        })),
      }),
    }))
  })

  it('requires a rationale for an override and clears prior attestation when a decision changes', async () => {
    const fetch = vi.fn().mockResolvedValue(Response.json(bundle))
    vi.stubGlobal('fetch', fetch)
    const user = userEvent.setup()
    render(<ReviewProposalsPanel accessKey="synthetic-key" onLock={vi.fn()} onRecorded={vi.fn()} />)
    await user.click(await screen.findByRole('checkbox', { name: 'Select Degree level' }))
    await user.type(screen.getByRole('textbox', { name: 'Confirming reviewer name or ID' }), 'Synthetic reviewer')
    const attestation = screen.getByRole('checkbox', { name: 'I have reviewed the selected evidence and confirm these field decisions' })
    await user.click(attestation)
    await user.click(screen.getByLabelText('Inspect Degree level'))
    await user.selectOptions(screen.getByRole('combobox', { name: /Decision for Degree level/ }), 'rejected')

    expect(attestation).not.toBeChecked()
    expect(screen.getByRole('textbox', { name: 'Rationale for Degree level' })).toHaveValue('')
    await user.click(attestation)
    expect(screen.getByRole('button', { name: 'Record selected decisions' })).toBeDisabled()
    expect(fetch).toHaveBeenCalledTimes(1)
  })

  it('keeps a blocked acceptance out of a batch unless a reviewer chooses another outcome', async () => {
    const fetch = vi.fn().mockResolvedValue(Response.json(bundle))
    vi.stubGlobal('fetch', fetch)
    const user = userEvent.setup()
    render(<ReviewProposalsPanel accessKey="synthetic-key" onLock={vi.fn()} onRecorded={vi.fn()} />)
    const selection = await screen.findByRole('checkbox', { name: 'Select Living stipend' })
    expect(selection).toBeDisabled()
    await user.click(screen.getByLabelText('Inspect Living stipend'))
    const outcome = screen.getByRole('combobox', { name: /Decision for Living stipend/ })
    expect(within(outcome).getByRole('option', { name: 'Accept' })).toBeDisabled()
    await user.selectOptions(outcome, 'unresolved')
    expect(selection).toBeEnabled()
    expect(selection).not.toBeChecked()
    await user.click(selection)
    expect(screen.getByRole('button', { name: 'Record selected decisions' })).toBeDisabled()
    expect(fetch).toHaveBeenCalledTimes(1)
  })
})
