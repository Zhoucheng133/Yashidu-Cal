<script setup lang="ts">
import { ref, watch, computed } from 'vue'
import PointSelect from './PointSelect.vue'
import Icon from './Icon.vue'
import Landscape from './Landscape.vue'

type Cells = Record<string, string | number>
type Template = {
  rows: [string, number, number, string | number][][]
  widths: number[]
  heights: number[]
  cells: Cells
}
const template = ref<Template>(),
  cells = ref<Cells>({}),
  values = ref<Cells>({})
const count = ref(6),
  tab = ref(0),
  error = ref(''),
  warnings = ref<string[]>([])
const busy = ref(true),
  downloading = ref(false),
  dirty = ref(false)
const points = computed(() => Array.from('FHJLNP'.slice(0, count.value)))
const tabs = [
  ['table', '试验数据'],
  ['file', '工程信息'],
  ['eye', '打印预览'],
] as const
const fields = [
  ['C2', '工程名称'],
  ['L2', '合同号'],
  ['P2', '编号'],
  ['C4', '任务单号'],
  ['C5', '试验日期'],
  ['C9', '施工单位'],
  ['C10', '现场桩号'],
  ['K9', '工程部位'],
  ['K10', '试样描述'],
  ['K4', '试验环境'],
  ['K5', '试验设备'],
  ['C6', '试验规程'],
  ['C7', '评定标准'],
  ['K6', '试验人员'],
  ['K7', '复核人员'],
  ['D12', '设计灰剂量 (%)'],
  ['I12', '最大干密度 (g/cm³)'],
  ['P12', '最佳含水量 (%)'],
  ['C13', '压实度标准 (%)'],
  ['D13', '极值要求（整栏）'],
  ['F13', '测定方法（整栏）'],
  ['M13', '结构层次（整栏）'],
] as const
const groups = [
  {
    title: '现场试验数据',
    rows: [
      [14, '取样桩号', ''],
      [15, '灰剂量试验盒号', ''],
      [16, '量砂的单位重', 'g/cm³'],
      [17, '灌入试洞前桶内砂质量', 'g'],
      [18, '灌砂后桶内剩余砂质量', 'g'],
      [19, '圆锥体及基板表面砂质量', 'g'],
      [21, '填满试洞所需砂质量', 'g'],
      [23, '土或稳定土湿质量', 'g'],
      [24, '湿密度', 'g/cm³'],
      [25, '含水量', '%'],
      [26, '干密度', 'g/cm³'],
      [27, '实测石灰剂量', '%'],
      [28, '取用最大干密度', 'g/cm³'],
      [29, '压实度', '%'],
    ],
  },
  {
    title: '含水量测定',
    rows: [
      [30, '盒号', ''],
      [31, '盒 + 湿料重', 'g'],
      [32, '盒 + 干料重', 'g'],
      [33, '盒重', 'g'],
      [34, '水重', 'g'],
      [35, '干料重', 'g'],
      [36, '含水量', '%'],
      [37, '平均含水量', '%'],
    ],
  },
] as const
const editable = (key: string) => key in cells.value || key.endsWith('29')
const fmt = (key: string) => {
  const v = values.value[key],
    row = +key.slice(1)
  if (v == null) return ''
  if (key === 'C13' || key === 'D12') return v + '%'
  if (typeof v === 'number' && key.charAt(0) >= 'F') {
    if ([16, 24, 26, 28, 31, 32, 33, 34, 35].includes(row)) return v.toFixed(2)
    if ([25, 29, 36, 37, 39].includes(row)) return v.toFixed(1)
  }
  return String(v).trim()
}
const stats = computed(() => [
  ['压实度标准', fmt('C13')],
  ['检测点数', values.value.A39],
  ['合格点数', values.value.C39],
  ['合格率', fmt('F39') + '%'],
])
function columns(c: string, r: number) {
  return r >= 30 && r <= 36
    ? [c + r, String.fromCharCode(c.charCodeAt(0) + 1) + r]
    : [c + r]
}
function reset() {
  if (dirty.value && !confirm('恢复模板示例？当前填写的数据将被替换。')) return
  cells.value = { ...template.value!.cells }
  count.value = 6
  dirty.value = false
}
async function init() {
  try {
    template.value = await (await fetch('/api/template')).json()
    reset()
  } catch {
    busy.value = false
    error.value = '无法加载模板，请检查后端连接并刷新页面'
  }
}
function post(path: string) {
  return fetch('/api/' + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      sample: !dirty.value,
      count: count.value,
      cells: cells.value,
    }),
  })
}
let version = 0
watch(
  [cells, count, dirty],
  (_, __, cleanup) => {
    const token = ++version
    busy.value = true
    const timer = setTimeout(async () => {
      try {
        const res = await post('preview'),
          data = await res.json()
        if (token !== version) return
        if (!res.ok)
          throw Error(
            typeof data.detail === 'string' ? data.detail : '请检查输入格式',
          )
        values.value = data.values
        warnings.value = data.warnings
        error.value = ''
      } catch (e) {
        if (token === version)
          error.value = e instanceof Error ? e.message : '计算失败'
      } finally {
        if (token === version) busy.value = false
      }
    }, 120)
    cleanup(() => clearTimeout(timer))
  },
  { deep: true },
)
function normalize(key: string) {
  const value = cells.value[key],
    r = +key.slice(1)
  if (
    value === '' ||
    value == null ||
    [14, 15, 27].includes(r) ||
    !Number.isFinite(+value) ||
    +value < 0
  )
    return
  const step = r === 17 ? 10 : [18, 19, 23].includes(r) ? 5 : 0
  if (step) cells.value[key] = Math.round(+value / step) * step
  else if (!busy.value && !error.value && Number(value) !== Number(fmt(key)))
    cells.value[key] = fmt(key)
}
function massChange() {
  for (const c of 'FHJLNP') cells.value[c + '28'] = cells.value.I12!
}
async function download() {
  downloading.value = true
  try {
    const res = await post('export')
    if (!res.ok) throw Error()
    const link = document.createElement('a')
    link.href = URL.createObjectURL(await res.blob())
    link.download = '灌砂法测定压实度试验记录表.xlsx'
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 1000)
  } catch {
    alert('导出失败，请检查数据或网络后重试')
  } finally {
    downloading.value = false
  }
}
function printPage() {
  window.print()
}
init()
</script>

