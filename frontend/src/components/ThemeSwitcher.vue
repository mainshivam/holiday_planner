<script setup>
import { computed } from 'vue'
import { Button, Dropdown, useColorScheme } from 'frappe-ui'

const { colorScheme, setColorScheme } = useColorScheme()

const themes = [
  { value: 'light', label: 'Light', icon: 'lucide-sun' },
  { value: 'dark', label: 'Dark', icon: 'lucide-moon' },
  { value: 'system', label: 'System', icon: 'lucide-monitor' },
]

const current = computed(() => themes.find((theme) => theme.value === colorScheme.value))
const options = computed(() =>
  themes.map(({ value, label, icon }) => ({
    label,
    icon,
    selected: value === colorScheme.value,
    onClick: () => setColorScheme(value),
  })),
)
</script>

<template>
  <Dropdown :options="options" align="end">
    <Button variant="ghost" :icon="current.icon" :aria-label="`Theme: ${current.label}`" />
  </Dropdown>
</template>
