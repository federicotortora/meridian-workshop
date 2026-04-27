<template>
  <div class="restocking">
    <div class="page-header">
      <h2>{{ t('restocking.title') }}</h2>
      <p>{{ t('restocking.description') }}</p>
    </div>

    <!-- Budget input -->
    <div class="budget-bar">
      <label class="budget-label">{{ t('restocking.budgetCeiling') }}</label>
      <div class="budget-input-wrap">
        <span class="currency-prefix">{{ currentCurrency === 'JPY' ? '¥' : '$' }}</span>
        <input
          type="number"
          class="budget-input"
          :placeholder="t('restocking.budgetPlaceholder')"
          :value="budget"
          min="0"
          @input="onBudgetInput"
        />
      </div>
      <span v-if="budget === 0" class="budget-hint">{{ t('restocking.noBudget') }}</span>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>

      <!-- Stats cards -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.itemsNeedingRestock') }}</div>
          <div class="stat-value">{{ items.length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.itemsWithinBudget') }}</div>
          <div class="stat-value">{{ budget > 0 ? itemsWithinBudget.length : items.length }}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.totalEstimatedCost') }}</div>
          <div class="stat-value">{{ formatMoney(totalEstimatedCost) }}</div>
        </div>
        <div class="stat-card" :class="{ 'over-budget': budget > 0 && budgetRemaining < 0 }">
          <div class="stat-label">{{ t('restocking.budgetRemaining') }}</div>
          <div class="stat-value">{{ budget > 0 ? formatMoney(budgetRemaining) : '—' }}</div>
        </div>
      </div>

      <!-- Empty state -->
      <div v-if="items.length === 0" class="empty-state">
        {{ t('restocking.emptyState') }}
      </div>

      <!-- Table -->
      <div v-else class="card">
        <div class="table-container">
          <table class="restocking-table">
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.itemName') }}</th>
                <th>{{ t('restocking.table.category') }}</th>
                <th>{{ t('restocking.table.warehouse') }}</th>
                <th class="num">{{ t('restocking.table.onHand') }}</th>
                <th class="num">{{ t('restocking.table.reorderPoint') }}</th>
                <th class="num">{{ t('restocking.table.shortage') }}</th>
                <th class="num">{{ t('restocking.table.forecastedDemand') }}</th>
                <th class="num">{{ t('restocking.table.estimatedCost') }}</th>
                <th>{{ t('restocking.table.urgency') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="item in items"
                :key="item.id"
                :class="rowClass(item)"
              >
                <td class="sku">{{ item.sku }}</td>
                <td>{{ item.name }}</td>
                <td>{{ item.category }}</td>
                <td>{{ item.warehouse }}</td>
                <td class="num">{{ item.quantity_on_hand }}</td>
                <td class="num">{{ item.reorder_point }}</td>
                <td class="num shortage">{{ item.shortage }}</td>
                <td class="num">{{ item.forecasted_demand ?? '—' }}</td>
                <td class="num">{{ formatMoney(item.estimated_cost) }}</td>
                <td>
                  <span :class="urgencyClass(item.urgency)">
                    {{ t('restocking.urgency.' + item.urgency) }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { api } from '../api'
import { useFilters } from '../composables/useFilters'
import { useI18n } from '../composables/useI18n'
import { formatCurrencyWithDecimals } from '../utils/currency'

const BUDGET_KEY = 'restocking-budget'

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency } = useI18n()
    const { selectedLocation, selectedCategory } = useFilters()

    const loading = ref(true)
    const error = ref(null)
    const items = ref([])
    const budget = ref(Number(sessionStorage.getItem(BUDGET_KEY)) || 0)

    const totalEstimatedCost = computed(() =>
      items.value.reduce((sum, i) => sum + i.estimated_cost, 0)
    )

    const itemsWithinBudget = computed(() => {
      if (budget.value <= 0) return items.value
      let running = 0
      return items.value.filter(i => {
        if (running + i.estimated_cost <= budget.value) {
          running += i.estimated_cost
          return true
        }
        return false
      })
    })

    const budgetUsed = computed(() =>
      itemsWithinBudget.value.reduce((sum, i) => sum + i.estimated_cost, 0)
    )

    const budgetRemaining = computed(() =>
      budget.value > 0 ? budget.value - budgetUsed.value : 0
    )

    const withinBudgetSet = computed(() =>
      new Set(itemsWithinBudget.value.map(i => i.id))
    )

    const loadData = async () => {
      try {
        loading.value = true
        error.value = null
        items.value = await api.getRestocking({
          warehouse: selectedLocation.value,
          category: selectedCategory.value
        })
      } catch (err) {
        error.value = t('common.error')
        console.error('Failed to load restocking data:', err)
      } finally {
        loading.value = false
      }
    }

    watch([selectedLocation, selectedCategory], loadData)
    onMounted(loadData)

    const onBudgetInput = (e) => {
      const val = Number(e.target.value) || 0
      budget.value = val
      sessionStorage.setItem(BUDGET_KEY, val)
    }

    const formatMoney = (amount) =>
      formatCurrencyWithDecimals(amount, currentCurrency.value, 2)

    const rowClass = (item) => {
      if (budget.value <= 0) return ''
      return withinBudgetSet.value.has(item.id) ? 'row-in-budget' : 'row-out-budget'
    }

    const urgencyClass = (urgency) => {
      const map = {
        critical: 'badge badge-critical',
        high: 'badge badge-high',
        medium: 'badge badge-medium',
        low: 'badge badge-low'
      }
      return map[urgency] || 'badge'
    }

    return {
      t, currentCurrency,
      loading, error, items, budget,
      totalEstimatedCost, itemsWithinBudget, budgetUsed, budgetRemaining,
      onBudgetInput, formatMoney, rowClass, urgencyClass
    }
  }
}
</script>

<style scoped>
.restocking { padding: 0; }

.budget-bar {
  display: flex;
  align-items: center;
  gap: 12px;
  background: white;
  border-radius: 12px;
  padding: 1rem 1.5rem;
  margin-bottom: 1.5rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.budget-label {
  font-size: 0.875rem;
  font-weight: 600;
  color: #374151;
  white-space: nowrap;
}

.budget-input-wrap {
  display: flex;
  align-items: center;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  overflow: hidden;
}

.currency-prefix {
  padding: 0.5rem 0.75rem;
  background: #f9fafb;
  color: #6b7280;
  font-size: 0.875rem;
  border-right: 1px solid #d1d5db;
}

.budget-input {
  border: none;
  outline: none;
  padding: 0.5rem 0.75rem;
  font-size: 0.875rem;
  width: 160px;
}

.budget-hint {
  font-size: 0.8rem;
  color: #9ca3af;
  font-style: italic;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 1.25rem 1.5rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  border-left: 4px solid #3b82f6;
}

.stat-card.over-budget { border-left-color: #ef4444; }

.stat-label {
  font-size: 0.8rem;
  color: #64748b;
  margin-bottom: 6px;
}

.stat-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: #0f172a;
}

.card {
  background: white;
  border-radius: 12px;
  padding: 1.5rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.table-container { overflow-x: auto; }

.restocking-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.restocking-table th {
  background: #f8fafc;
  padding: 0.75rem;
  text-align: left;
  font-weight: 600;
  color: #64748b;
  border-bottom: 2px solid #e2e8f0;
  white-space: nowrap;
}

.restocking-table th.num,
.restocking-table td.num { text-align: right; }

.restocking-table td {
  padding: 0.75rem;
  border-bottom: 1px solid #f1f5f9;
  color: #1e293b;
}

.restocking-table td.sku {
  font-family: monospace;
  font-size: 0.8rem;
  color: #64748b;
}

.restocking-table td.shortage {
  font-weight: 700;
  color: #dc2626;
}

.row-in-budget td { background: #f0fdf4; }
.row-out-budget td { color: #94a3b8; }
.row-out-budget td.shortage { color: #cbd5e1; }

.restocking-table tr:hover td { filter: brightness(0.97); }

.badge {
  display: inline-block;
  padding: 0.2rem 0.6rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
}

.badge-critical { background: #fee2e2; color: #991b1b; }
.badge-high     { background: #ffedd5; color: #9a3412; }
.badge-medium   { background: #fef9c3; color: #854d0e; }
.badge-low      { background: #f1f5f9; color: #475569; }

.empty-state {
  text-align: center;
  padding: 3rem;
  color: #64748b;
  background: white;
  border-radius: 12px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.loading {
  text-align: center;
  padding: 3rem;
  color: #64748b;
}

.error {
  background: #fee2e2;
  color: #991b1b;
  padding: 1rem;
  border-radius: 8px;
}
</style>
