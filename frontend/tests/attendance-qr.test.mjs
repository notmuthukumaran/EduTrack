import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import jsQR from 'jsqr'
import { normalizeAttendanceQr } from '../src/utils/attendanceQr.js'

test('accepts signed-token shape and strips surrounding whitespace only', () => {
  assert.equal(normalizeAttendanceQr(' abc_123:DEF-456 '), 'abc_123:DEF-456')
})

test('rejects URLs, malformed tokens, oversized strings and non-string values', () => {
  for (const value of ['https://example.com', '', 'a:b:c', 'a b:c', 'a:'.padEnd(2049, 'x'), null, 123]) {
    assert.equal(normalizeAttendanceQr(value), null)
  }
})

test('jsQR decodes the pixels of an actual generated synthetic attendance QR', () => {
  const { token, matrix } = JSON.parse(readFileSync(new URL('./attendance-qr-fixture.json', import.meta.url), 'utf8'))
  const scale = 8
  const width = matrix.length * scale
  const pixels = new Uint8ClampedArray(width * width * 4)
  for (let y = 0; y < width; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const offset = (y * width + x) * 4
      const shade = matrix[Math.floor(y / scale)][Math.floor(x / scale)] === '1' ? 0 : 255
      pixels.set([shade, shade, shade, 255], offset)
    }
  }
  const decoded = jsQR(pixels, width, width)
  assert.equal(decoded?.data, token)
  assert.equal(normalizeAttendanceQr(decoded?.data), token)
})
