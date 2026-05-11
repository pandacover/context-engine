import { useEffect, useState } from 'react'
import { DocumentTable } from '../components/document-table.jsx'
import { getDocuments, uploadDocuments } from '../lib/api.js'

function documentFromApi(document) {
  return {
    id: document.metadata?.source ?? document.filename,
    name: document.filename,
    pages: document.metadata?.pages ?? '1',
    type: (document.extension || document.metadata?.format || 'Unknown').replace('.', '').toUpperCase(),
    size: '—',
    status: 'Indexed',
  }
}

export function DocumentsPage() {
  const [documents, setDocuments] = useState([])
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')

  useEffect(() => {
    async function loadDocuments() {
      try {
        setStatus('loading')
        const response = await getDocuments()
        setDocuments(response.documents.map(documentFromApi))
        setStatus('idle')
      } catch (err) {
        setError(err.message)
        setStatus('error')
      }
    }

    loadDocuments()
  }, [])

  async function handleFiles(event) {
    const files = Array.from(event.target.files ?? [])
    if (!files.length) return

    try {
      setError('')
      setStatus('uploading')
      const response = await uploadDocuments(files)
      setDocuments((current) => [...response.documents.map(documentFromApi), ...current])
      setStatus('idle')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    } finally {
      event.target.value = ''
    }
  }

  return (
    <section className="py-8 md:py-10 opacity-0 animate-[reveal_650ms_cubic-bezier(0.16,1,0.3,1)_forwards]">
      {error ? (
        <div className="mb-4 border border-[#F4CDCF] bg-[#FDEBEC] px-4 py-3 text-sm text-[#9F2F2D]">
          {error}
        </div>
      ) : null}
      <DocumentTable documents={documents} onFiles={handleFiles} status={status} />
    </section>
  )
}
