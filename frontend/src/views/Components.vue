<template>
  <div class="components-page">
    <div class="page-header">
      <h2>配件管理</h2>
      <el-button type="primary" @click="openDialog()">
        <el-icon><Plus /></el-icon>&nbsp;添加配件
      </el-button>
    </div>

    <!-- 筛选栏 -->
    <el-card shadow="never" class="filter-card">
      <el-form :inline="true" :model="filter">
        <el-form-item label="分类">
          <el-select v-model="filter.categoryId" placeholder="全部分类" clearable style="width:160px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="品牌">
          <el-select v-model="filter.brand" placeholder="全部品牌" clearable filterable style="width:160px">
            <el-option v-for="b in brands" :key="b" :label="b" :value="b" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="filter.keyword" placeholder="搜索名称/品牌" clearable style="width:200px" @keyup.enter="loadComponents" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadComponents">
            <el-icon><Search /></el-icon>&nbsp;查询
          </el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 配件列表 -->
    <el-card shadow="never">
      <el-table :data="components" v-loading="loading" stripe style="width:100%">
        <el-table-column type="index" label="#" width="50" />
        <el-table-column prop="category_name" label="分类" width="110" />
        <el-table-column prop="name" label="名称" min-width="200" show-overflow-tooltip />
        <el-table-column prop="brand" label="品牌" width="120" />
        <el-table-column prop="model" label="型号" width="140" show-overflow-tooltip />
        <el-table-column prop="socket" label="接口" width="100" />
        <el-table-column prop="form_factor" label="规格" width="80" />
        <el-table-column prop="power_watt" label="功耗(W)" width="90" align="center" />
        <el-table-column label="价格(元)" width="110" align="right">
          <template #default="{ row }">
            <span class="price">¥{{ formatPrice(row.price) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="70" align="center" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑配件' : '添加配件'" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="90px">
        <el-form-item label="分类" prop="category_id">
          <el-select v-model="form.category_id" placeholder="选择分类" style="width:100%">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="配件名称" />
        </el-form-item>
        <el-form-item label="品牌" prop="brand">
          <el-input v-model="form.brand" placeholder="品牌" />
        </el-form-item>
        <el-form-item label="型号">
          <el-input v-model="form.model" placeholder="型号" />
        </el-form-item>
        <el-row>
          <el-col :span="12">
            <el-form-item label="价格(元)" prop="price">
              <el-input-number v-model="form.price" :min="0" :precision="2" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="功耗(W)">
              <el-input-number v-model="form.power_watt" :min="0" style="width:100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="接口">
              <el-input v-model="form.socket" placeholder="如 LGA1700/AM5" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="规格">
              <el-input v-model="form.form_factor" placeholder="如 ATX/mATX" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="12">
            <el-form-item label="库存">
              <el-input-number v-model="form.stock" :min="0" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="是否上架">
              <el-switch v-model="form.is_active" :active-value="1" :inactive-value="0" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="2" placeholder="配件描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { categoryApi, componentApi } from '../api'

const loading = ref(false)
const saving = ref(false)
const components = ref([])
const categories = ref([])
const brands = ref([])

const filter = reactive({ categoryId: null, brand: null, keyword: '' })
const dialogVisible = ref(false)
const editingId = ref(null)
const formRef = ref()

const form = reactive({
  category_id: null,
  name: '',
  brand: '',
  model: '',
  price: 0,
  power_watt: 0,
  stock: 0,
  socket: '',
  form_factor: '',
  description: '',
  is_active: 1,
})

const rules = {
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
  brand: [{ required: true, message: '请输入品牌', trigger: 'blur' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
}

const formatPrice = (val) => Number(val || 0).toLocaleString('zh-CN', { minimumFractionDigits: 2 })

async function loadCategories() {
  const res = await categoryApi.list()
  categories.value = res.data || []
}

async function loadBrands() {
  const res = await componentApi.brands()
  brands.value = res.data || []
}

async function loadComponents() {
  loading.value = true
  try {
    const params = {}
    if (filter.categoryId) params.category_id = filter.categoryId
    if (filter.brand) params.brand = filter.brand
    if (filter.keyword) params.keyword = filter.keyword
    const res = await componentApi.list(params)
    components.value = res.data || []
  } finally {
    loading.value = false
  }
}

function resetFilter() {
  filter.categoryId = null
  filter.brand = null
  filter.keyword = ''
  loadComponents()
}

function openDialog(row) {
  editingId.value = row?.id || null
  if (row) {
    Object.assign(form, {
      category_id: row.category_id,
      name: row.name,
      brand: row.brand,
      model: row.model || '',
      price: Number(row.price),
      power_watt: row.power_watt,
      stock: row.stock,
      socket: row.socket || '',
      form_factor: row.form_factor || '',
      description: row.description || '',
      is_active: row.is_active,
    })
  } else {
    Object.assign(form, {
      category_id: null, name: '', brand: '', model: '',
      price: 0, power_watt: 0, stock: 0, socket: '', form_factor: '',
      description: '', is_active: 1,
    })
  }
  dialogVisible.value = true
}

async function handleSave() {
  await formRef.value.validate()
  saving.value = true
  try {
    if (editingId.value) {
      await componentApi.update(editingId.value, form)
      ElMessage.success('配件更新成功')
    } else {
      await componentApi.create(form)
      ElMessage.success('配件创建成功')
    }
    dialogVisible.value = false
    loadComponents()
    loadBrands()
  } finally {
    saving.value = false
  }
}

async function handleDelete(row) {
  await ElMessageBox.confirm(`确定删除配件「${row.name}」吗？`, '提示', { type: 'warning' })
  await componentApi.remove(row.id)
  ElMessage.success('删除成功')
  loadComponents()
  loadBrands()
}

onMounted(() => {
  loadCategories()
  loadBrands()
  loadComponents()
})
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

.filter-card {
  margin-bottom: 16px;
}

.price {
  color: #f56c6c;
  font-weight: bold;
}
</style>
