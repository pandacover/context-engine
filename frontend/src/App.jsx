import { BrowserRouter, Route, Routes } from 'react-router'
import { AppShell } from './components/app-shell.jsx'
import { ChatPage } from './pages/chat-page.jsx'
import { DocumentsPage } from './pages/documents-page.jsx'
import { LandingPage } from './pages/landing-page.jsx'
import './App.css'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route index element={<LandingPage />} />
          <Route path="documents" element={<DocumentsPage />} />
          <Route path="chat" element={<ChatPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}

export default App
