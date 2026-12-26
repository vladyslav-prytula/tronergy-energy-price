// Starts the Python tests, so that `npm test` runs everything. Set PYTHON to use another Python.
import { spawnSync } from 'node:child_process'
import assert from 'node:assert/strict'
import { join } from 'node:path'
import { test } from 'node:test'

const root = join(import.meta.dirname, '..')
const files = ['sdk/tests/test_client.py', 'tools/tests/test_fee_study.py', 'tools/tests/test_hourly_dataset.py', 'tools/tests/test_open_https.py', 'tools/tests/test_readme_answer.py']

for (const file of files) {
  test(file, () => {
    const { status, stderr, error } = spawnSync(process.env.PYTHON ?? 'python3', [file], { cwd: root, encoding: 'utf8' })
    assert.equal(error, undefined)
    assert.equal(status, 0, stderr)
  })
}
