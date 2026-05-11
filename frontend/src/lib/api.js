const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, options)

  if (!response.ok) {
    let message = `Request failed with status ${response.status}`
    try {
      const error = await response.json()
      message = error.detail ?? message
    } catch {
      // keep default message
    }
    throw new Error(message)
  }

  return response.json()
}

export async function getDocuments() {
  return request('/documents')
}

export async function uploadDocuments(files) {
  const formData = new FormData()
  files.forEach((file) => formData.append('files', file))

  return request('/documents', {
    method: 'POST',
    body: formData,
  })
}

export async function sendChatMessage(messages) {
  return request('/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages }),
  })
}
