<script setup>
import { computed, ref, watch } from 'vue'
import { Button, ScrollArea, Skeleton, Tooltip } from 'frappe-ui'
import { sourceColors } from '../sourceColors'
import { useHolidayDrag } from '../useHolidayDrag'
import { List, ListCell, ListHeader, ListHeaderCell, ListRow, ListRows } from 'frappe-ui/list'

const props = defineProps({
  title: { type: String, required: true },
  holidays: { type: Array, required: true },
  actions: { type: Array, required: true },
  emptyText: { type: String, required: true },
  loading: Boolean,
  busy: Boolean,
  showSource: Boolean,
  // Lists with their own heading: { label, holidays, color?, status? }. One with a status takes drops.
  groups: { type: Array, default: null },
})
const emit = defineEmits(['move', 'dropHolidays'])

const selection = ref([])
// A holiday that leaves and comes back must not still be selected.
watch(
  () => props.holidays,
  (holidays) => {
    const names = new Set(holidays.map((holiday) => holiday.name))
    selection.value = selection.value.filter((name) => names.has(name))
  },
)

// One List per group, because a List can only select all the rows of one ListRows.
const lists = computed(() => props.groups ?? [{ label: 'Select all', holidays: props.holidays }])

// An action that changes nothing for a holiday is hidden.
const actionsFor = (holidays) =>
  props.actions.filter((action) => holidays.some((holiday) => holiday.status !== action.status))
const selectedActions = computed(() =>
  actionsFor(props.holidays.filter((holiday) => selection.value.includes(holiday.name))),
)

const { isOver, overList, startDrag, onDragOver, onDragLeave, onDrop } = useHolidayDrag({
  selection,
  drop(names, list) {
    const present = props.holidays.filter((holiday) => names.includes(holiday.name))
    const alreadyInList = present.filter((holiday) => holiday.status === list)
    if (list && alreadyInList.length < names.length) emit('move', names, list)
    else if (!list && !present.length) emit('dropHolidays', names)
  },
})

const dateFormat = new Intl.DateTimeFormat('en-IN', {
  weekday: 'short',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
})

const formatDate = (date) => dateFormat.format(new Date(`${date}T00:00:00`))
</script>

<template>
  <section
    :aria-label="title"
    class="flex h-[70vh] min-h-0 min-w-0 flex-col rounded-6 border lg:h-auto"
    :class="isOver && !overList ? 'border-outline-gray-4 bg-surface-gray-1' : 'border-outline-gray-1'"
    @dragover="onDragOver"
    @dragleave="onDragLeave"
    @drop="onDrop"
  >
    <div class="flex h-12 shrink-0 items-center gap-2 px-3">
      <h2 class="truncate text-base-semibold">{{ title }}</h2>
      <span class="text-sm text-ink-gray-5">{{ holidays.length }}</span>
      <div class="ml-auto flex shrink-0 gap-1"><slot name="action" /></div>
    </div>

    <div v-if="loading" class="space-y-3 p-3">
      <Skeleton v-for="n in 6" :key="n" class="h-8 w-full" />
    </div>
    <p v-else-if="!holidays.length" class="px-6 py-10 text-center text-p-sm text-ink-gray-5">
      {{ emptyText }}
    </p>
    <ScrollArea v-else class="min-h-0 flex-1" viewport-class="px-1 pb-4">
      <div
        v-for="group in lists"
        :key="group.label"
        :data-drop-list="group.status"
        class="rounded-5 pb-4"
        :class="group.status && overList === group.status && 'bg-surface-gray-2'"
      >
        <List
          v-model:selection="selection"
          class="list-row-px-2"
          :columns="['minmax(0,1fr)', 'auto']"
          :row-height="52"
          selectable
        >
          <ListHeader>
            <ListHeaderCell>
              <span :class="group.color">{{ group.label }}</span>
            </ListHeaderCell>
            <ListHeaderCell>
              {{ groups ? group.holidays.length : '' }}
              <template v-if="$slots.groupAction" #suffix>
                <slot name="groupAction" :group="group" />
              </template>
            </ListHeaderCell>
          </ListHeader>
          <ListRows v-slot="{ item, value }" :items="group.holidays">
            <ListRow
              :value="value"
              class="group"
              :draggable="!busy"
              @dragstart="startDrag($event, item)"
            >
              <ListCell>
                <div class="min-w-0">
                  <div class="truncate text-base" :title="item.holiday_name">{{ item.holiday_name }}</div>
                  <div class="mt-1.5 truncate text-sm text-ink-gray-5">
                    {{ formatDate(item.holiday_date) }}
                    <template v-if="showSource">
                      · <span :class="sourceColors[item.source]">{{ item.source }}</span>
                    </template>
                  </div>
                </div>
              </ListCell>
              <ListCell>
                <div
                  class="flex sm:hidden sm:group-focus-within:flex sm:group-hover:flex"
                  @click.stop
                >
                  <Tooltip v-for="action in actionsFor([item])" :key="action.status" :text="action.label">
                    <Button
                      variant="ghost"
                      :icon="action.icon"
                      :aria-label="`${action.label}: ${item.holiday_name}`"
                      :disabled="busy"
                      @click="emit('move', [item.name], action.status)"
                    />
                  </Tooltip>
                </div>
              </ListCell>
            </ListRow>
          </ListRows>
        </List>
        <p v-if="!group.holidays.length" class="px-3 py-8 text-center text-p-sm text-ink-gray-5">
          Drag holidays here.
        </p>
      </div>
    </ScrollArea>

    <div v-if="selection.length" class="flex shrink-0 flex-wrap items-center justify-end gap-2 border-t p-2 pl-3">
      <span class="mr-auto truncate text-sm text-ink-gray-6">{{ selection.length }} selected</span>
      <Button
        v-for="action in selectedActions"
        :key="action.status"
        :label="action.label"
        :disabled="busy"
        @click="emit('move', selection, action.status)"
      />
    </div>
  </section>
</template>