<template>
  <header>
    <div class="wrap flex items-center">
      <div class="brand"><Icon name="layers" /></div>
      <b class="brandname">压实度试验台</b>
      <div class="ml-auto flex gap-3">
        <button class="plain" @click="reset" :disabled="!template">
          <Icon name="reset" />重置
        </button>
        <button :disabled="busy || !!error" @click="printPage">
          <Icon name="print" />打印
        </button>
        <button
          class="primary"
          :disabled="busy || !!error || downloading"
          @click="download"
        >
          <Icon name="download" />{{ downloading ? '正在导出' : '导出 Excel' }}
        </button>
      </div>
    </div>
  </header>
  <main class="wrap" @input="dirty = true">
    <section class="hero">
      <Landscape class="land" />
      <div class="relative">
        <div class="flex items-center gap-3">
          <h1>灌砂法测定压实度试验记录表</h1>
          <small>试表 7-7</small>
        </div>
        <div class="stats flex">
          <div v-for="[label, val] in stats" :key="label">
            <span>{{ label }}</span><strong :key="String(val)">{{
              error ? '—' : val
            }}</strong>
          </div>
        </div>
      </div>
    </section>
    <nav class="flex">
      <button
        v-for="([icon, label], i) in tabs"
        :key="label"
        :class="{ active: tab === i }"
        @click="tab = i"
      >
        <Icon :name="icon" />{{ label }}
      </button>
      <div class="ml-auto flex items-center gap-5 legend" v-if="tab === 0">
        <span>点击输入框即可编辑</span>
      </div>
    </nav>
    <p v-if="!dirty && template" class="mb-4 text-sm text-slate-600">
      示例表包含 6 组数据，原表结论统计 2 点。编辑后按所选测点数量重新统计。
    </p>
    <p v-if="error" class="alert" role="alert">{{ error }}</p>
    <p v-for="w in warnings" :key="w" class="alert">{{ w }}</p>
    <template v-if="template">
      <div v-show="tab === 0">
        <section class="card" v-for="(group, g) in groups" :key="g">
          <div class="bar flex items-center">
            <h2>{{ group.title }}</h2>
            <PointSelect v-if="!g" v-model="count" @change="dirty = true" />
          </div>
          <div class="overflow-auto">
            <table
              class="entry"
              :style="{ minWidth: 255 + points.length * 125 + 'px' }"
            >
              <thead>
                <tr>
                  <th>试验项目</th>
                  <th v-for="(c, i) in points" :key="c">
                    <span class="inline-flex items-center gap-1.5"
                      ><Icon name="pin" />测点 0{{ i + 1 }}</span
                    >
                  </th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="[r, label, unit] in group.rows"
                  :key="r"
                  :class="{ total: r === 29 || r === 37 }"
                >
                  <td :title="String(values['A' + r] || label)">
                    {{ label }} <span>{{ unit }}</span>
                  </td>
                  <td v-for="(c, i) in points" :key="c">
                    <div class="flex gap-1">
                      <template v-for="(key, j) in columns(c, r)" :key="key">
                        <input
                          v-if="editable(key)"
                          v-model="cells[key]"
                          :aria-label="label + ' 测点' + (i + 1) + ' ' + key"
                          :inputmode="
                            [14, 15, 27].includes(r) ? 'text' : 'decimal'
                          "
                          :placeholder="r === 29 ? fmt(key) : '—'"
                          :title="r === 29 ? '留空自动计算，输入可覆盖' : key"
                          @blur="normalize(key)"
                        />
                        <output
                          v-else
                          :aria-label="label + ' ' + key"
                          :data-index="j"
                          >{{ error ? '—' : fmt(key) }}</output
                        >
                      </template>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <footer v-if="!g">
            默认数据来自模板，请按实测值填写。初始砂质量按 10 g
            取整，剩余砂、圆锥及基板砂、湿料质量按 5 g
            取整。压实度留空时自动计算。
          </footer>
        </section>
      </div>
      <section v-show="tab === 1" class="card">
        <div class="bar"><h2>工程与试验信息</h2></div>
        <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-5 p-6">
          <label v-for="[key, label] in fields" :key="key"
            >{{ label }}
            <input
              v-model="cells[key]"
              :type="key === 'C5' ? 'date' : 'text'"
              maxlength="60"
              :placeholder="'请输入' + label"
              @input="key === 'I12' && massChange()"
            />
          </label>
        </div>
        <footer>
          修改最大干密度将同步更新各测点的取用值，仍可在试验数据中单独调整。
        </footer>
      </section>
      <div :class="{ hidden: tab !== 2 }" class="preview">
        <div v-if="!error && !busy" class="paper">
          <table>
            <colgroup>
              <col
                v-for="(w, i) in template.widths"
                :key="i"
                :style="{ width: (w / 104.293) * 100 + '%' }"
              />
            </colgroup>
            <tbody>
              <tr
                v-for="(line, i) in template.rows"
                :key="i"
                :class="'r' + (i + 1)"
                :style="{ height: template.heights[i]! * 1.15 + 'px' }"
              >
                <td
                  v-for="[key, w, h] in line"
                  :key="key"
                  :colspan="w"
                  :rowspan="h"
                >
                  {{ fmt(key) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </main>
</template>
