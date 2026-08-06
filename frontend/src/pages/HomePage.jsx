import { ArrowRight, Compass, Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useCallback, useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import SchemeCard from '../components/SchemeCard'
import { ErrorMessage, LoadingCards } from '../components/Feedback'

export default function HomePage() {
  const { t } = useTranslation(); const { user, token } = useAuth(); const [schemes, setSchemes] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [saved, setSaved] = useState(new Set()); const [saving, setSaving] = useState('')
  const load = useCallback(async () => { setLoading(true); setError(''); try { const [all, savedResponse] = await Promise.all([api.allSchemes(), token ? api.savedSchemes(token) : Promise.resolve({ items: [] })]); setSchemes(all.items); setSaved(new Set(savedResponse.items.map((item) => item.scheme.id))) } catch (cause) { setError(cause.message) } finally { setLoading(false) } }, [token])
  useEffect(() => { load() }, [load])
  const relevant = useMemo(() => schemes.filter((scheme) => { const rules = scheme.eligibility; return (!rules.allowed_states.length || rules.allowed_states.includes(user?.state)) && (!rules.allowed_genders.length || rules.allowed_genders.includes(user?.gender)) }).slice(0, 3), [schemes, user])
  const save = async (id) => { setSaving(id); try { const response = await api.toggleSaved(token, id); setSaved((current) => { const next = new Set(current); response.saved ? next.add(id) : next.delete(id); return next }) } catch (cause) { setError(cause.message) } finally { setSaving('') } }
  return <section className="space-y-10"><header className="rounded-3xl bg-moss px-6 py-8 text-white sm:px-9"><p className="text-sm font-semibold text-sage">{t('welcome')}{user?.name ? `, ${user.name}` : ''}</p><h1 className="mt-2 max-w-xl text-4xl leading-tight sm:text-5xl">{t('discover')}</h1><p className="mt-4 max-w-xl leading-6 text-white/75">{t('demoData')}</p><Link to="/eligible" className="btn mt-6 bg-white text-moss hover:bg-sage"><Sparkles className="h-4 w-4" />{t('eligible')}<ArrowRight className="h-4 w-4" /></Link></header>{!user?.profile_complete && <div className="card flex flex-col justify-between gap-4 border-coral/30 sm:flex-row sm:items-center"><div><p className="font-semibold">{t('completeProfile')}</p><p className="mt-1 text-sm text-ink/60">{t('profileHint')}</p></div><Link className="btn-primary shrink-0" to="/profile">{t('profileSetup')}</Link></div>}{error && <ErrorMessage message={error} onRetry={load} />}{loading ? <LoadingCards /> : <><SectionTitle icon={<Compass className="h-5 w-5" />} title={t('relevant')} /><p className="-mt-6 max-w-2xl text-sm leading-6 text-ink/60">{t('discoveryNote')}</p><div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{relevant.map((scheme) => <SchemeCard key={scheme.id} scheme={scheme} onSave={token ? save : null} saved={saved.has(scheme.id)} saving={saving === scheme.id} />)}</div><SectionTitle icon={<Sparkles className="h-5 w-5" />} title={t('allSchemes')} /><div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{schemes.map((scheme) => <SchemeCard key={scheme.id} scheme={scheme} onSave={token ? save : null} saved={saved.has(scheme.id)} saving={saving === scheme.id} />)}</div></>}</section>
}

function SectionTitle({ icon, title }) { return <div className="flex items-center gap-2"><span className="text-moss">{icon}</span><h2 className="text-2xl">{title}</h2></div> }
