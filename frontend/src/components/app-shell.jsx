import { NavLink, Outlet } from 'react-router'

const links = [
  { to: '/', label: 'Landing' },
  { to: '/documents', label: 'Documents' },
  { to: '/chat', label: 'Chat' },
]

export function AppShell() {
  return (
    <main className="h-[100dvh] overflow-hidden bg-[#F7F6F3] text-[#2F3437] selection:bg-[#FBF3DB] selection:text-[#111111]">
      <div className="pointer-events-none fixed inset-0 opacity-[0.035] [background-image:radial-gradient(#111_0.7px,transparent_0.7px)] [background-size:18px_18px]" />
      <div className="relative mx-auto flex h-full w-full max-w-7xl flex-col px-4 py-6 md:px-8 xl:px-0">
        <nav className="shrink-0 flex items-center justify-between border-b border-[#EAEAEA] bg-[#F7F6F3]/90 py-4">
          <NavLink to="/" className="font-serif text-xl tracking-[-0.03em] text-[#111111]">
            Context Engine
          </NavLink>
          <div className="flex items-center gap-1">
            {links.map((link) => (
              <NavLink
                key={link.to}
                to={link.to}
                className={({ isActive }) =>
                  `rounded-[6px] px-3 py-2 text-sm transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] active:scale-[0.98] ${
                    isActive ? 'bg-[#111111] text-white' : 'text-[#787774] hover:bg-white hover:text-[#111111]'
                  }`
                }
              >
                {link.label}
              </NavLink>
            ))}
          </div>
        </nav>
        <div className="min-h-0 flex-1 overflow-auto">
          <Outlet />
        </div>
      </div>
    </main>
  )
}
