// A Django Signer.sign_object token is URL-safe base64 followed by a signature.
// This only filters unrelated codes; the Django API authenticates the signature,
// institute and expiry and enforces GPS and attendance rules.
export function normalizeAttendanceQr(value) {
  if (typeof value !== 'string') return null
  const token = value.trim()
  return token.length <= 2048 && /^[A-Za-z0-9_-]+:[A-Za-z0-9_-]+$/.test(token)
    ? token
    : null
}
