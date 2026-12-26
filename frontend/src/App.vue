<script setup>
import { ref, watch, computed } from 'vue'
import {
  NotebookText, Search, Moon, Sun, Plus, X, Layers, Circle, CircleCheck,
  Pin, ArrowDownWideNarrow, ChevronDown, ChevronLeft, ChevronRight,
  Pencil, Trash2, CalendarDays, SearchX,
} from '@lucide/vue'
import { notesRequest } from './api'
import NoteEditor from './NoteEditor.vue'

const tabs = [
  { label: 'Все', icon: Layers },
  { label: 'Закреплённые', icon: Pin, param: { is_pinned: true } },
  { label: 'Активные', icon: Circle, param: { is_completed: false } },
  { label: 'Выполненные', icon: CircleCheck, param: { is_completed: true } },
]
const sorts = [
  { label: 'Сначала новые', sort_by: 'created_at', order: 'desc' },
  { label: 'Сначала старые', sort_by: 'created_at', order: 'asc' },
  { label: 'По изменению', sort_by: 'updated_at', order: 'desc' },
  { label: 'По сроку', sort_by: 'due_at', order: 'asc' },
]
const dark = ref(localStorage.getItem('theme') === 'dark')
watch(dark, value => {
  document.documentElement.classList.toggle('dark', value)
  localStorage.setItem('theme', value ? 'dark' : 'light')
}, { immediate: true })

const search = ref('')
const tab = ref(0)
const sort = ref(0)
const tag = ref('')
const page = ref(1)
const limit = 12
const notes = ref([])
const total = ref(0)
const loading = ref(true)
const busy = ref(false)
const error = ref('')
const editing = ref(null)
const filtered = computed(() => Boolean(search.value.trim() || tab.value || tag.value))
let requestId = 0

async function load() {
  const id = ++requestId
  loading.value = true
  error.value = ''
  const { sort_by, order } = sorts[sort.value]
  const params = new URLSearchParams({
    ...tabs[tab.value].param, sort_by, order, limit, offset: (page.value - 1) * limit,
  })
  if (search.value.trim()) params.set('q', search.value.trim())
  if (tag.value) params.set('tag', tag.value)
  try {
    const data = await notesRequest('?' + params)
    if (id !== requestId) return
    if (!data.items.length && data.total && page.value > 1) {
      page.value = Math.ceil(data.total / limit)
      return
    }
    notes.value = data.items
    total.value = data.total
  } catch {
    if (id === requestId) error.value = 'Не удалось загрузить заметки. Проверьте подключение к серверу.'
  } finally {
    if (id === requestId) loading.value = false
  }
}

watch([search, tab, sort, tag], () => { page.value = 1 }, { flush: 'sync' })
watch([search, tab, sort, tag, page], ([q], [previous], onCleanup) => {
  ++requestId
  const timer = setTimeout(load, q !== previous ? 250 : 0)
  onCleanup(() => clearTimeout(timer))
})
load()

function reset() {
  search.value = ''
  tab.value = 0
  tag.value = ''
  page.value = 1
}

function saved() {
  if (!editing.value.note_id) {
    reset()
    sort.value = 0
  }
  editing.value = null
  load()
}

async function change(note, fields) {
  if (!fields && !confirm('Удалить заметку «' + (note.title || note.content.slice(0, 40)) + '»?')) return
  busy.value = true
  try {
    await notesRequest('/' + note.note_id, fields ? 'PATCH' : 'DELETE', fields)
    await load()
  } catch (e) {
    error.value = e instanceof TypeError ? 'Нет связи с сервером.' : e.message
  } finally {
    busy.value = false
  }
}

function date(value, time = false) {
  return new Date(value).toLocaleString('ru-RU', {
    day: 'numeric', month: 'short', year: 'numeric',
    ...(time && { hour: '2-digit', minute: '2-digit' }),
  })
}
</script>

