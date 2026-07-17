<template>
  <div class="builder-page">
    <div class="page-header">
      <h2>DIY 装机配置</h2>
      <div>
        <el-button @click="clearSelection">
          <el-icon><RefreshLeft /></el-icon>&nbsp;清空
        </el-button>
        <el-button type="success" @click="openSaveDialog" :disabled="selectedCount === 0">
          <el-icon><Check /></el-icon>&nbsp;保存方案
        </el-button>
      </div>
    </div>

    <el-row :gutter="20">
      <!-- 左侧：分类选择与配件列表 -->
      <el-col :span="17">
        <el-card shadow="never">
          <!-- 分类标签 -->
          <el-tabs v-model="activeCategory" @tab-change="loadCategoryComponents">
            <el-tab-pane v-for="cat in categories" :key="cat.id" :name="String(cat.id)">
              <template #label>
                <span class="tab-label">
                  <el-icon><component :is="cat.icon || 'Box'" /></el-icon>
                  {{ cat.name }}
                  <el-badge v-if="selectedByCategory[cat.id]" is-dot type="success" />
                </span>
              </template>
            </el-tab-pane>
          </el-tabs>

          <!-- 当前分类的配件列表 -->
          <div v-loading="loading">
            <el-empty v-if="categoryComponents.length === 0" description="暂无配件" />
            <el-row :gutter="12" v-else>
              <el-col :span="12" v-for="comp in categoryComponents" :key="comp.id">
                <el-card
                  shadow="hover"
                  class="comp-card"
                  :class="{ selected: isSelected(comp.id) }"
                  @click="selectComponent(comp)"
                >
                  <div class="comp-info">
                    <div class="comp-main">
                      <div class="comp-name">{{ comp.name }}</div>
                      <div class="comp-meta">
                        <el-tag size="small">{{ comp.brand }}</el-tag>
                        <span v-if="comp.socket" class="meta-text">接口: {{ comp.socket }}</span>
                        <span v-if="comp.form_factor" class="meta-text">规格: {{ comp.form_factor }}</span>
                      </div>
                      <div class="comp-desc">{{ comp.description }}</div>
                    </div>
                    <div class="comp-side">
                      <div class="comp-price">¥{{ formatPrice(comp.price) }}</div>
                      <div class="comp-power">功耗 {{ comp.power_watt }}W</div>
                      <el-tag :type="isSelected(comp.id) ? 'success' : 'info'" size="small">
                        {{ isSelected(comp.id) ? '已选' : '点击选择' }}
                      </el-tag>
                    </div>
                  </div>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：配置摘要 -->
      <el-col :span="7">
        <el-card shadow="never" class="summary-card">
          <template #header>
            <div class="summary-header">
              <el-icon><Document /></el-icon>
              <span>配置清单</span>
            </div>
          </template>

          <!-- 已选配件列表 -->
          <div class="selected-list">
            <div v-if="selectedComponents.length === 0" class="empty-tip">
              <el-icon :size="32"><ShoppingCartFull /></el-icon>
              <p>请从左侧选择配件</p>
            </div>
            <div v-for="item in selectedComponents" :key="item.id" class="selected-item">
              <div class="sel-cat">
                <el-icon><component :is="item.icon || 'Box'" /></el-icon>
                {{ item.categoryName }}
              </div>
              <div class="sel-name">{{ item.name }}</div>
              <div class="sel-price">¥{{ formatPrice(item.price) }}</div>
              <el-button text type="danger" size="small" @click="removeSelected(item.id)">
                <el-icon><Close /></el-icon>
              </el-button>
            </div>
          </div>

          <!-- 兼容性检查 -->
          <div v-if="selectedComponents.length > 0" class="compat-section">
            <el-divider content-position="left">兼容性检查</el-divider>
            <div v-if="compatResult">
              <el-alert
                :title="compatResult.is_compatible ? '✓ 兼容性检查通过' : '✗ 存在兼容性问题'"
                :type="compatResult.is_compatible ? 'success' : 'error'"
                :closable="false"
                show-icon
              />
              <div class="issues-list">
                <div v-for="(issue, idx) in compatResult.issues" :key="idx" class="issue-item">
                  <el-tag :type="issue.severity === 'error' ? 'danger' : 'warning'" size="small">
                    {{ issue.severity === 'error' ? '错误' : '警告' }}
                  </el-tag>
                  <span>{{ issue.message }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- 价格功耗汇总 -->
          <el-divider content-position="left">配置汇总</el-divider>
          <div class="summary-stats">
            <div class="stat-row">
              <span>配件数量</span>
              <span class="stat-num">{{ selectedCount }}</span>
            </div>
            <div class="stat-row">
              <span>总功耗</span>
              <span class="stat-num">{{ totalPower }}W</span>
            </div>
            <div class="stat-row" v-if="compatResult">
              <span>建议电源</span>
              <span class="stat-num">{{ compatResult.recommended_psu_watt }}W</span>
            </div>
            <div class="stat-row total-row">
              <span>总计</span>
              <span class="total-price">¥{{ formatPrice(totalPrice) }}</span>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 保存方案对话框 -->
    <el-dialog v-model="saveDialogVisible" title="保存装机方案" width="450px">
      <el-form :model="saveForm" label-width="80px">
        <el-form-item label="方案名称">
          <el-input v-model="saveForm.name" placeholder="请输入方案名称" />
        </el-form-item>
        <el-form-item label="方案描述">
          <el-input v-model="saveForm.description" type="textarea" :rows="3" placeholder="方案描述（可选）" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'
import { categoryApi, componentApi, buildApi } from '../api'

const router = useRouter()
const loading = ref(false)
const saving = ref(false)
const categories = ref([])
const categoryComponents = ref([])
const activeCategory = ref('')
const selectedComponents = ref([])
const compatResult = ref(null)
const saveDialogVisible = ref(false)
const saveForm = reactive({ name: '', description: '' })

const selectedByCategory = computed(() => {
  const map = {}
  for (const c of selectedComponents.value) {
    map[c.categoryId] = (map[c.categoryId] || 0) + 1
  }
  return map
})

const selectedCount = computed(() => selectedComponents.value.length)
const totalPrice = computed(() => selectedComponents.value.reduce((s, c) => s + Number(c.price), 0))
const totalPower = computed(() => selectedComponents.value.reduce((s, c) => s + c.power_watt, 0))

const formatPrice = (val) => Number(val || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2 })

