---
name: my-frontend
description: Use when 开发、修改或审查前端代码，包括页面、组件、表单、异步 UI、路由、客户端状态、React、Vue、Nuxt、TypeScript 前端逻辑和前端交付自检。
---

# 前端规范

> 组件写给人用：以用户体验为第一优先级——代码先服务使用者，再服务实现者。
> 本文件为全局规范的前端专项补充，与全局 CLAUDE.md 配合使用；约定有冲突时以更严格者为准。

## 执行顺序

1. **写前圈定范围。** 先确认涉及的框架、文件、交互和已有项目约定；通用规则加对应框架规则，只检查本次改动及受影响行为。无关既有问题可以指出，不顺手修复。
2. **按规则写进代码。** 需求允许精简实现，不放宽适用的硬规则；例如 Vue 的简单条件也放在 `<script setup>`。优先复用已有组件和工具，不为满足规范自行引入依赖。
3. **交付前看产物。** 按第七节核对实际 diff 或最终代码，先修复本次引入的违规，再运行可用的相关检查。没有项目或环境就做可做的静态核对，说明哪些未执行，不把静态核对写成运行通过。

## 一、防御性 UI（数据不可信任）

### 1.1 异步数据三态（显式处理，禁止 return null）

```
Loading 态 → Skeleton / Spinner（长请求给超时提示）
Error 态   → 错误提示 + 重试按钮（错误可上报）
Empty 态   → 空态占位 + 下一步引导动作（与 Loading 区分开）
```

### 1.2 渲染防御清单

| 场景 | 防御 |
| --- | --- |
| 字段 null / undefined | 深层嵌套用 `?.` + 兜底值，杜绝 `Cannot read properties of undefined` 白屏；禁止把 `undefined` 渲染到界面 |
| 空数组 / 空对象 | 空态组件，不留无解释的空白区域 |
| 超长文本 | 截断 + tooltip 或展开收起，禁止撑破布局 |
| 数字 / 日期 | 经统一格式化函数，明确时区与本地化；禁止裸 `new Date()` 直接展示 |
| 大数据量列表 | 见第六节阈值，必要时虚拟滚动 |
| 第三方资源（组件库 / 字体 / 地图） | 加载失败不阻塞主流程，提供降级 UI |
| 渲染不可信 HTML | 未经消毒禁止传给 `dangerouslySetInnerHTML` / `v-html`，包括由用户输入或第三方内容转换出的 HTML |

### 1.3 交互防御

- 提交类按钮在请求进行中必须禁用或显示 loading，防重复提交；即使后端幂等，前端防重也不省略（React 19 项目可用 `useFormStatus` / `useActionState` 管理提交态）。
- 表单校验只为体验，绝不作为安全边界——服务端必须重新校验（全局规范「安全与 Git 红线」）。
- 请求必须有超时路径，优先复用项目现有机制。到期让该请求失效并退出 Loading，即使请求不能中止，也不得采纳晚到结果；支持取消时再中止请求。超时显示失败提示，安全可重试时提供重试；因清理主动取消不显示错误。
- 请求可能重叠时，先明确谁有权更新界面：输入或路由变更、清空、卸载时使旧请求失效，清除计时器并尽可能中止；旧请求的成功、失败或 `finally` 都不能覆盖当前状态。取消是资源清理，失效判断是状态保护，两者不能互相替代。

## 二、TypeScript 纪律

- 推断优先，不手写多余的显式类型声明；严禁 `any`（全局规范「编码约束」），必要时用 `unknown` + 类型守卫。
- `as` 断言仅限"运行时已验证、类型系统无法表达"的场景，必须附一行原因注释。
- 可辨识联合代替布尔标志组合：`{ status: 'loading' | 'success' | 'error' }` 优于 `isLoading + isError` 三件套，让非法状态无法被表示。
- 接口出参定义为独立业务类型，禁止把 UI 组件的 props 类型直接充当数据层类型。
- React：Props 用 `interface`，置于组件文件顶部。
- Vue：`defineProps<T>()` / `defineEmits<T>()` 纯类型语法；template ref 用 `useTemplateRef()` 或 `ref<InstanceType<typeof Xxx>>()`。
- 常量集合用 `as const` + 联合类型推导，不新引入 enum（项目已有惯例优先）；优先用工具类型（Partial / Pick / Omit），不手写重复映射。

## 三、React 组件与 Hooks

- 行数限额：展示组件 ≤200 行、容器组件 ≤300 行；自定义 Hook ≤80 行且只做一件事，超限拆 useXxx 子 Hook。
- 开启 eslint-plugin-react-hooks 并当作红线：依赖数组必须完整；确需省略时附原因注释并确认逻辑仍正确。
- 副作用必须清理：订阅、定时器、事件监听、fetch（AbortController）在 useEffect 返回函数中释放；禁止无依赖数组或依赖缺失导致的无限重渲染。
- 状态下推：能用 useState 不上 Context；可由已有 props/state 推导的不新建 state；服务端状态优先 query 库（如 TanStack Query），而非手写 useEffect 拉取存本地。
- 列表 key 用稳定业务 ID；列表会重排或增删时禁止 index 作 key。
- 引用稳定：传给依赖数组或 memo 子组件的对象 / 函数，用 useMemo / useCallback 包裹，禁止在 render 中裸建不稳定引用；其余纯性能包裹先 Profiling 再用，禁止无脑全包。若项目已启用 React Compiler，记忆化由编译器自动完成，以其为准，不再手写包裹。
- 组件分层：展示组件无副作用、无请求；容器组件管数据与状态。
- 表单默认受控；高性能大表单可用非受控 + ref 提交。

