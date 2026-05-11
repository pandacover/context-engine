import { useState } from 'react'
import { Streamdown } from 'streamdown'
import { sendChatMessage } from '../lib/api.js'

export function ChatPanel() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Upload documents, then ask a question. The retrieval context will appear here once connected.' },
  ])
  const [input, setInput] = useState('')
  const [status, setStatus] = useState('idle')
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    const query = input.trim()
    if (!query || status === 'sending') return

    const nextMessages = [...messages, { role: 'user', content: query }]
    setMessages(nextMessages)
    setInput('')
    setError('')
    setStatus('sending')

    try {
      const response = await sendChatMessage(nextMessages)
      setMessages(response.messages)
      setStatus('idle')
    } catch (err) {
      setError(err.message)
      setStatus('error')
    }
  }

  return (
    <aside className="flex h-full min-h-0 flex-col opacity-0 animate-[reveal_650ms_cubic-bezier(0.16,1,0.3,1)_120ms_forwards]">
      <div className="min-h-0 flex-1 overflow-auto pr-2">
        <div className="flex min-h-full flex-col gap-4">
          {messages.map((message, index) => (
            <div
              key={`${message.role}-${index}`}
              className={`max-w-[84%] border p-4 text-sm leading-6 ${
                message.role === 'user'
                  ? 'ml-auto border-[#DCE8DB] bg-[#EDF3EC] text-[#346538]'
                  : 'border-[#EAEAEA] bg-white text-[#787774]'
              }`}
            >
              <Streamdown>{message.content}</Streamdown>
            </div>
          ))}
          {status === 'sending' ? (
            <div className="grid max-w-[84%] gap-3 border border-[#EAEAEA] bg-white p-4">
              <div className="h-3 w-2/3 bg-[#EAEAEA]" />
              <div className="h-3 w-5/6 bg-[#EAEAEA]" />
              <div className="h-3 w-1/2 bg-[#EAEAEA]" />
            </div>
          ) : null}
          {error ? (
            <div className="max-w-[84%] border border-[#F4CDCF] bg-[#FDEBEC] p-4 text-sm leading-6 text-[#9F2F2D]">
              <Streamdown>{error}</Streamdown>
            </div>
          ) : null}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="mt-4 shrink-0 border border-[#EAEAEA] bg-white p-2 md:mt-6">
        <div className="flex items-center gap-3 bg-[#FBFBFA] p-2 pl-4">
          <input
            className="min-w-0 flex-1 bg-transparent text-sm text-[#2F3437] outline-none placeholder:text-[#787774]"
            placeholder="Ask a question about your documents..."
            value={input}
            onChange={(event) => setInput(event.target.value)}
            disabled={status === 'sending'}
          />
          <button
            type="submit"
            disabled={status === 'sending' || !input.trim()}
            className="rounded-[6px] bg-[#111111] px-5 py-3 text-sm font-medium text-white transition-all duration-300 ease-[cubic-bezier(0.16,1,0.3,1)] hover:bg-[#333333] disabled:bg-[#EAEAEA] disabled:text-[#787774]"
          >
            {status === 'sending' ? 'Sending' : 'Send'}
          </button>
        </div>
      </form>
    </aside>
  )
}
