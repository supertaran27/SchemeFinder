import { BookmarkCheck, CheckCircle2 } from 'lucide-react'
import { useCallback, useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { EmptyState, ErrorMessage, LoadingCards } from '../components/Feedback'

export default function SavedPage() {
  const { t } = useTranslation(); const { token } = useAuth(); const [items, setItems] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [updating, setUpdating] = useState('')
  const load = useCallback(async () => { setLoading(true); setError(''); try { setItems((await api.savedSchemes(token)).items) } catch (cause) { setError(cause.message) } finally { setLoading(false) } }, [token]); useEffect(() => { load() }, [load])
  const mark = async (schemeId, application_status) => { setUpdating(schemeId); try { await api.setSavedStatus(token, schemeId, application_status); setItems((current) => current.map((item) => item.scheme.id === schemeId ? { ...item, application_status } : item)) } catch (cause) { setError(cause.message) } finally { setUpdating('') } }
  return <section><p className="text-sm font-semibold uppercase tracking-[.14em] text-moss">{t('profile')}</p><h1 className="mt-2 text-4xl">{t('savedSchemes')}</h1><p className="mt-3 text-ink/60">Track your preparation here; marking a scheme as applied does not submit a government application.</p><div className="mt-8">{loading ? <LoadingCards /> : error ? <ErrorMessage message={error} onRetry={load} /> : !items.length ? <EmptyState><BookmarkCheck className="mx-auto mb-3 text-moss" /><p>{t('noSaved')}</p></EmptyState> : <div className="space-y-4">{items.map(({ scheme, application_status }) => <article key={scheme.id} className="card flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between"><div><div className="flex items-center gap-2"><h2 className="text-xl">{scheme.title}</h2><span className="rounded-full bg-sage px-2 py-0.5 text-xs font-semibold text-moss">{application_status === 'applied' ? t('statusApplied') : t('statusSaved')}</span></div><p className="mt-2 text-sm text-ink/60">{scheme.deadline}</p></div>{application_status === 'applied' ? <span className="flex items-center gap-2 text-sm font-semibold text-moss"><CheckCircle2 className="h-4 w-4" />{t('statusApplied')}</span> : <button disabled={updating === scheme.id} onClick={() => mark(scheme.id, 'applied')} className="btn-primary shrink-0">{t('apply')}</button>}</article>)}</div>}</div></section>
}
