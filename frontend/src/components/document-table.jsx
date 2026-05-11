export function DocumentTable({ documents, onFiles, status }) {
  const isBusy = status === 'loading' || status === 'uploading'

  return (
    <div className="overflow-hidden border border-[#EAEAEA] bg-white">
      <div className="flex items-center justify-between border-b border-[#EAEAEA] bg-[#FBFBFA] px-5 py-4">
        <div>
          <p className="font-mono text-xs uppercase tracking-[0.08em] text-[#787774]">Document table</p>
          <p className="mt-1 text-sm text-[#787774]">
            {isBusy ? 'Syncing with backend.' : `${documents.length} documents indexed.`}
          </p>
        </div>
        <label className={`rounded-[6px] px-4 py-2.5 text-sm font-medium text-white transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] active:scale-[0.98] ${isBusy ? 'cursor-not-allowed bg-[#787774]' : 'cursor-pointer bg-[#111111] hover:bg-[#333333]'}`}>
          {status === 'uploading' ? 'Uploading' : 'Add document'}
          <input className="sr-only" type="file" multiple accept=".txt,.pdf,.md,.markdown,.json" onChange={onFiles} disabled={isBusy} />
        </label>
      </div>

      <table className="w-full text-left text-sm">
        <thead className="border-b border-[#EAEAEA] bg-white font-mono text-xs uppercase tracking-[0.08em] text-[#787774]">
          <tr>
            <th className="px-5 py-4 font-medium">Document</th>
            <th className="hidden px-5 py-4 font-medium sm:table-cell">Pages</th>
            <th className="px-5 py-4 font-medium">Type</th>
            <th className="px-5 py-4 font-medium">Size</th>
            <th className="px-5 py-4 font-medium">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-[#EAEAEA]">
          {documents.length === 0 && !isBusy ? (
            <tr>
              <td className="px-5 py-10 text-center text-[#787774]" colSpan="5">
                No documents uploaded yet.
              </td>
            </tr>
          ) : null}
          {isBusy ? (
            <tr>
              <td className="px-5 py-6 text-[#787774]" colSpan="5">
                {status === 'uploading' ? 'Uploading and indexing documents.' : 'Loading documents.'}
              </td>
            </tr>
          ) : null}
          {documents.map((doc) => (
            <tr key={doc.id} className="text-[#787774] transition-colors duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] hover:bg-[#FBFBFA]">
              <td className="px-5 py-4 font-medium text-[#2F3437]">{doc.name}</td>
              <td className="hidden px-5 py-4 tabular-nums sm:table-cell">{doc.pages}</td>
              <td className="px-5 py-4">{doc.type}</td>
              <td className="px-5 py-4 font-mono text-xs tabular-nums">{doc.size}</td>
              <td className="px-5 py-4">
                <span className="rounded-full bg-[#EDF3EC] px-3 py-1 text-xs font-medium uppercase tracking-[0.08em] text-[#346538]">
                  {doc.status}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
