/**
 * 驗證工具集
 */

/**
 * 驗證 URL 格式
 */
export function isValidUrl(url: string): boolean {
  if (!url) return false
  try {
    const parsed = new URL(url)
    return parsed.protocol === 'http:' || parsed.protocol === 'https:'
  } catch {
    return false
  }
}

/**
 * 驗證使用者帳號格式
 */
export function isValidUsername(username: string): boolean {
  if (!username || username.length < 3 || username.length > 50) return false
  return /^[a-zA-Z0-9_]+$/.test(username)
}

/**
 * 驗證密碼強度
 */
export function validatePassword(password: string): {
  valid: boolean
  minLength: boolean
  hasUpper: boolean
  hasLower: boolean
  hasNumber: boolean
} {
  const minLength = password.length >= 8
  const hasUpper = /[A-Z]/.test(password)
  const hasLower = /[a-z]/.test(password)
  const hasNumber = /\d/.test(password)

  return {
    valid: minLength && hasUpper && hasLower && hasNumber,
    minLength,
    hasUpper,
    hasLower,
    hasNumber
  }
}

/**
 * 驗證工具名稱
 */
export function isValidToolName(name: string): boolean {
  const trimmed = name.trim()
  return trimmed.length >= 1 && trimmed.length <= 50
}

/**
 * 驗證工具描述
 */
export function isValidToolDescription(description: string): boolean {
  const trimmed = description.trim()
  return trimmed.length >= 1 && trimmed.length <= 500
}
