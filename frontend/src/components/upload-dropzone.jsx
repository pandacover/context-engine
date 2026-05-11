export function UploadDropzone({ onFiles }) {
  return (
    <label className="mt-7 flex min-h-52 cursor-pointer flex-col items-start justify-center border border-dashed border-[#D8D7D3] bg-[#FBFBFA] px-6 py-10 transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] hover:bg-white hover:shadow-[0_2px_8px_rgba(0,0,0,0.04)]">
      <span className="mb-5 grid h-12 w-12 place-items-center rounded-[8px] bg-[#E1F3FE] text-lg font-semibold text-[#1F6C9F]">+</span>
      <span className="text-lg font-medium tracking-[-0.02em] text-[#111111]">Drop knowledge files here</span>
      <span className="mt-2 max-w-md text-sm leading-6 text-[#787774]">TXT, PDF, Markdown, and JSON documents will be chunked and indexed by the backend pipeline.</span>
      <input className="sr-only" type="file" multiple accept=".txt,.pdf,.md,.markdown,.json" onChange={onFiles} />
    </label>
  )
}
