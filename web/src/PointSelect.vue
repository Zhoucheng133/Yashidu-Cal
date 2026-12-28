<script setup lang="ts">
import { ref } from 'vue'
import Icon from './Icon.vue'

const count = defineModel<number>({ required: true })
const emit = defineEmits<{ change: [] }>()
const open = ref(false)
const active = ref(count.value)

function toggle() {
  active.value = count.value
  open.value = !open.value
}
function choose(n: number) {
  if (n !== count.value) {
    count.value = n
    emit('change')
  }
  open.value = false
}
function jump(n: number) {
  open.value = true
  active.value = n
}
function move(step: number) {
  if (!open.value) return toggle()
  active.value = Math.max(1, Math.min(6, active.value + step))
}
</script>

<template>
  <div class="picker ml-auto flex items-center gap-3">
    <span id="count-label">测点数量</span>
    <button
      type="button"
      role="combobox"
      aria-labelledby="count-label"
      aria-controls="counts"
      :aria-expanded="open"
      :aria-activedescendant="open ? 'point-' + active : undefined"
      @click="toggle"
      @blur="open = false"
      @keydown.down.prevent="move(1)"
      @keydown.up.prevent="move(-1)"
      @keydown.home.prevent="jump(1)"
      @keydown.end.prevent="jump(6)"
      @keydown.esc.prevent="open = false"
      @keydown.enter.prevent="open ? choose(active) : toggle()"
      @keydown.space.prevent="open ? choose(active) : toggle()"
    >
      {{ count }} 个
      <svg
        width="15"
        height="15"
        viewBox="0 0 16 16"
        fill="none"
        aria-hidden="true"
      >
        <path
          d="m4 6 4 4 4-4"
          stroke="currentColor"
          stroke-linecap="round"
          stroke-width="1.6"
        />
      </svg>
    </button>
    <Transition name="dropdown">
      <ul
        v-show="open"
        id="counts"
        role="listbox"
        aria-labelledby="count-label"
        @mousedown.prevent
      >
        <li
          v-for="n in 6"
          :id="'point-' + n"
          :key="n"
          role="option"
          :aria-selected="count === n"
          :class="{ highlight: active === n }"
          @pointermove="active = n"
          @click="choose(n)"
        >
          {{ n }} 个 <Icon v-if="n === count" name="check" />
        </li>
      </ul>
    </Transition>
  </div>
</template>

<style scoped>
.picker {
  position: relative;
  color: #465b5c;
  font-size: 13px;
}
button {
  height: 34px;
  min-width: 90px;
  padding: 0 12px;
  justify-content: space-between;
  font-size: 14px;
}
button svg {
  transition: transform 0.2s;
}
button[aria-expanded='true'] {
  border-color: #58ad96;
  box-shadow: 0 0 0 3px #10876914;
  color: var(--green);
}
button[aria-expanded='true'] svg {
  transform: rotate(180deg);
}
ul {
  position: absolute;
  right: 0;
  top: calc(100% + 7px);
  width: 120px;
  background: white;
  padding: 5px;
  border: 1px solid var(--line);
  border-radius: 12px;
  box-shadow: 0 8px 28px #113c3524;
  z-index: 5;
  transform-origin: top right;
  font-size: 14px;
}
li {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 11px;
  height: 38px;
  cursor: pointer;
  border-radius: 7px;
}
.highlight {
  background: #f0f5f6;
}
li[aria-selected='true'] {
  color: var(--green);
  font-weight: 600;
  background: #e7f6f0;
}
.dropdown-enter-active,
.dropdown-leave-active {
  transition:
    opacity 0.16s,
    transform 0.18s;
}
.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-5px) scale(0.96);
}
</style>
