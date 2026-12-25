import { computed } from 'vue'
import { toast, useCall } from 'frappe-ui'

const METHOD_URL = '/api/v2/method/holiday_planner.api'

export function download(board) {
  window.location.assign(`/api/method/holiday_planner.api.download_holidays?board=${encodeURIComponent(board)}`)
}

export function useHolidays() {
  const holidays = useCall({ url: `${METHOD_URL}.get_holidays` })
  const moveCall = postCall('move_holidays')
  const importCall = postCall('import_holidays')
  const pasteCall = postCall('paste_holidays')
  const clearCall = postCall('clear_trash')
  const restoreCall = postCall('restore_cleared_holidays')

  const rows = computed(() => holidays.data ?? [])
  const undecided = (source) =>
    rows.value.filter((row) => row.status === 'Undecided' && row.source === source)
  const withStatus = (...statuses) => rows.value.filter((row) => statuses.includes(row.status))

  async function move(names, status, source) {
    await moveCall.submit({ names, status, source })
    await holidays.reload()
  }

  async function clearTrash() {
    await clearCall.submit()
    if (clearCall.error) return
    toast.success('Cleared')
    await holidays.reload()
  }

  async function restoreCleared() {
    await restoreCall.submit()
    if (restoreCall.error) return
    if (!restoreCall.data) return toast.info('Nothing to restore')
    toast.success(`${restoreCall.data} restored`)
    await holidays.reload()
  }

  const importFile = (file, source) => addHolidays(importCall, { file: file.name, source })
  const pasteRows = (text, source) => addHolidays(pasteCall, { text, source })

  async function addHolidays(call, params) {
    await call.submit(params)
    if (call.error) return false
    const { added, skipped } = call.data
    toast.success(`${added} added, ${skipped} already in the list`)
    await holidays.reload()
    return true
  }

  return {
    holidays, undecided, withStatus, move, clearTrash, restoreCleared, importFile,
    pasteRows, restoreCall, moveCall, importCall, pasteCall,
  }
}

function postCall(method) {
  return useCall({
    url: `${METHOD_URL}.${method}`,
    method: 'POST',
    immediate: false,
    onError: (error) => toast.error(error.message),
  })
}
