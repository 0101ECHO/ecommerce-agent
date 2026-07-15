/* 电商运营 Agent 系统 - 前端交互逻辑 */

const API_BASE = '';

// ===== Tab 切换 =====
function switchTab(tabName) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(el => el.classList.remove('active'));
    document.getElementById(`tab-${tabName}`).classList.add('active');
    event.target.classList.add('active');

    if (tabName === 'dashboard') loadDashboard();
    if (tabName === 'knowledge') loadKnowledgeStats();
}

// ===== 通用 API 调用 =====
async function apiCall(url, method = 'GET', body = null) {
    try {
        const options = { method, headers: { 'Content-Type': 'application/json' } };
        if (body) options.body = JSON.stringify(body);

        const response = await fetch(`${API_BASE}${url}`, options);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return await response.json();
    } catch (error) {
        console.error('API调用失败:', error);
        return { error: error.message };
    }
}

// ===== 数据看板 =====
async function loadDashboard() {
    const data = await apiCall('/api/dashboard/summary');
    if (data.error) return;

    const stats = data.quick_stats;
    document.getElementById('today-sales').textContent = stats['今日销量'];
    document.getElementById('today-revenue').textContent = stats['今日营收'];
    document.getElementById('stock-alert').textContent = stats['库存预警'];
    document.getElementById('pending-tasks').textContent = stats['待处理任务'];

    renderSalesChart(data.sales.daily_data, data.sales.revenue_data);
    renderCategoryChart(data.categories);
    renderAgentStatus(data.agents);
    renderAgentLogs();
}

function renderSalesChart(salesData, revenueData) {
    const ctx = document.getElementById('sales-chart').getContext('2d');
    if (window.salesChartInstance) window.salesChartInstance.destroy();

    window.salesChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
            labels: salesData.map(d => d.date.slice(-5)),
            datasets: [
                {
                    label: '销量',
                    data: salesData.map(d => d.sales),
                    borderColor: '#4F46E5',
                    backgroundColor: 'rgba(79,70,229,0.1)',
                    fill: true,
                    tension: 0.3
                },
                {
                    label: '营收(元)',
                    data: revenueData.map(d => d.revenue),
                    borderColor: '#10B981',
                    backgroundColor: 'rgba(16,185,129,0.1)',
                    fill: true,
                    tension: 0.3,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                y: { title: { display: true, text: '销量' } },
                y1: { position: 'right', title: { display: true, text: '营收(元)' }, grid: { drawOnChartArea: false } }
            }
        }
    });
}

function renderCategoryChart(categoryData) {
    const ctx = document.getElementById('category-chart').getContext('2d');
    if (window.catChartInstance) window.catChartInstance.destroy();

    window.catChartInstance = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categoryData.categories.map(c => c.name),
            datasets: [{
                data: categoryData.categories.map(c => parseInt(c.sales_ratio)),
                backgroundColor: ['#4F46E5', '#818CF8', '#10B981', '#F59E0B', '#EF4444']
            }]
        },
        options: { responsive: true, plugins: { legend: { position: 'bottom' } } }
    });
}

function renderAgentStatus(data) {
    const container = document.getElementById('agent-status-list');
    container.innerHTML = data.agents.map(a => `
        <div class="agent-item">
            <div>
                <span class="agent-item-name">${a.name}</span>
                <div style="font-size:12px;color:#64748B">最近任务: ${a.last_task}</div>
            </div>
            <div>
                <span class="agent-item-status running">${a.status}</span>
                <div style="font-size:12px;color:#64748B">成功率: ${a.success_rate}</div>
            </div>
        </div>
    `).join('');
}

async function renderAgentLogs() {
    const data = await apiCall('/api/dashboard/agent_logs?limit=20');
    if (data.error) return;

    const container = document.getElementById('agent-logs');
    container.innerHTML = data.logs.map(l => `
        <div class="log-item">
            <span class="log-item-time">${l.timestamp.slice(-8)}</span>
            <span class="log-item-agent">${l.agent}</span>
            <span>${l.task.slice(0, 50)}...</span>
            <span style="color:${l.status === '成功' ? '#10B981' : '#EF4444'}">${l.status}</span>
        </div>
    `).join('') || '暂无操作日志';
}

