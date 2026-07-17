<template>
  <div class="home">
    <!-- Hero 区域 -->
    <el-card class="hero-card" shadow="never">
      <div class="hero-content">
        <h1 class="hero-title">🔧 自由组装你的专属电脑</h1>
        <p class="hero-subtitle">
          选择 CPU、主板、显卡等配件，自动计算价格与功耗，智能检查兼容性
        </p>
        <div class="hero-actions">
          <el-button type="warning" size="large" @click="$router.push('/builder')">
            <el-icon><Tools /></el-icon>&nbsp;开始装机
          </el-button>
          <el-button size="large" @click="$router.push('/builds')">
            <el-icon><Files /></el-icon>&nbsp;查看方案
          </el-button>
        </div>
      </div>
    </el-card>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6" v-for="stat in stats" :key="stat.label">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <el-icon :size="36" :color="stat.color">
              <component :is="stat.icon" />
            </el-icon>
            <div class="stat-info">
              <div class="stat-value">{{ stat.value }}</div>
              <div class="stat-label">{{ stat.label }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 功能特性 -->
    <el-row :gutter="20" class="features-row">
      <el-col :span="8" v-for="feature in features" :key="feature.title">
        <el-card shadow="hover" class="feature-card" @click="feature.action">
          <el-icon :size="40" color="#409EFF" class="feature-icon">
            <component :is="feature.icon" />
          </el-icon>
          <h3>{{ feature.title }}</h3>
          <p>{{ feature.desc }}</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { categoryApi, componentApi, buildApi } from '../api'

const router = useRouter()

const stats = ref([
  { label: '配件分类', value: '-', icon: 'Grid', color: '#409EFF' },
  { label: '配件数量', value: '-', icon: 'Box', color: '#67C23A' },
  { label: '装机方案', value: '-', icon: 'Files', color: '#E6A23C' },
  { label: '配件品牌', value: '-', icon: 'Medal', color: '#F56C6C' },
])

const features = [
  {
    title: '配件管理',
    desc: '管理 CPU、主板、显卡等各类配件信息，支持增删改查',
    icon: 'Box',
    action: () => router.push('/components'),
  },
  {
    title: '智能装机',
    desc: '自由选择配件组合，自动计算价格功耗，检查兼容性',
    icon: 'Tools',
    action: () => router.push('/builder'),
  },
  {
    title: '方案管理',
    desc: '保存装机方案，随时查看与编辑已保存的配置',
    icon: 'Files',
    action: () => router.push('/builds'),
  },
]

onMounted(async () => {
  try {
    const [catRes, compRes, buildRes, brandRes] = await Promise.all([
      categoryApi.list(),
      componentApi.list(),
      buildApi.list(),
      componentApi.brands(),
    ])
    stats.value[0].value = catRes.data?.length || 0
    stats.value[1].value = compRes.data?.length || 0
    stats.value[2].value = buildRes.data?.length || 0
    stats.value[3].value = brandRes.data?.length || 0
  } catch {
    // 错误已由拦截器处理
  }
})
</script>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.hero-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  border-radius: 12px;
}

.hero-content {
  text-align: center;
  padding: 48px 24px;
}

.hero-title {
  color: #fff;
  font-size: 32px;
  margin-bottom: 16px;
}

.hero-subtitle {
  color: rgba(255, 255, 255, 0.9);
  font-size: 16px;
  margin-bottom: 32px;
}

.hero-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.stat-card {
  border-radius: 10px;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.feature-card {
  text-align: center;
  padding: 20px 0;
  border-radius: 10px;
  cursor: pointer;
  transition: transform 0.2s;
}

.feature-card:hover {
  transform: translateY(-4px);
}

.feature-icon {
  margin-bottom: 16px;
}

.feature-card h3 {
  color: #303133;
  margin-bottom: 12px;
}

.feature-card p {
  color: #909399;
  font-size: 14px;
  line-height: 1.6;
}
</style>
