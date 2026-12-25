<script setup>
import { computed } from 'vue'
import { Button, ErrorMessage, FileUploader, Tooltip, dialog, toast } from 'frappe-ui'
import HolidayColumn from './components/HolidayColumn.vue'
import PasteDialog from './components/PasteDialog.vue'
import ThemeSwitcher from './components/ThemeSwitcher.vue'
import { sourceColors } from './sourceColors'
import { download, useHolidays } from './useHolidays'

const {
  holidays, undecided, withStatus, move, clearTrash, restoreCleared, importFile,
  pasteRows, restoreCall, moveCall, importCall, pasteCall,
} = useHolidays()

const decidedLists = computed(() => [
  { label: 'Final', status: 'Final', holidays: withStatus('Final') },
  { label: 'Optional', status: 'Final Optional', holidays: withStatus('Final Optional') },
])

const notNeededBySource = computed(() =>
  ['Govt', 'Optional']
    .map((source) => ({
      label: source,
      color: sourceColors[source],
      holidays: withStatus('Trash').filter((holiday) => holiday.source === source),
    }))
    .filter((group) => group.holidays.length),
)

function confirmClear() {
  const count = withStatus('Trash').length
  dialog.danger({
    title: 'Clear holidays not needed?',
    message: `This deletes ${count} ${count === 1 ? 'holiday' : 'holidays'}. You can restore them later.`,
    confirmLabel: 'Clear',
    onConfirm: clearTrash,
  })
}

// The server picks the decided list that matches the govt list of each holiday.
const toDecided = { label: 'Add to decided', icon: 'lucide-check', status: 'Decided' }
const toFinal = { label: 'Make final', icon: 'lucide-arrow-up', status: 'Final' }
const toOptional = { label: 'Make optional', icon: 'lucide-arrow-down', status: 'Final Optional' }
const toTrash = { label: 'Not needed', icon: 'lucide-trash-2', status: 'Trash' }
const moveBack = { label: 'Move back', icon: 'lucide-undo-2', status: 'Undecided' }

const sourceColumns = [
  { source: 'Govt', title: 'Govt Holidays' },
  { source: 'Optional', title: 'Optional Holidays' },
]
</script>

<template>
  <div class="flex min-h-screen flex-col bg-surface-base text-ink-gray-8 lg:h-screen">
    <header class="flex min-h-12 items-center justify-between border-b px-3 sm:px-5">
      <h1 class="text-lg-semibold">Holiday Planner</h1>
      <ThemeSwitcher />
    </header>

    <ErrorMessage v-if="holidays.error" class="px-3 pt-4 sm:px-5" :message="holidays.error" />

    <main class="grid min-h-0 flex-1 gap-3 p-3 sm:grid-cols-2 sm:p-5 lg:grid-cols-4 lg:grid-rows-1">
      <HolidayColumn
        v-for="column in sourceColumns"
        :key="column.source"
        :title="column.title"
        :holidays="undecided(column.source)"
        :actions="[toDecided, toTrash]"
        :loading="!holidays.isFinished"
        :busy="moveCall.loading"
        empty-text="Nothing left to decide. Paste rows from Excel, or import a CSV or XLSX file with the columns Date and Holiday Name."
        @move="move"
        @drop-holidays="(names) => move(names, 'Undecided', column.source)"
      >
        <template #action>
          <PasteDialog
            :title="column.title"
            :loading="pasteCall.loading"
            :submit="(text) => pasteRows(text, column.source)"
          />
          <FileUploader
            :file-types="['.csv', '.xlsx']"
            @success="(file) => importFile(file, column.source)"
            @failure="() => toast.error('Could not upload the file')"
          >
            <template #default="{ openFileSelector, uploading }">
              <Tooltip text="Import a file">
                <Button
                  icon="lucide-upload"
                  :aria-label="`Import ${column.title}`"
                  :loading="uploading || importCall.loading"
                  @click="openFileSelector"
                />
              </Tooltip>
            </template>
          </FileUploader>
        </template>
      </HolidayColumn>

      <HolidayColumn
        title="Decided Holidays"
        :holidays="withStatus('Final', 'Final Optional')"
        :actions="[toFinal, toOptional, moveBack, toTrash]"
        :loading="!holidays.isFinished"
        :busy="moveCall.loading"
        show-source
        :groups="decidedLists"
        empty-text="Holidays you add to decided show here."
        @move="move"
        @drop-holidays="(names) => move(names, 'Decided')"
      >
        <template #groupAction="{ group }">
          <Button
            size="xs"
            icon-left="lucide-download"
            label="Download"
            :aria-label="`Download decided ${group.label} holidays`"
            :disabled="!group.holidays.length"
            @click="download(group.status)"
          />
        </template>
      </HolidayColumn>

      <HolidayColumn
        title="Not Needed"
        :holidays="withStatus('Trash')"
        :actions="[moveBack, toDecided]"
        :loading="!holidays.isFinished"
        :busy="moveCall.loading"
        :groups="notNeededBySource"
        empty-text="Holidays you do not need show here."
        @move="move"
        @drop-holidays="(names) => move(names, 'Trash')"
      >
        <template #action>
          <Tooltip text="Restore cleared holidays">
            <Button
              icon="lucide-archive-restore"
              aria-label="Restore cleared holidays"
              :loading="restoreCall.loading"
              @click="restoreCleared"
            />
          </Tooltip>
          <Button
            label="Clear"
            icon-left="lucide-trash-2"
            :disabled="!withStatus('Trash').length"
            @click="confirmClear"
          />
        </template>
      </HolidayColumn>
    </main>
  </div>
</template>