## 四、Vue 组件与 Composables

- 行数限额：纯 UI 组件 ≤200 行、业务逻辑组件 ≤300 行；Composable ≤80 行、一个文件只导出一种能力；Pinia Store ≤200 行、一个 Store 只管理一个领域。
- 统一 `<script setup>` + TypeScript；单向数据流：不修改 props（含对象属性 mutation），变更通过 emit 或 v-model 上报。
- **`<template>` 只渲染和绑定，禁止内联逻辑，即使只有一行。** 指令、插值和属性只绑定现成数据，如 `v-if="hasItems"`、`v-for="item in visibleItems"`、`:key="item.id"`、`{{ item.displayName }}`。事件只绑定命名处理函数，可直接传入已有值，如 `@click="handleSelect(item.id)"`；禁止内联箭头函数、赋值、直接 `$emit`，也不在渲染绑定中调用计算或格式化函数。
- 条件、默认值、格式化、筛选及事件行为都在 `<script setup>` 中定义。例如用 `v-if="hasItems"` 绑定脚本里 `computed(() => visibleItems.value.length > 0)` 的结果，不写 `v-if="visibleItems.length > 0"`。`computed` 无副作用；请求和状态修改在事件处理函数或相应的副作用逻辑中执行。
- 响应式选择：基本类型与需要导出的值一律用 ref（解构不丢响应式）；reactive 仅用于局部状态聚合，禁止对它解构或展开。
- 派生数据用 computed，不用 watch 手动同步；watch 必须明确 immediate / deep 语义与清理逻辑，`{ immediate: true }` 需处理初始空值。
- v-for 必配稳定 key（会重排或增删时禁 index）；v-if 与 v-for 不作用于同一元素（Vue 3 中 v-if 优先级更高，语义易错）。
- 卸载清理：定时器、事件监听、第三方实例在 onUnmounted / onScopeDispose 中释放，手动 watch 调用 `stop()`。
- 大型只读数据用 shallowRef 避免深度响应式开销；纯静态内容用 v-once。

## 五、Vue 生态

**Pinia：**

- 复杂数据变换用 getter，不在组件内直接写；action 必须 `async`，错误在 action 内处理。
- Options Store 与 Setup Store 均可，同一项目保持一致；状态下推——能用组件内 ref 不上 Pinia。

**Vue Router：**

- 路由参数通过 `props: true` 传递，不直接读 `useRoute().params`。
- 导航守卫 `next` 调用路径必须完整，禁止留空。

**Nuxt（如使用）：**

- `server/` 目录 API 必须校验输入。
- `useAsyncData` / `useFetch` 需判断 `data` 是否为 null。

## 六、性能（先测量，后优化）

- 默认不做无数据支撑的"优化"：没有 Profiler / Lighthouse / bundle 分析结论的性能改动不做（全局规范「简单优先」：可读性 > 炫技）。
- 输入框检索防抖约 300ms；scroll / resize / mousemove 节流；耗时计算与深度依赖用缓存机制（React useMemo / Vue computed，写法见第三、四节）。
- 路由级代码分割：页面组件懒加载；警惕整包 import（如 `import _ from 'lodash'` → 按需导入 `lodash/debounce`，或优先选用现代替代 es-toolkit）。
- 长列表阈值：一次渲染 >200 条用虚拟滚动（Vue 大列表可先用 v-memo；选库如 @tanstack/react-virtual 或 react-window，使用前调用 Skill `my-dependencies` 验证版本与维护状态）。
- 图片：非首屏图 `loading="lazy"` + `decoding="async"`，显式宽高防 CLS；LCP 首屏大图加 `fetchpriority="high"`，压缩或用现代格式（AVIF / WebP）。

## 七、交付前按改动核对

只检查与实际改动和受影响行为有关的子项；无关既有问题不作为交付门槛。

| 改动触及 | 对照实际代码检查 |
| --- | --- |
| 渲染、列表 | 空值、空列表、超长文本和数字 / 日期处理；可变列表使用稳定 key；JSX / 模板嵌套 ≤4 层。 |
| 异步、表单、高频事件 | Loading / Error / Empty 可区分；失败可重试，提交防重，超时能退出加载；资源能清理，按场景防抖或节流。 |
| 图片、响应式布局、设计稿 | 非装饰性图片有 alt；响应式改动验证 375px 及宽屏；如实说明设计还原程度及未验证项。 |
| React | 检查 Effect / Memo / Callback 依赖、Effect 清理、需要稳定的引用及组件 / Hook 行数。 |
| Vue | 逐项检查模板插值、指令和事件是否仅绑定；核对 computed 纯度、watch / watchEffect 清理、immediate 初始值、defineProps / defineEmits / defineModel 泛型、template ref 类型、v-for key、v-if 与 v-for 分离及组件 / Composable / Store 行数。 |
| 验证与交付 | 运行项目已有的相关类型检查、lint、测试和构建；严格模式不得新增类型错误，适用的构建须通过，可能影响产物体积时确认 bundle 无异常增长。记录命令和实测结果；检验失败或未执行时分别说明，不标为通过。 |