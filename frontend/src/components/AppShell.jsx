import { Bookmark, Bot, Compass, Leaf, LogOut, Menu, Settings, Sparkles, UserRound, X } from 'lucide-react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useAuth } from '../context/AuthContext'

const navigation = [
  ['/', 'home', Compass], ['/eligible', 'eligible', Sparkles], ['/saved', 'savedSchemes', Bookmark], ['/chat', 'assistant', Bot], ['/settings', 'settings', Settings]
]

export default function AppShell() {
  const { t } = useTranslation(); const { user, logout } = useAuth(); const [open, setOpen] = useState(false); const navigate = useNavigate()
  const leave = () => { logout(); navigate('/login') }
  const links = <nav className="space-y-1">{navigation.map(([to, label, Icon]) => <NavLink end={to === '/'} key={to} to={to} onClick={() => setOpen(false)} className={({ isActive }) => `flex min-h-11 items-center gap-3 rounded-xl px-3 text-sm font-semibold transition ${isActive ? 'bg-sage text-moss' : 'text-ink/65 hover:bg-sage/40 hover:text-moss'}`}><Icon className="h-5 w-5" />{t(label)}</NavLink>)}</nav>
  return <div className="min-h-screen lg:grid lg:grid-cols-[250px_1fr]">
    <aside className="hidden border-r border-ink/10 bg-white p-5 lg:flex lg:flex-col"><Brand />{links}<div className="mt-auto rounded-2xl bg-sage/55 p-4"><p className="font-semibold">{user?.name || t('profile')}</p><p className="mt-1 text-sm text-ink/60">{user?.state || t('completeProfile')}</p><button onClick={leave} className="mt-4 flex items-center gap-2 text-sm font-semibold text-moss"><LogOut className="h-4 w-4" />{t('logout')}</button></div></aside>
    <div className="lg:hidden"><header className="flex h-16 items-center justify-between border-b border-ink/10 bg-white px-4"><Brand compact /><button aria-label="Open navigation" onClick={() => setOpen(true)} className="btn-secondary !min-h-0 !p-2"><Menu /></button></header>{open && <div className="fixed inset-0 z-50 bg-ink/35" onClick={() => setOpen(false)}><aside className="h-full w-72 bg-white p-5 shadow-lift" onClick={(event) => event.stopPropagation()}><div className="mb-8 flex items-center justify-between"><Brand compact /><button aria-label="Close navigation" onClick={() => setOpen(false)}><X /></button></div>{links}<button onClick={leave} className="mt-6 flex items-center gap-2 text-sm font-semibold text-moss"><LogOut className="h-4 w-4" />{t('logout')}</button></aside></div>}</div>
    <main className="mx-auto w-full max-w-6xl px-4 py-7 sm:px-7 lg:px-10"><Outlet /></main>
  </div>
}

function Brand({ compact = false }) { const { t } = useTranslation(); return <div className={`flex items-center gap-2 ${compact ? '' : 'mb-10'}`}><span className="grid h-10 w-10 place-items-center rounded-xl bg-moss text-white"><Leaf className="h-5 w-5" /></span>{!compact || <span className="font-semibold">{t('appName')}</span>}{!compact && <div><p className="font-bold tracking-tight">{t('appName')}</p><p className="text-xs text-ink/55">{t('tagline')}</p></div>}</div> }