// ===== 选品 Agent =====
async function callSelectionTool(tool) {
    let url = '';
    switch (tool) {
        case 'category':
            url = `/api/selection/category_analysis?category=${document.getElementById('sel-category').value}`;
            break;
        case 'competitor':
            url = `/api/selection/competitor_monitor?product_category=${document.getElementById('sel-competitor-cat').value}`;
            break;
        case 'market':
            url = `/api/selection/market_research?keyword=${document.getElementById('sel-market-keyword').value}`;
            break;
        case 'recommend':
            url = `/api/selection/recommend?category=${document.getElementById('sel-recommend-cat').value}&budget_range=${document.getElementById('sel-recommend-budget').value}`;
            break;
    }
    const result = await apiCall(url);
    document.getElementById('selection-result').textContent = JSON.stringify(result, null, 2);
}

// ===== 定价 Agent =====
async function callPricingTool(tool) {
    let url = '';
    switch (tool) {
        case 'cost':
            url = `/api/pricing/cost_based?cost=${document.getElementById('price-cost').value}&target_margin=${document.getElementById('price-margin').value}`;
            break;
        case 'competitor':
            url = `/api/pricing/competitor_reference?product_category=${document.getElementById('price-comp-cat').value}&our_cost=${document.getElementById('price-comp-cost').value}`;
            break;
        case 'dynamic':
            url = `/api/pricing/dynamic?current_price=${document.getElementById('price-dynamic-current').value}&inventory=${document.getElementById('price-dynamic-inventory').value}&market_demand=${document.getElementById('price-dynamic-demand').value}`;
            break;
        case 'profit':
            url = `/api/pricing/profit_optimize?product_name=${document.getElementById('price-profit-name').value}&cost=${document.getElementById('price-profit-cost').value}&base_price=${document.getElementById('price-profit-base').value}`;
            break;
    }
    const result = await apiCall(url);
    document.getElementById('pricing-result').textContent = JSON.stringify(result, null, 2);
}

// ===== 营销 Agent =====
async function callMarketingTool(tool) {
    let url = '';
    switch (tool) {
        case 'copywriting':
            url = `/api/marketing/copywriting?product_name=${document.getElementById('mkt-product').value}&selling_points=${document.getElementById('mkt-points').value}&style=${document.getElementById('mkt-style').value}`;
            break;
        case 'promotion':
            url = `/api/marketing/promotion?product_name=${document.getElementById('mkt-promo-product').value}&budget=${document.getElementById('mkt-promo-budget').value}&promotion_type=${document.getElementById('mkt-promo-type').value}`;
            break;
        case 'audience':
            url = `/api/marketing/audience?product_category=${document.getElementById('mkt-audience-cat').value}`;
            break;
        case 'ab':
            url = `/api/marketing/ab_test?product_name=${document.getElementById('mkt-ab-product').value}&test_dimension=${document.getElementById('mkt-ab-dimension').value}`;
            break;
    }
    const result = await apiCall(url);
    document.getElementById('marketing-result').textContent = JSON.stringify(result, null, 2);
}

// ===== 知识库 =====
async function loadKnowledgeStats() {
    const stats = await apiCall('/api/knowledge/stats');
    if (stats.error) return;

    document.getElementById('knowledge-stats').innerHTML = `
        <div class="kg-stat"><div class="kg-stat-value">${stats.total_documents}</div><div class="kg-stat-label">文档总数</div></div>
        <div class="kg-stat"><div class="kg-stat-value">${stats.has_vectorstore ? '✅' : '⚠️'}</div><div class="kg-stat-label">向量数据库</div></div>
        <div class="kg-stat"><div class="kg-stat-value">${stats.categories.length}</div><div class="kg-stat-label">知识分类</div></div>
    `;
}

async function searchKnowledge() {
    const query = document.getElementById('kg-search').value;
    const result = await apiCall(`/api/knowledge/search?query=${encodeURIComponent(query)}&top_k=5`, 'POST');
    document.getElementById('knowledge-result').textContent = JSON.stringify(result, null, 2);
}

async function askKnowledge() {
    const question = document.getElementById('kg-question').value;
    const result = await apiCall(`/api/knowledge/ask?question=${encodeURIComponent(question)}`, 'POST');
    document.getElementById('knowledge-result').textContent = JSON.stringify(result, null, 2);
}

async function addKnowledge() {
    const title = document.getElementById('kg-add-title').value;
    const category = document.getElementById('kg-add-category').value;
    const content = document.getElementById('kg-add-content').value;
    if (!content) { alert('请输入知识内容'); return; }
    const result = await apiCall(`/api/knowledge/add?content=${encodeURIComponent(content)}&title=${encodeURIComponent(title)}&category=${encodeURIComponent(category)}`, 'POST');
    document.getElementById('knowledge-result').textContent = JSON.stringify(result, null, 2);
    loadKnowledgeStats();
}

// ===== 初始化 =====
document.addEventListener('DOMContentLoaded', () => {
    loadDashboard();
});
