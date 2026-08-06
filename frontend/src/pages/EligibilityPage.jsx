import { CheckCircle2, ShieldCheck, Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useCallback, useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import SchemeCard from '../components/SchemeCard'
import { EmptyState, ErrorMessage, LoadingCards } from '../components/Feedback'

export default function EligibilityPage() {
  const { t } = useTranslation(); const { token, user } = useAuth(); const [items, setItems] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [saving, setSaving] = useState('')
  const load = useCallback(async () => { if (!user?.profile_complete) { setLoading(false); return } setLoading(true); setError(''); try { setItems((await api.eligibleSchemes(token)).items) } catch (cause) { setError(cause.message) } finally { setLoading(false) } }, [token, user?.profile_complete])
  useEffect(() => { load() }, [load])
  const save = async (id) => { setSaving(id); try { await api.toggleSaved(token, id) } catch (cause) { setError(cause.message) } finally { setSaving('') } }
  return <section><div className="rounded-3xl border border-moss/15 bg-sage/45 p-6 sm:p-8"><div className="flex gap-4"><span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-moss text-white"><ShieldCheck /></span><div><p className="text-sm font-semibold text-moss">{t('rulesDecide')}</p><h1 className="mt-1 text-4xl">{t('eligible')}</h1><p className="mt-3 max-w-2xl text-sm leading-6 text-ink/70"><strong>{t('verified')}:</strong> a deterministic backend check of the prototype rules. <strong>{t('aiExplanation')}:</strong> plain-language wording generated only from verified facts.</p></div></div></div><div className="mt-8">{loading ? <LoadingCards /> : error ? <ErrorMessage message={error} onRetry={load} /> : !user?.profile_complete ? <EmptyState><p>{t('completeProfile')}</p><Link className="btn-primary mt-4" to="/profile">{t('profileSetup')}</Link></EmptyState> : items.length ? <div className="grid gap-4 md:grid-cols-2">{items.map((scheme) => <SchemeCard key={scheme.id} scheme={scheme} eligible onSave={save} saving={saving === scheme.id} />)}</div> : <EmptyState><CheckCircle2 className="mx-auto mb-3 text-moss" /><p>{t('noEligible')}</p><Link className="btn-secondary mt-4" to="/profile">{t('profile')}</Link></EmptyState>}</div></section>
}
