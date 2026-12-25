<script setup>
import { ref } from 'vue'
import { Button, Dialog, Textarea, Tooltip } from 'frappe-ui'

const props = defineProps({
  title: { type: String, required: true },
  submit: { type: Function, required: true },
  loading: Boolean,
})

const open = ref(false)
const text = ref('')

async function add() {
  if (!(await props.submit(text.value))) return
  text.value = ''
  open.value = false
}
</script>

<template>
  <Tooltip text="Paste from Excel">
    <Button icon="lucide-clipboard-paste" :aria-label="`Paste ${title}`" @click="open = true" />
  </Tooltip>
  <Dialog v-model:open="open" :title="`Paste ${title}`">
    <Textarea
      v-model="text"
      label="Rows from Excel"
      description="Copy the date and holiday name cells, with or without the header row. Dates need a year. 02-10-2027 means 2 October."
      :rows="10"
    />
    <template #actions>
      <div class="flex justify-end">
        <Button
          variant="solid"
          label="Add holidays"
          :disabled="!text.trim()"
          :loading="loading"
          @click="add"
        />
      </div>
    </template>
  </Dialog>
</template>
