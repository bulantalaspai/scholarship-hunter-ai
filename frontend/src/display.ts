import type { EligibilityStatus, FundingType } from './types'

export const statusLabels: Record<EligibilityStatus, string> = {
  eligible: 'Eligible',
  ineligible: 'Ineligible',
  needs_verification: 'Needs verification',
}
export const fundingLabels: Record<FundingType, string> = {
  fully_funded: 'Fully funded',
  partially_funded: 'Partially funded',
  unknown: 'Funding unconfirmed',
}

export const DEADLINE_PASSED_LABEL =
  'Deadline passed — check the official source for the next cycle'

/**
 * Mirrors the backend eligibility engine (backend/app/eligibility.py): a
 * deadline strictly before today's UTC date has passed. A deadline of today
 * has not, and a missing or malformed deadline is never reported as passed.
 */
export function deadlinePassed(deadline: string | null, now = new Date()) {
  if (!deadline || !/^\d{4}-\d{2}-\d{2}$/.test(deadline)) return false
  if (calendarDate(deadline) === 'Not confirmed') return false
  return deadline < now.toISOString().slice(0, 10)
}

export function calendarDate(value: string | null) {
  if (!value) return 'Not confirmed'
  const date = new Date(`${value}T00:00:00Z`)
  return Number.isNaN(date.getTime())
    ? 'Not confirmed'
    : new Intl.DateTimeFormat('en-GB', {
        day: 'numeric',
        month: 'short',
        year: 'numeric',
        timeZone: 'UTC',
      }).format(date)
}
