<script setup>
import { onMounted, ref } from 'vue'
import { X } from '@lucide/vue'
import { notesRequest } from './api'

const { note } = defineProps({ note: Object })
const emit = defineEmits(['close', 'saved'])
const modal = ref(null)
const title = ref(note.title || '')
const content = ref(note.content || '')
const initialTags = note.tags?.join(', ') || ''
const tags = ref(initialTags)
const pinned = ref(note.is_pinned || false)
const completed = ref(note.is_completed || false)
const saving = ref(false)
const error = ref('')

function localTime(value) {
  if (!value) return ''
  const date = new Date(value)
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16)
}
const initialDue = localTime(note.due_at)
const due = ref(initialDue)

onMounted(() => modal.value.showModal())

async function save() {
  if (saving.value) return
  const list = tags.value.split(',').map(t => t.trim()).filter(Boolean)
  if (!content.value.trim()) {
    error.value = 'Введите текст заметки.'
    return
  }
  if (list.length > 20 || list.some(t => t.length > 40)) {
    error.value = 'Можно добавить до 20 тегов по 40 символов.'
    return
  }
  const data = {}
  const newTitle = title.value.trim() || null
  if (newTitle !== note.title) data.title = newTitle
  if (content.value !== note.content) data.content = content.value
  if (pinned.value !== note.is_pinned) data.is_pinned = pinned.value
  if (completed.value !== note.is_completed) data.is_completed = completed.value
  if (tags.value !== initialTags) data.tags = list
  if (due.value !== initialDue) {
    data.due_at = due.value ? new Date(due.value).toISOString() : null
  }

  saving.value = true
  try {
    if (note.note_id) {
      if (Object.keys(data).length) await notesRequest('/' + note.note_id, 'PATCH', data)
    } else {
      await notesRequest('', 'POST', data)
    }
    emit('saved')
  } catch (e) {
    error.value = e instanceof TypeError ? 'Нет связи с сервером.' : e.message
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <dialog ref="modal" aria-labelledby="editor-heading" @cancel.prevent="!saving && emit('close')">
    <form @submit.prevent="save">
      <div class="heading">
        <h2 id="editor-heading">{{ note.note_id ? 'Редактировать заметку' : 'Новая заметка' }}</h2>
        <button type="button" class="icon" aria-label="Закрыть" :disabled="saving" @click="emit('close')"><X /></button>
      </div>
      <label>Заголовок<input v-model="title" maxlength="255" placeholder="Без заголовка" autofocus></label>
      <label>Текст<textarea v-model="content" rows="6" placeholder="О чём хотите записать?" required></textarea></label>
      <label>Теги<input v-model="tags" placeholder="Через запятую"></label>
      <label>Срок<input v-model="due" type="datetime-local" max="9999-12-31T23:59"></label>
      <div class="checks">
        <label><input v-model="pinned" type="checkbox">Закрепить</label>
        <label><input v-model="completed" type="checkbox">Выполнено</label>
      </div>
      <p v-if="error" class="late" role="alert">{{ error }}</p>
      <footer>
        <button type="button" :disabled="saving" @click="emit('close')">Отмена</button>
        <button class="primary" :disabled="saving">{{ saving ? 'Сохранение…' : 'Сохранить' }}</button>
      </footer>
    </form>
  </dialog>
</template>
