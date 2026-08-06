import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import ProfileForm from '../components/ProfileForm'

export default function ProfilePage() { const { t } = useTranslation(); const navigate = useNavigate(); return <section><p className="text-sm font-semibold uppercase tracking-[.14em] text-moss">{t('profile')}</p><h1 className="mt-2 text-4xl">{t('profileSetup')}</h1><p className="mt-3 max-w-xl text-ink/65">{t('profileHint')}</p><div className="mt-8"><ProfileForm onSaved={() => navigate('/')} /></div></section> }
