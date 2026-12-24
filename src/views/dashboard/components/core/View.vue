<template>
  <v-content class="dashboard-core-view-content">
    <v-container fluid class="pa-0 dashboard-core-view-layout">
      <v-row no-gutters>
        <v-col :cols="chatVisible ? 8 : 12" class="dashboard-main-col">
          <div class="dashboard-main-router">
            <router-view />
          </div>
        </v-col>

        <v-col
          v-if="chatVisible"
          cols="4"
          class="agent-panel-col pa-0"
        >
          <div class="agent-panel-stack d-flex flex-column">
            <div class="agent-panel-header pa-4 pb-2">
              <div class="agent-panel-title neptune-page-title-match">
                LLM prompts
              </div>
              <div class="agent-panel-subtitle">
                <span class="agent-panel-subtitle-text">
                  Download the prompt package for your LLM, give it
                  <code>en2lfr.txt</code>
                  (or
                  <code>en2mint.txt</code>)
                  in a new chat with your device description, then paste the generated
                  <span class="agent-panel-keep-together">code</span>
                  into the
                  <span class="agent-panel-keep-together">Editor</span>.
                </span>
              </div>
            </div>

            <v-divider class="agent-panel-divider" />

            <div class="agent-panel-body flex-grow-1 pa-4 pt-3">
              <v-select
                v-model="selectedModel"
                :items="llmModels"
                item-text="label"
                return-object
                outlined
                hide-details
                label="Model"
                color="primary"
                class="mb-3 agent-panel-model-select"
                :menu-props="{ contentClass: 'agent-panel-model-select-menu' }"
              />

              <ol class="agent-panel-steps mb-3 pl-0">
                <li>
                  <strong>Export</strong>
                  the prompt package (.zip) for your model. It holds
                  <code>en2lfr.txt</code>,
                  <code>en2mint.txt</code>,
                  <code>lfr2en.txt</code>
                  and a short
                  <code>README.txt</code>.
                </li>
                <li>
                  <strong>New chat:</strong>
                  upload the zip, or upload or paste the one
                  <code>.txt</code>
                  for your task.
                </li>
                <li>
                  <strong>Same message:</strong>
                  describe your device in plain English and end with "Write LFR code for this device."
                </li>
                <li>
                  <strong>Paste</strong>
                  the returned
                  <code>```lfr</code>
                  block here and
                  <strong>Compile</strong>.
                </li>
              </ol>

              <p class="agent-panel-hint mb-3">
                Full guide:
                <router-link
                  :to="{ name: 'PromptSteps' }"
                  class="agent-panel-steps-link"
                >Prompt user guide</router-link>.
                LFR/MINT syntax references:
                <router-link
                  :to="{ name: 'References' }"
                  class="agent-panel-steps-link"
                >References</router-link>.
              </p>

              <div class="agent-panel-actions d-flex flex-column align-stretch">
                <v-btn
                  color="success"
                  depressed
                  small
                  block
                  class="agent-panel-export-btn mb-2"
                  :loading="packDownloading"
                  :disabled="packDownloading"
                  @click="exportPromptPackage"
                >
                  <v-icon
                    left
                    small
                    color="white"
                  >
                    mdi-download
                  </v-icon>
                  <span>{{ exportButtonLabel }}</span>
                </v-btn>

                <v-btn
                  color="primary"
                  depressed
                  small
                  block
                  class="agent-panel-export-btn mb-2"
                  @click="openExternalAgent"
                >
                  <v-icon left small>mdi-open-in-new</v-icon>
                  <span>Open {{ selectedModel.label }} chat</span>
                </v-btn>

              </div>
            </div>
          </div>
        </v-col>
      </v-row>
    </v-container>
  </v-content>
</template>

<script>
  /* Prompt packages are prebuilt zips in src/Prompt/packages/
   * (Neptune_2026/Prompt/build_packages.py), copied to /prompt/packages/ at build time. */
  const LLM_MODELS = [
    { id: 'claude', label: 'Claude', folder: 'anthropic', agentUrl: 'https://claude.ai/' },
    { id: 'deepseek', label: 'DeepSeek', folder: 'deepseek', agentUrl: 'https://chat.deepseek.com/' },
    { id: 'gemini', label: 'Gemini', folder: 'google_gemini', agentUrl: 'https://gemini.google.com/' },
    { id: 'gpt', label: 'GPT', folder: 'openai', agentUrl: 'https://chatgpt.com/' },
    { id: 'qwen', label: 'Qwen', folder: 'alibaba_qwen', agentUrl: 'https://chat.qwen.ai/' },
  ]

  export default {
    name: 'DashboardCoreView',

    components: {
      DashboardCoreFooter: () => import('./Footer'),
    },

    data () {
      return {
        llmModels: LLM_MODELS,
        selectedModel: LLM_MODELS[0], /* Claude — first alphabetically */
        packDownloading: false,
      }
    },

    computed: {
      chatVisible () {
        return this.$route && this.$route.name === 'Editor'
      },
      exportButtonLabel () {
        return this.packDownloading ? 'Preparing download…' : 'Export prompt package (.zip)'
      },
    },

    methods: {
      packageName () {
        return `Neptune_prompt_${this.selectedModel.folder}.zip`
      },
      packageUrl () {
        const base = (process.env.BASE_URL || '/').replace(/\/?$/, '/')
        return `${base}prompt/packages/${this.packageName()}`
      },
      async exportPromptPackage () {
        if (!this.selectedModel || this.packDownloading) return
        this.packDownloading = true
        try {
          const res = await fetch(this.packageUrl())
          const type = res.headers.get('content-type') || ''
          if (!res.ok || type.includes('text/html')) {
            throw new Error(`Could not load ${this.packageName()}. Rebuild the app and check src/Prompt/packages/.`)
          }
          const blob = await res.blob()
          const objectUrl = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = objectUrl
          a.download = this.packageName()
          a.rel = 'noopener'
          document.body.appendChild(a)
          a.click()
          document.body.removeChild(a)
          URL.revokeObjectURL(objectUrl)
        } catch (err) {
          console.error(err)
          window.alert(err && err.message ? err.message : 'Failed to download the prompt package.')
        } finally {
          this.packDownloading = false
        }
      },
      openExternalAgent () {
        const url = this.selectedModel && this.selectedModel.agentUrl
        if (!url) return
        window.open(url, '_blank', 'noopener,noreferrer')
      },
    },
  }
</script>

<style scoped>
.dashboard-core-view-content {
  flex: 1 1 auto;
  min-width: 0;
  width: 100%;
}

.dashboard-core-view-layout {
  height: 100%;
}

.dashboard-main-col,
.dashboard-main-router {
  height: 100%;
}

.agent-panel-col {
  padding-top: 0 !important;
}

.agent-panel-stack {
  height: 100%;
  min-height: 0;
  background: transparent;
  border-left: 1px solid rgba(0, 51, 73, 0.12);
}

.agent-panel-divider {
  opacity: 0.55;
}

.agent-panel-header {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.agent-panel-title {
  margin-bottom: 6px;
}

.agent-panel-subtitle {
  font-size: var(--neptune-fs-label, 13.25pt);
  opacity: 0.88;
  line-height: 1.45;
  font-weight: 500;
}

.agent-panel-subtitle code {
  font-size: 0.92em;
  padding: 0.05em 0.25em;
  border-radius: 3px;
  background: rgba(0, 0, 0, 0.06);
}

.theme--dark .agent-panel-subtitle code {
  background: rgba(255, 255, 255, 0.08);
}

.agent-panel-format-alert {
  font-size: var(--neptune-fs-label, 13.25pt) !important;
  line-height: 1.4;
}

.agent-panel-format-alert code {
  font-size: 0.92em;
}

.agent-panel-steps {
  list-style: none;
  counter-reset: agent-step;
  margin: 0;
}

.agent-panel-steps li {
  counter-increment: agent-step;
  position: relative;
  padding-left: 1.75rem;
  margin-bottom: 0.55rem;
  font-size: var(--neptune-fs-body, 14pt);
  font-weight: 500;
  line-height: 1.45;
  color: rgba(0, 0, 0, 0.87);
}

.theme--dark .agent-panel-steps li {
  color: rgba(255, 255, 255, 0.87);
}

.agent-panel-steps li::before {
  content: counter(agent-step);
  position: absolute;
  left: 0;
  top: 0.05em;
  width: 1.25rem;
  height: 1.25rem;
  border-radius: 50%;
  background: rgba(0, 105, 148, 0.12);
  color: #006994;
  font-size: 0.75em;
  font-weight: 700;
  line-height: 1.25rem;
  text-align: center;
}

.theme--dark .agent-panel-steps li::before {
  background: rgba(0, 172, 193, 0.2);
  color: #00acc1;
}

.agent-panel-steps code {
  font-size: 0.92em;
  padding: 0.05em 0.25em;
  border-radius: 3px;
  background: rgba(0, 0, 0, 0.06);
}

.theme--dark .agent-panel-steps code {
  background: rgba(255, 255, 255, 0.08);
}

/* Avoid breaking words mid-token; keep “LFR” / “Editor” intact */
.agent-panel-subtitle-text {
  word-break: normal;
  overflow-wrap: break-word;
  hyphens: manual;
}

.agent-panel-keep-together {
  white-space: nowrap;
}

.agent-panel-body {
  overflow-y: auto;
  min-height: 0;
}

.agent-panel-hint {
  font-size: var(--neptune-fs-body, 14pt) !important;
  font-weight: 500;
  line-height: 1.45;
  color: rgba(0, 0, 0, 0.87) !important;
  margin: 0;
}

.theme--dark .agent-panel-hint {
  color: rgba(255, 255, 255, 0.87) !important;
}

.agent-panel-hint strong {
  font-weight: 600;
}

.agent-panel-hint code {
  font-size: 0.95em;
  color: rgba(0, 0, 0, 0.87);
  background: rgba(0, 0, 0, 0.06);
  padding: 0.05em 0.25em;
  border-radius: 3px;
}

.theme--dark .agent-panel-hint code {
  color: rgba(255, 255, 255, 0.9);
  background: rgba(255, 255, 255, 0.08);
}

.agent-panel-steps-link {
  text-decoration: underline;
  color: rgba(0, 0, 0, 0.87) !important;
  font-weight: 600;
}

.theme--dark .agent-panel-steps-link {
  color: rgba(255, 255, 255, 0.87) !important;
}

/* Match sidebar Export: 14pt, normal case (see Drawer.vue .drawer-export-rect-btn) */
.agent-panel-export-btn {
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.18) !important;
  font-size: var(--neptune-fs-body, 14pt) !important;
  font-weight: 500 !important;
  text-transform: none !important;
  letter-spacing: normal !important;
}

.agent-panel-export-btn ::v-deep .v-btn__content {
  font-size: var(--neptune-fs-body, 14pt) !important;
  font-weight: 500 !important;
  letter-spacing: normal !important;
}

.agent-panel-model-select ::v-deep label {
  font-size: var(--neptune-fs-label, 13.25pt) !important;
  font-weight: 600 !important;
  color: #9e9e9e !important;
}

.agent-panel-model-select ::v-deep .v-select__selection,
.agent-panel-model-select ::v-deep .v-select__selection--comma,
.agent-panel-model-select ::v-deep .v-input__slot input {
  font-size: var(--neptune-fs-body, 14pt) !important;
  font-weight: 600 !important;
  color: #006994 !important;
  line-height: 1.35 !important;
}

.theme--dark .agent-panel-model-select ::v-deep .v-select__selection,
.theme--dark .agent-panel-model-select ::v-deep .v-select__selection--comma,
.theme--dark .agent-panel-model-select ::v-deep .v-input__slot input {
  color: #00acc1 !important;
}
</style>

<style>
/* Menu is portaled; match Editor script-language dropdown */
.agent-panel-model-select-menu .v-list-item,
.agent-panel-model-select-menu .v-list-item__title {
  font-size: var(--neptune-fs-body, 14pt) !important;
  font-weight: 600 !important;
  color: #006994 !important;
}

.theme--dark .agent-panel-model-select-menu .v-list-item,
.theme--dark .agent-panel-model-select-menu .v-list-item__title {
  color: #00acc1 !important;
}
</style>
