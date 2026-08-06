import { CheckCircle2, Languages, LogOut } from 'lucide-react'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import ProfileForm from '../components/ProfileForm'
import { useAuth } from '../context/AuthContext'

export default function SettingsPage() {
  const { t, i18n } = useTranslation(); const { logout } = useAuth(); const navigate = useNavigate(); const [saved, setSaved] = useState(false)
  const changeLanguage = (event) => { i18n.changeLanguage(event.target.value); localStorage.setItem('schemefinder-language', event.target.value) }
  const leave = () => { logout(); navigate('/login') }
  return <section className="mx-auto max-w-2xl"><p className="text-sm font-semibold uppercase tracking-[.14em] text-moss">{t('profile')}</p><h1 className="mt-2 text-4xl">{t('settings')}</h1><section className="card mt-8"><div className="flex items-center gap-3"><span className="grid h-10 w-10 place-items-center rounded-xl bg-sage text-moss"><Languages /></span><div><h2 className="text-xl">{t('language')}</h2><p className="text-sm text-ink/60">English, हिन्दी, தமிழ்</p></div></div><label className="sr-only" htmlFor="language">{t('language')}</label><select id="language" className="field" value={i18n.language} onChange={changeLanguage}><option value="en">{t('english')}</option><option value="hi">{t('hindi')}</option><option value="ta">{t('tamil')}</option></select></section><section className="mt-8"><h2 className="mb-4 text-2xl">{t('profile')}</h2>{saved && <p className="mb-3 flex items-center gap-2 text-sm font-semibold text-moss"><CheckCircle2 className="h-4 w-4" />{t('profileSaved')}</p>}<ProfileForm onSaved={() => { setSaved(true); window.scrollTo({ top: 0, behavior: 'smooth' }) }} /></section><button onClick={leave} className="btn mt-8 border border-coral/40 bg-white text-coral hover:bg-coral/10"><LogOut className="h-4 w-4" />{t('logout')}</button></section>
}
