import { expect, test } from '@playwright/test'

const testKey = 'browser-test-only-local-review-key-not-a-secret'

test('reviews proposals across programmes and records only human-confirmed fields', async ({ page, request }) => {
  expect((await request.get('/api/review/proposals')).status()).toBe(401)
  await page.goto('/#/review')
  await page.getByLabel('Local access key').fill(testKey)
  await page.getByRole('button', { name: 'Unlock review' }).click()
  await page.getByRole('button', { name: 'Review proposals' }).click()

  await expect(page.getByRole('heading', { name: 'Scholarship proposals' })).toBeVisible()
  const programmes = page.getByRole('region', { name: 'Proposal programmes' })
  await expect(programmes.getByRole('button')).toHaveCount(2)
  const degree = page.getByRole('checkbox', { name: 'Select Degree level', exact: true })
  const record = page.getByRole('button', { name: 'Record selected decisions' })
  await expect(degree).not.toBeChecked()
  await expect(record).toBeDisabled()

  await programmes.getByRole('button', { name: /North Ridge Graduate Scholarship/ }).click()
  await degree.check()
  await programmes.getByRole('button', { name: /Lakeview Graduate Scholarship/ }).click()
  await expect(page.getByRole('checkbox', { name: 'Select Living stipend' })).toBeDisabled()
  await degree.check()
  await page.getByLabel('Confirming reviewer name or ID').fill('Synthetic batch reviewer')
  await expect(record).toBeDisabled()
  await page.getByRole('checkbox', { name: 'I have reviewed the selected evidence and confirm these field decisions' }).check()
  await expect(record).toBeEnabled()

  const confirmation = page.waitForResponse((response) =>
    response.request().method() === 'POST' && response.url().endsWith('/api/review/proposals/confirm'),
  )
  await record.click()
  const response = await confirmation
  expect(response.status()).toBe(200)
  expect(await response.json()).toEqual({ recorded: 2 })
  await expect(record).toBeDisabled()

  const headers = { Authorization: 'Bearer ' + testKey }
  const queueResponse = await request.get('/api/review/drafts', { headers })
  expect(queueResponse.ok()).toBe(true)
  const drafts = await queueResponse.json() as { draft_id: string; state: string; published_id: number | null }[]
  expect(drafts).toHaveLength(2)
  for (const draft of drafts) {
    expect(draft.state).toBe('pending_review')
    expect(draft.published_id).toBeNull()
    const detailResponse = await request.get('/api/review/drafts/' + draft.draft_id, { headers })
    expect(detailResponse.ok()).toBe(true)
    const detail = await detailResponse.json()
    expect(detail.field_reviews.degree_level).toMatchObject({
      decision: 'accepted',
      value: 'master',
      reviewer: 'Synthetic batch reviewer',
    })
    expect(detail.field_reviews.living_stipend).toBeUndefined()
  }
  expect(await (await request.get('/api/scholarships')).json()).toMatchObject({ total: 22 })
})
