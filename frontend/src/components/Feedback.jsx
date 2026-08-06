import { AlertCircle, Inbox, LoaderCircle } from 'lucide-react'
import { useTranslation } from 'react-i18next'

export function LoadingCards() { return <div className="grid gap-4 md:grid-cols-2"><div className="skeleton h-52" /><div className="skeleton h-52" /></div> }
export function ErrorMessage({ message, onRetry }) { const { t } = useTranslation(); return <div role="alert" className="card border-coral/40 text-sm"><div className="flex gap-3"><AlertCircle className="mt-0.5 text-coral" /><div><p>{message || t('error')}</p>{onRetry && <button className="mt-3 text-sm font-semibold text-moss underline" onClick={onRetry}>{t('retry')}</button>}</div></div></div> }
export function EmptyState({ children }) { return <div className="card border-dashed text-center text-sm text-ink/60"><Inbox className="mx-auto mb-3 text-moss" />{children}</div> }
export function BusyButton({ children, busy, ...props }) { const { t } = useTranslation(); return <button {...props} disabled={busy || props.disabled} className={`${props.className || 'btn-primary'} disabled:opacity-60`}>{busy && <LoaderCircle className="h-4 w-4 animate-spin" />}{busy ? t('loading') : children}</button> }
