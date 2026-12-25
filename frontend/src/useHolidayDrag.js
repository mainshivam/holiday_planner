import { ref } from 'vue'

// Browsers hide the dragged data until the drop, but they show its type.
const DRAG_TYPE = 'application/x-holidays'

export function useHolidayDrag({ selection, drop }) {
  const isOver = ref(false)
  // The list inside the column that would take the drop, if the column has lists.
  const overList = ref(null)
  const listAt = (event) => event.target.closest('[data-drop-list]')?.dataset.dropList ?? null
  const carriesHolidays = (event) => event.dataTransfer.types.includes(DRAG_TYPE)

  function startDrag(event, holiday) {
    const names = selection.value.includes(holiday.name) ? selection.value : [holiday.name]
    event.dataTransfer.setData(DRAG_TYPE, JSON.stringify(names))
    event.dataTransfer.effectAllowed = 'move'
    if (names.length > 1) showCount(event, names.length)
  }

  function onDragOver(event) {
    if (!carriesHolidays(event)) return
    event.preventDefault()
    isOver.value = true
    overList.value = listAt(event)
  }

  function onDragLeave(event) {
    if (!event.currentTarget.contains(event.relatedTarget)) reset()
  }

  function onDrop(event) {
    if (!carriesHolidays(event)) return
    event.preventDefault()
    reset()
    drop(JSON.parse(event.dataTransfer.getData(DRAG_TYPE)), listAt(event))
  }

  function reset() {
    isOver.value = false
    overList.value = null
  }

  return { isOver, overList, startDrag, onDragOver, onDragLeave, onDrop }
}

function showCount(event, count) {
  const label = document.createElement('div')
  label.textContent = `${count} holidays`
  label.className =
    'fixed -left-96 top-0 rounded-4 bg-surface-gray-10 px-3 py-2 text-base text-ink-base'
  document.body.append(label)
  event.dataTransfer.setDragImage(label, 0, 0)
  // The browser copies the label after this event ends.
  setTimeout(() => label.remove())
}