<template>
  <header>
    <div class="wrap top">
      <div class="brand"><span><NotebookText :size="24" /></span>Блокнот</div>
      <label class="search">
        <Search :size="19" />
        <input v-model="search" aria-label="Поиск по заметкам" placeholder="Поиск по заметкам..." maxlength="255">
        <button v-if="search" class="icon" aria-label="Очистить поиск" @click="search = ''"><X /></button>
      </label>
      <button class="icon theme" :aria-label="dark ? 'Светлая тема' : 'Тёмная тема'" @click="dark = !dark">
        <Sun v-if="dark" /><Moon v-else />
      </button>
    </div>
  </header>
  <main class="wrap">
    <div class="heading">
      <h1>Мои заметки <span>{{ total }}</span></h1>
      <button class="primary" @click="editing = {}"><Plus :size="20" />Новая заметка</button>
    </div>
    <div class="toolbar">
      <nav aria-label="Фильтр заметок">
        <button v-for="(item, i) of tabs" :key="item.label" :aria-pressed="tab === i" @click="tab = i">
          <component :is="item.icon" :size="17" />{{ item.label }}
        </button>
      </nav>
      <label class="sort">
        <ArrowDownWideNarrow :size="18" />{{ sorts[sort].label }}<ChevronDown :size="15" />
        <select v-model="sort" aria-label="Сортировка">
          <option v-for="(item, i) of sorts" :key="item.label" :value="i">{{ item.label }}</option>
        </select>
      </label>
    </div>
    <button v-if="tag" class="chip active" @click="tag = ''">#{{ tag }} <X :size="15" /></button>

    <section v-if="error" class="empty" role="alert">
      <p>{{ error }}</p><button class="link" @click="load">Повторить</button>
    </section>
    <section v-else-if="!notes.length" class="empty" aria-live="polite">
      <p v-if="loading">Загрузка…</p>
      <template v-else-if="filtered">
        <SearchX :size="48" />
        <h2>Заметок не найдено</h2>
        <button class="link" @click="reset">Сбросить фильтры</button>
      </template>
      <template v-else>
        <img src="./notebook.svg" width="270" alt="">
        <h2>Здесь пока пусто</h2>
        <p>Создайте первую заметку, чтобы сохранить<br>важные мысли и идеи.</p>
        <button class="link" @click="editing = {}"><Plus :size="18" />Создать заметку</button>
      </template>
    </section>
    <section v-else class="grid" :aria-busy="loading">
      <article v-for="note of notes" :key="note.note_id" :class="{ done: note.is_completed }">
        <div class="actions">
          <button class="icon" :disabled="busy" :aria-pressed="note.is_completed"
            :title="note.is_completed ? 'Вернуть в активные' : 'Отметить выполненной'"
            @click="change(note, { is_completed: !note.is_completed })">
            <CircleCheck v-if="note.is_completed" /><Circle v-else />
          </button>
          <time>{{ date(note.created_at) }}</time>
          <button class="icon" :disabled="busy" :aria-pressed="note.is_pinned"
            :title="note.is_pinned ? 'Открепить' : 'Закрепить'" @click="change(note, { is_pinned: !note.is_pinned })">
            <Pin :fill="note.is_pinned ? 'currentColor' : 'none'" />
          </button>
          <button class="icon" title="Редактировать" @click="editing = note"><Pencil /></button>
          <button class="icon danger" title="Удалить" :disabled="busy" @click="change(note)"><Trash2 /></button>
        </div>
        <button class="body" @click="editing = note">
          <strong v-if="note.title">{{ note.title }}</strong>
          <span>{{ note.content }}</span>
        </button>
        <div v-if="note.due_at" class="due" :class="{ late: !note.is_completed && Date.parse(note.due_at) < Date.now() }">
          <CalendarDays :size="15" />{{ date(note.due_at, true) }}
        </div>
        <div v-if="note.tags.length" class="tags">
          <button v-for="value of note.tags" :key="value" class="chip" @click="tag = value">#{{ value }}</button>
        </div>
      </article>
    </section>
    <div v-if="total > limit && !error" class="pagination">
      <button class="icon" :disabled="page === 1" aria-label="Назад" @click="page--"><ChevronLeft /></button>
      {{ page }} из {{ Math.ceil(total / limit) }}
      <button class="icon" :disabled="page * limit >= total" aria-label="Вперёд" @click="page++"><ChevronRight /></button>
    </div>
  </main>
  <NoteEditor v-if="editing" :note="editing" @close="editing = null" @saved="saved" />
</template>
