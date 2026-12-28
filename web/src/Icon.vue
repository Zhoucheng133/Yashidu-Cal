<script setup lang="ts">
defineProps<{ name: string }>()
const paths: Record<string, string> = {
  layers: 'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5M2 17l10 5 10-5',
  print: 'M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6zM17 11.5h1',
  download: 'M12 3v12m-5-5 5 5 5-5M3 15v6h18v-6',
  reset: 'M3 11a9 9 0 1 1 2 7M3 4v7h7',
  table: 'M3 4h18v16H3zM3 10h18M3 15h18M10 10v10',
  file: 'M5 2h10l4 4v16H5zM14 2v6h5M9 12h6M9 16h6',
  eye: 'M2 12Q12-4 22 12Q12 28 2 12ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  pin: 'M12 22s8-8 8-13a8 8 0 0 0-16 0c0 5 8 13 8 13ZM15 9a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  check: 'M5 12l5 5 9-10',
}
</script>
<template>
  <svg
    width="18"
    height="18"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.8"
    stroke-linejoin="round"
    stroke-linecap="round"
    aria-hidden="true"
  >
    <path :d="paths[name]" />
  </svg>
</template>
