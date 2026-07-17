<template>
  <div class="builds-page">
    <div class="page-header">
      <h2>装机方案</h2>
      <el-button type="primary" @click="$router.push('/builder')">
        <el-icon><Tools /></el-icon>&nbsp;新建方案
      </el-button>
    </div>

    <div v-loading="loading">
      <el-empty v-if="builds.length === 0" description="暂无装机方案" />

      <el-row :gutter="20" v-else>
        <el-col :span="12" v-for="build in builds" :key="build.id">
          <el-card shadow="hover" class="build-card">
            <template #header>
              <div class="build-header">
                <div class="build-title">
                  <el-icon color="#409EFF"><Files /></el-icon>
                  <span>{{ build.name }}</span>
                </div>
                <el-button text type="danger" size="small" @click="handleDelete(build)">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </div>
            </template>

            <p class="build-desc" v-if="build.description">{{ build.description }}</p>

            <!-- 配件清单 -->
            <div class="build-items">
              <div v-for="item in build.items" :key="item.id" class="build-item">
                <div class="item-cat">
                  <el-icon><Box /></el-icon>
                  {{ item.component?.category_name || '配件' }}
                </div>
                <div class="item-name">{{ item.component?.name || '未知配件' }}</div>
                <div class="item-qty">x{{ item.quantity }}</div>
                <div class="item-price">¥{{ formatPrice(item.component?.price) }}</div>
              </div>
            </div>

            <!-- 汇总信息 -->
            <el-divider />
            <div class="build-summary">
              <div class="summary-row">
                <span>配件数: {{ build.items?.length || 0 }}</span>
                <span>总功耗: {{ build.total_power }}W</span>
              </div>
              <div class="summary-row total">
                <span>总价</span>
                <span class="total-price">¥{{ formatPrice(build.total_price) }}</span>
              </div>
            </div>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { buildApi } from '../api'

const loading = ref(false)
const builds = ref([])

const formatPrice = (val) => Number(val || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2 })

async function loadBuilds() {
  loading.value = true
  try {
    const res = await buildApi.list()
    builds.value = res.data || []
  } finally {
    loading.value = false
  }
}

async function handleDelete(build) {
  await ElMessageBox.confirm(`确定删除方案「${build.name}」吗？`, '提示', { type: 'warning' })
  await buildApi.remove(build.id)
  ElMessage.success('删除成功')
  loadBuilds()
}

onMounted(() => loadBuilds())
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

.build-card {
  margin-bottom: 20px;
}

.build-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.build-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.build-desc {
  color: #909399;
  font-size: 13px;
  margin-bottom: 12px;
}

.build-items {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.build-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 0;
  border-bottom: 1px dashed #ebeef5;
  font-size: 13px;
}

.item-cat {
  color: #909399;
  display: flex;
  align-items: center;
  gap: 3px;
  min-width: 90px;
}

.item-name {
  flex: 1;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-qty {
  color: #909399;
}

.item-price {
  color: #f56c6c;
  font-weight: 600;
  min-width: 90px;
  text-align: right;
}

.build-summary {
  font-size: 14px;
}

.summary-row {
  display: flex;
  justify-content: space-between;
  color: #606266;
  padding: 4px 0;
}

.summary-row.total {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.total-price {
  color: #f56c6c;
  font-size: 20px;
}
</style>
