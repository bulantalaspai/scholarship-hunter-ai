import { render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { DEADLINE_PASSED_LABEL, deadlinePassed } from './display'
import { ScholarshipCard } from './components/ui'
import { ScholarshipDetails } from './pages'
import { demoScholarship } from './test/fixtures'

// Fixed "today" so the tests never depend on the real calendar.
const TODAY = new Date('2026-12-06T12:00:00Z')
const PAST = '2026-05-29'
const FUTURE = '2027-01-31'

describe('deadlinePassed', () => {
  it.each([
    [PAST, true],
    ['2026-12-05', true],
    ['2026-12-06', false],
    [FUTURE, false],
    [null, false],
    ['', false],
    ['not-a-date', false],
    ['2026-13-40', false],
  ])('treats %s as passed: %s', (deadline, expected) => {
    expect(deadlinePassed(deadline, TODAY)).toBe(expected)
  })

  it('uses the UTC date, like the backend eligibility engine', () => {
    const lateEveningUtc = new Date('2026-12-06T23:30:00Z')
    expect(deadlinePassed('2026-12-06', lateEveningUtc)).toBe(false)
    expect(deadlinePassed('2026-12-05', lateEveningUtc)).toBe(true)
  })
})

describe('deadline display', () => {
  beforeEach(() => {
    vi.useFakeTimers({ toFake: ['Date'] })
    vi.setSystemTime(TODAY)
  })
  afterEach(() => {
    vi.useRealTimers()
    vi.unstubAllGlobals()
  })

  const withDeadline = (application_deadline: string | null) => ({
    ...demoScholarship,
    application_deadline,
  })

  it('labels a past deadline in the explorer list and keeps the date', () => {
    render(<ScholarshipCard scholarship={withDeadline(PAST)} />)
    expect(screen.getByText(DEADLINE_PASSED_LABEL)).toBeVisible()
    expect(screen.getByText('29 May 2026')).toBeVisible()
  })

  it('shows a future deadline in the explorer list without the label', () => {
    render(<ScholarshipCard scholarship={withDeadline(FUTURE)} />)
    expect(screen.getByText('31 Jan 2027')).toBeVisible()
    expect(screen.queryByText(DEADLINE_PASSED_LABEL)).toBeNull()
  })

  it('keeps an unknown deadline as "Not confirmed" in the explorer list', () => {
    render(<ScholarshipCard scholarship={withDeadline(null)} />)
    expect(screen.getByText('Not confirmed')).toBeVisible()
    expect(screen.queryByText(DEADLINE_PASSED_LABEL)).toBeNull()
  })

  async function renderDetails(deadline: string | null) {
    vi.stubGlobal(
      'fetch',
      vi.fn().mockResolvedValue(Response.json(withDeadline(deadline))),
    )
    render(<ScholarshipDetails id={1} />)
    await screen.findByRole('heading', {
      level: 1,
      name: demoScholarship.scholarship_name,
    })
  }

  it('labels a past deadline on the detail page', async () => {
    await renderDetails(PAST)
    expect(screen.getByText(DEADLINE_PASSED_LABEL)).toBeVisible()
    expect(screen.getByText('29 May 2026')).toBeVisible()
  })

  it('shows a future deadline on the detail page without the label', async () => {
    await renderDetails(FUTURE)
    expect(screen.getByText('31 Jan 2027')).toBeVisible()
    expect(screen.queryByText(DEADLINE_PASSED_LABEL)).toBeNull()
  })

  it('keeps an unknown deadline as not confirmed on the detail page', async () => {
    await renderDetails(null)
    const deadline = screen.getByText('Application deadline').closest('div')
    expect(deadline).toHaveTextContent('Not confirmed — verify with the provider')
    expect(screen.queryByText(DEADLINE_PASSED_LABEL)).toBeNull()
  })
})
