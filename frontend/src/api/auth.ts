import request from './request'
import type { User, TokenResponse, RegisterPayload, CaptchaResponse, SendEmailCodePayload } from '@/types'

export function login(username: string, password: string): Promise<TokenResponse> {
  return request.post('/auth/login/', { username, password })
}

export function getMe(): Promise<User> {
  return request.get('/auth/me/')
}

export function getCaptcha(): Promise<CaptchaResponse> {
  return request.get('/auth/captcha/')
}

export function sendEmailCode(payload: SendEmailCodePayload): Promise<{ detail: string; dev_email_code?: string }> {
  return request.post('/auth/send-email-code/', payload)
}

export function register(payload: RegisterPayload): Promise<{ user: User } & TokenResponse> {
  return request.post('/auth/register/', payload)
}

export function githubLogin(): void {
  window.location.href = '/api/auth/github/'
}

export function logout(): Promise<void> {
  return request.post('/auth/logout/')
}
