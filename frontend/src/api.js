export async function notesRequest(path = '', method = 'GET', data) {
  const response = await fetch('/api/notes' + path, {
    method,
    headers: data ? { 'Content-Type': 'application/json' } : {},
    body: JSON.stringify(data),
  })
  if (response.status === 404) throw new Error('Заметка больше не существует.')
  if (response.status === 422) throw new Error('Проверьте заполненные поля.')
  if (!response.ok) throw new Error('Сервер недоступен. Повторите попытку.')
  if (response.status !== 204) return response.json()
}
