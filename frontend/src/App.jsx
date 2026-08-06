import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import AppShell from './components/AppShell'
import LoginPage from './pages/LoginPage'
import SignupPage from './pages/SignupPage'
import ProfilePage from './pages/ProfilePage'
import HomePage from './pages/HomePage'
import EligibilityPage from './pages/EligibilityPage'
import SchemeDetailPage from './pages/SchemeDetailPage'
import SavedPage from './pages/SavedPage'
import ChatPage from './pages/ChatPage'
import SettingsPage from './pages/SettingsPage'

function Protected() { const { token, loading } = useAuth(); if (loading) return <div className="grid min-h-screen place-items-center text-moss">Loading SchemeFinder…</div>; return token ? <AppShell /> : <Navigate to="/login" replace /> }

export default function App() { return <Routes><Route path="/login" element={<LoginPage />} /><Route path="/signup" element={<SignupPage />} /><Route element={<Protected />}><Route path="/" element={<HomePage />} /><Route path="/profile" element={<ProfilePage />} /><Route path="/eligible" element={<EligibilityPage />} /><Route path="/schemes/:id" element={<SchemeDetailPage />} /><Route path="/saved" element={<SavedPage />} /><Route path="/chat" element={<ChatPage />} /><Route path="/settings" element={<SettingsPage />} /></Route><Route path="*" element={<Navigate to="/" replace />} /></Routes> }