function isSelected(id) {
  return selectedComponents.value.some((c) => c.id === id)
}

function selectComponent(comp) {
  if (isSelected(comp.id)) {
    removeSelected(comp.id)
    return
  }
  const cat = categories.value.find((c) => c.id === comp.category_id)
  // 同一分类默认只选一个（CPU/主板等），但内存/存储允许选多个
  const singleSelectCats = [1, 2, 6, 7, 8] // CPU/主板/电源/机箱/散热
  if (singleSelectCats.includes(comp.category_id)) {
    selectedComponents.value = selectedComponents.value.filter((c) => c.categoryId !== comp.category_id)
  }
  selectedComponents.value.push({
    id: comp.id,
    name: comp.name,
    brand: comp.brand,
    price: comp.price,
    power_watt: comp.power_watt,
    socket: comp.socket,
    form_factor: comp.form_factor,
    categoryId: comp.category_id,
    categoryName: cat?.name || '',
    icon: cat?.icon,
  })
}

function removeSelected(id) {
  selectedComponents.value = selectedComponents.value.filter((c) => c.id !== id)
}

function clearSelection() {
  selectedComponents.value = []
  compatResult.value = null
}

// 监听选择变化，自动检查兼容性
watch(selectedComponents, async () => {
  if (selectedComponents.value.length === 0) {
    compatResult.value = null
    return
  }
  try {
    const res = await buildApi.check(
      selectedComponents.value.map((c) => c.id),
      selectedComponents.value.map(() => 1)
    )
    compatResult.value = res.data
  } catch {
    // 错误已处理
  }
}, { deep: true })

async function loadCategories() {
  const res = await categoryApi.list()
  categories.value = res.data || []
  if (categories.value.length > 0) {
    activeCategory.value = String(categories.value[0].id)
    await loadCategoryComponents()
  }
}

async function loadCategoryComponents() {
  if (!activeCategory.value) return
  loading.value = true
  try {
    const res = await componentApi.list({ category_id: activeCategory.value })
    categoryComponents.value = res.data || []
  } finally {
    loading.value = false
  }
}

function openSaveDialog() {
  saveForm.name = ''
  saveForm.description = ''
  saveDialogVisible.value = true
}

async function handleSave() {
  if (!saveForm.name.trim()) {
    ElMessage.warning('请输入方案名称')
    return
  }
  saving.value = true
  try {
    await buildApi.create({
      name: saveForm.name,
      description: saveForm.description,
      items: selectedComponents.value.map((c) => ({ component_id: c.id, quantity: 1 })),
    })
    ElMessage.success('方案保存成功')
    saveDialogVisible.value = false
    router.push('/builds')
  } finally {
    saving.value = false
  }
}

onMounted(() => loadCategories())
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.page-header h2 {
  color: #303133;
}

.tab-label {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.comp-card {
  margin-bottom: 12px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.comp-card:hover {
  border-color: #c6e2ff;
}

.comp-card.selected {
  border-color: #409eff;
  background-color: #ecf5ff;
}

.comp-info {
  display: flex;
  justify-content: space-between;
}

.comp-main {
  flex: 1;
}

.comp-name {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 6px;
}

.comp-meta {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 6px;
  flex-wrap: wrap;
}

.meta-text {
  font-size: 12px;
  color: #909399;
}

.comp-desc {
  font-size: 12px;
  color: #909399;
  line-height: 1.5;
}

.comp-side {
  text-align: right;
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
  min-width: 80px;
}

.comp-price {
  color: #f56c6c;
  font-weight: bold;
  font-size: 16px;
}

.comp-power {
  font-size: 12px;
  color: #909399;
}

.summary-card {
  position: sticky;
  top: 80px;
}

.summary-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-weight: bold;
}

.selected-list {
  min-height: 120px;
}

.empty-tip {
  text-align: center;
  color: #c0c4cc;
  padding: 24px 0;
}

.empty-tip p {
  margin-top: 8px;
  font-size: 13px;
}

.selected-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0;
  border-bottom: 1px dashed #ebeef5;
  font-size: 13px;
}

.sel-cat {
  color: #909399;
  white-space: nowrap;
  display: flex;
  align-items: center;
  gap: 2px;
  min-width: 70px;
}

.sel-name {
  flex: 1;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.sel-price {
  color: #f56c6c;
  font-weight: 600;
}

.compat-section {
  margin-top: 8px;
}

.issues-list {
  margin-top: 8px;
}

.issue-item {
  display: flex;
  gap: 6px;
  align-items: flex-start;
  margin-top: 6px;
  font-size: 12px;
  color: #606266;
  line-height: 1.6;
}

.summary-stats {
  font-size: 14px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  color: #606266;
}

.stat-num {
  font-weight: 600;
  color: #303133;
}

.total-row {
  border-top: 2px solid #ebeef5;
  margin-top: 8px;
  padding-top: 12px;
  font-size: 16px;
}

.total-price {
  color: #f56c6c;
  font-size: 20px;
  font-weight: bold;
}
</style>
