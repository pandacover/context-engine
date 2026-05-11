import { Link } from 'react-router'

export function LandingPage() {
  return (
    <section className="grid gap-12 py-24 md:grid-cols-[1.12fr_0.88fr] md:py-32">
      <div className="max-w-4xl opacity-0 animate-[reveal_650ms_cubic-bezier(0.16,1,0.3,1)_forwards]">
        <div className="mb-6 inline-flex rounded-full bg-[#EDF3EC] px-3 py-1 text-xs font-medium uppercase tracking-[0.08em] text-[#346538]">
          Hybrid retrieval workspace
        </div>
        <h1 className="max-w-4xl text-balance font-serif text-6xl leading-[0.95] tracking-[-0.045em] text-[#111111] md:text-8xl">
          Read less noise. Ask better questions.
        </h1>
        <p className="mt-8 max-w-2xl text-pretty text-lg leading-8 text-[#787774]">
          Upload source files, build dense and sparse indexes, and prepare compact context sections for a model to use.
        </p>
        <div className="mt-10 flex flex-col gap-3 sm:flex-row">
          <Link className="inline-flex w-max items-center rounded-[6px] bg-[#111111] px-5 py-3 text-sm font-medium text-white transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] hover:bg-[#333333] active:scale-[0.98]" to="/documents">
            Open documents
          </Link>
          <Link className="inline-flex w-max items-center rounded-[6px] border border-[#EAEAEA] bg-white px-5 py-3 text-sm font-medium text-[#2F3437] transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] hover:bg-[#FBFBFA] active:scale-[0.98]" to="/chat">
            Preview chat
          </Link>
        </div>
      </div>

      <div className="border border-[#EAEAEA] bg-white p-5 opacity-0 transition-shadow duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] animate-[reveal_650ms_cubic-bezier(0.16,1,0.3,1)_120ms_forwards] hover:shadow-[0_2px_8px_rgba(0,0,0,0.04)] md:p-8">
        <div className="mb-8 flex h-8 items-center gap-2 border-b border-[#EAEAEA] pb-4">
          <span className="h-2.5 w-2.5 rounded-full bg-[#EAEAEA]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#EAEAEA]" />
          <span className="h-2.5 w-2.5 rounded-full bg-[#EAEAEA]" />
        </div>
        <p className="font-mono text-xs uppercase tracking-[0.08em] text-[#787774]">Pipeline</p>
        <div className="mt-6 grid gap-3">
          {['Upload files', 'Chunk by format', 'Index dense + sparse', 'Fuse retrieved context'].map((item, index) => (
            <div key={item} className="grid grid-cols-[3rem_1fr] items-center border border-[#EAEAEA] bg-[#FBFBFA] p-4" style={{ '--index': index }}>
              <span className="font-mono text-sm tabular-nums text-[#956400]">0{index + 1}</span>
              <span className="font-medium tracking-[-0.01em] text-[#2F3437]">{item}</span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
