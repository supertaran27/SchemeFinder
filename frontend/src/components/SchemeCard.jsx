import { ArrowUpRight, Bookmark, CalendarDays, CheckCircle2, Sparkles } from 'lucide-react'
import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { BusyButton } from './Feedback'

export default function SchemeCard({ scheme, eligible = false, onSave, saving = false, saved = false }) {
  const { t } = useTranslation()
  return <article className="card flex h-full flex-col gap-4">
    <div className="flex items-start justify-between gap-3"><div><span className="rounded-full bg-sage px-2.5 py-1 text-xs font-semibold text-moss">{t('prototype')}</span><h3 className="mt-3 text-xl leading-tight">{scheme.title}</h3></div>{eligible && <CheckCircle2 className="shrink-0 text-moss" aria-label={t('verified')} />}</div>
    <p className="text-sm leading-6 text-ink/70">{scheme.short_description}</p>
    <p className="flex items-center gap-2 text-sm font-medium text-ink/70"><CalendarDays className="h-4 w-4 text-coral" />{scheme.deadline}</p>
    {eligible && <div className="rounded-xl bg-sage/60 p-3 text-sm leading-5"><div className="mb-1 flex items-center gap-1.5 font-semibold text-moss"><Sparkles className="h-4 w-4" />{t('aiExplanation')}</div>{scheme.ai_explanation}<p className="mt-2 text-xs text-ink/55">{scheme.ai_source === 'local_fallback' ? 'Local fact-based fallback' : 'Groq-generated from verified facts'}</p></div>}
    <div className="mt-auto flex flex-wrap gap-2"><Link className="btn-secondary" to={`/schemes/${scheme.id}`}>{t('viewDetails')} <ArrowUpRight className="h-4 w-4" /></Link>{onSave && <BusyButton busy={saving} onClick={() => onSave(scheme.id)} className="btn-primary"><Bookmark className="h-4 w-4" />{saved ? t('saved') : t('save')}</BusyButton>}</div>
  </article>
}
