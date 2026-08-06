import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { BusyButton, ErrorMessage } from './Feedback'

const tagKeys = ['student', 'farmer', 'senior citizen', 'disabled']
const blank = { name: '', age: '', gender: 'female', state: 'Tamil Nadu', occupation: '', annual_income: '', tags: [] }

function profileErrors(profile) {
  const errors = {}
  if (profile.name.trim().length < 2) errors.name = 'Enter at least 2 characters.'
  if (!Number.isInteger(Number(profile.age)) || Number(profile.age) < 0 || Number(profile.age) > 120) errors.age = 'Enter an age from 0 to 120.'
  if (!profile.state.trim()) errors.state = 'Choose a state.'
  if (profile.occupation.trim().length < 2) errors.occupation = 'Enter at least 2 characters.'
  if (!Number.isInteger(Number(profile.annual_income)) || Number(profile.annual_income) < 0) errors.annual_income = 'Enter a valid annual income.'
  return errors
}

function apiFieldErrors(errors) {
  return errors.reduce((result, error) => {
    const field = error.loc?.at(-1)
    if (typeof field === 'string') result[field] = error.msg || 'This value is not valid.'
    return result
  }, {})
}

export default function ProfileForm({ onSaved }) {
  const { t } = useTranslation()
  const { user, token, setUser } = useAuth()
  const [form, setForm] = useState({ ...blank, ...user, age: user?.age ?? '', annual_income: user?.annual_income ?? '' })
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [fieldErrors, setFieldErrors] = useState({})
  const change = (event) => { const { name, value } = event.target; setForm({ ...form, [name]: value }); setFieldErrors((current) => ({ ...current, [name]: undefined })) }
  const toggleTag = (tag) => setForm({ ...form, tags: form.tags.includes(tag) ? form.tags.filter((item) => item !== tag) : [...form.tags, tag] })
  const submit = async (event) => {
    event.preventDefault()
    const validation = profileErrors(form)
    setFieldErrors(validation)
    setError('')
    if (Object.keys(validation).length) return
    setBusy(true)
    const payload = { name: form.name.trim(), age: Number(form.age), gender: form.gender.trim().toLowerCase(), state: form.state.trim(), occupation: form.occupation.trim(), annual_income: Number(form.annual_income), tags: form.tags.map((tag) => tag.trim().toLowerCase()) }
    try { const result = await api.updateProfile(token, payload); setUser(result.user); onSaved?.() } catch (cause) { const mapped = apiFieldErrors(cause.errors || []); setFieldErrors(mapped); setError(Object.keys(mapped).length ? 'Please correct the highlighted fields.' : cause.message) } finally { setBusy(false) }
  }
  const selectClass = (field) => `field ${fieldErrors[field] ? 'border-coral focus:ring-coral' : ''}`
  return <form noValidate onSubmit={submit} className="card mx-auto max-w-2xl space-y-5"><div className="grid gap-5 sm:grid-cols-2"><Field label={t('name')} name="name" value={form.name} onChange={change} error={fieldErrors.name} required /><Field label={t('age')} name="age" type="number" min="0" max="120" value={form.age} onChange={change} error={fieldErrors.age} required /><label className="label">{t('gender')}<select className={selectClass('gender')} name="gender" value={form.gender} onChange={change} aria-invalid={Boolean(fieldErrors.gender)}>{['female', 'male', 'other', 'prefer_not_to_say'].map((item) => <option key={item} value={item}>{t(item)}</option>)}</select>{fieldErrors.gender && <p className="mt-1 text-xs text-coral">{fieldErrors.gender}</p>}</label><label className="label">{t('state')}<select className={selectClass('state')} name="state" value={form.state} onChange={change} aria-invalid={Boolean(fieldErrors.state)}>{['Tamil Nadu', 'Karnataka', 'Maharashtra', 'Delhi', 'Other'].map((item) => <option key={item}>{item}</option>)}</select>{fieldErrors.state && <p className="mt-1 text-xs text-coral">{fieldErrors.state}</p>}</label><Field label={t('occupation')} name="occupation" value={form.occupation} onChange={change} error={fieldErrors.occupation} required /><Field label={t('income')} name="annual_income" type="number" min="0" value={form.annual_income} onChange={change} error={fieldErrors.annual_income} required /></div><fieldset><legend className="label">{t('tags')}</legend><div className="mt-3 flex flex-wrap gap-2">{tagKeys.map((tag) => <label key={tag} className={`cursor-pointer rounded-full border px-3 py-2 text-sm ${form.tags.includes(tag) ? 'border-moss bg-sage text-moss' : 'border-ink/15 bg-white'}`}><input className="sr-only" type="checkbox" checked={form.tags.includes(tag)} onChange={() => toggleTag(tag)} />{t(tag)}</label>)}</div></fieldset>{error && <ErrorMessage message={error} />}<BusyButton type="submit" busy={busy} className="btn-primary w-full">{t('save')}</BusyButton></form>
}

function Field({ label, error, ...props }) { return <label className="label">{label}<input className={`field ${error ? 'border-coral focus:ring-coral' : ''}`} aria-invalid={Boolean(error)} {...props} />{error && <p className="mt-1 text-xs text-coral">{error}</p>}</label> }
