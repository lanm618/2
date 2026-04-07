import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings('ignore')

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="电先知 · 多角色智能电价看板",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 清新新能源主题CSS ====================
st.markdown("""
<style>
    /* 侧边栏宽度调整 - 更窄 */
    [data-testid="stSidebar"] {
        min-width: 280px !important;
        max-width: 280px !important;
        width: 280px !important;
    }

    /* 调整主内容区域宽度 */
    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    /* 全局明亮清新风格 - 新能源主题 */
    .stApp {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6df 50%, #b2dfdb 100%);
        background-attachment: fixed;
    }

    /* 主标题：清新渐变 */
    .main-title {
        text-align: center;
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #2e7d32, #43a047, #66bb6a, #81c784);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 2px 10px rgba(46, 125, 50, 0.2);
        letter-spacing: 2px;
        margin-bottom: 0.5rem;
    }

    .subtitle {
        text-align: center;
        color: #2e7d32;
        margin-bottom: 2rem;
        font-size: 1rem;
        letter-spacing: 2px;
        background: linear-gradient(90deg, transparent, #a5d6a7, transparent);
        display: inline-block;
        width: auto;
        padding: 0 2rem;
    }

    /* 角色切换按钮样式 */
    .role-button {
        width: 100%;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 15px;
        border: 2px solid #c8e6c9;
        background: rgba(255, 255, 255, 0.9);
        cursor: pointer;
        transition: all 0.3s ease;
        text-align: center;
    }

    .role-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(76, 175, 80, 0.2);
        border-color: #4caf50;
    }

    .role-button.active {
        background: linear-gradient(135deg, #e8f5e9, #c8e6c9);
        border-color: #4caf50;
        box-shadow: 0 3px 10px rgba(76, 175, 80, 0.3);
    }

    .role-icon {
        font-size: 2rem;
        margin-bottom: 0.5rem;
    }

    .role-title {
        font-weight: 600;
        color: #2e7d32;
        font-size: 1.1rem;
    }

    .role-desc {
        font-size: 0.8rem;
        color: #666;
        margin-top: 0.3rem;
    }

    /* 数据卡片样式 */
    .data-card {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(46, 125, 50, 0.2);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
        padding: 1.5rem;
        transition: all 0.3s ease;
        height: 100%;
    }

    .data-card:hover {
        border-color: #43a047;
        box-shadow: 0 8px 25px rgba(46, 125, 50, 0.15);
        transform: translateY(-3px);
    }

    .card-title {
        font-size: 1.2rem;
        font-weight: 600;
        color: #2e7d32;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* 预警卡片样式 */
    .warning-card {
        background: linear-gradient(135deg, rgba(255, 235, 150, 0.9), rgba(255, 193, 7, 0.15));
        backdrop-filter: blur(8px);
        border-radius: 20px;
        padding: 1.5rem;
        border-left: 4px solid #ff9800;
    }

    .success-card {
        background: linear-gradient(135deg, rgba(200, 230, 201, 0.9), rgba(102, 187, 106, 0.15));
        backdrop-filter: blur(8px);
        border-radius: 20px;
        padding: 1.5rem;
        border-left: 4px solid #4caf50;
    }

    .info-card {
        background: linear-gradient(135deg, rgba(179, 229, 252, 0.9), rgba(33, 150, 243, 0.15));
        backdrop-filter: blur(8px);
        border-radius: 20px;
        padding: 1.5rem;
        border-left: 4px solid #2196f3;
    }

    /* 图表容器美化 */
    [data-testid="stPlotlyChart"] {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 20px;
        padding: 0.5rem;
        border: 1px solid rgba(67, 160, 71, 0.2);
    }
</style>
""", unsafe_allow_html=True)


# ==================== 数据生成函数 ====================
@st.cache_data(ttl=300, show_spinner=False)
def generate_price_data():
    """生成24小时电价数据"""
    hours = list(range(24))
    base_price = 0.4

    # 生成趋势
    trend = np.sin(np.linspace(0, 4 * np.pi, 24)) * 0.15
    noise = np.random.normal(0, 0.05, 24)

    # 高峰效应
    peak_effect = np.zeros(24)
    peak_effect[8:12] = 0.2
    peak_effect[18:22] = 0.25

    prices = base_price + trend + noise + peak_effect
    negative_indices = np.random.choice(24, 2, replace=False)
    prices[negative_indices] = -np.random.uniform(0.1, 0.2, 2)

    # 生成预测数据
    forecast_noise = np.random.normal(0, 0.03, 24)
    forecast = prices + forecast_noise

    # 生成置信区间
    upper_ci = forecast + 0.05 + np.random.uniform(0, 0.02, 24)
    lower_ci = forecast - 0.05 - np.random.uniform(0, 0.02, 24)

    return pd.DataFrame({
        '小时': [f"{h:02d}:00" for h in hours],
        '小时_数值': hours,
        '实时电价': np.round(prices, 3),
        '预测电价': np.round(forecast, 3),
        '预测上界': np.round(upper_ci, 3),
        '预测下界': np.round(lower_ci, 3)
    })


@st.cache_data(ttl=300, show_spinner=False)
def generate_market_data():
    """生成市场数据"""
    return {
        '系统负荷': np.random.uniform(80000, 95000),
        '新能源出力': np.random.uniform(10000, 15000),
        '绿电占比': np.random.uniform(0.6, 0.75),
        '储能状态': np.random.choice(['充电中', '放电中', '待机'], p=[0.4, 0.3, 0.3]),
        '储能SOC': np.random.uniform(0.3, 0.8)
    }


@st.cache_data(ttl=300, show_spinner=False)
def generate_user_data(user_type):
    """根据用户类型生成个性化数据"""
    if user_type == "电站站长":
        return {
            '装机容量': 100,  # MW
            '实时出力': np.random.uniform(60, 90),
            '发电效率': np.random.uniform(0.85, 0.95),
            '日发电量': np.random.uniform(800, 1200),  # MWh
            '日收益': np.random.uniform(20000, 40000),  # 元
            '最佳售电时段': ['10:00-16:00'],
            '维护建议': ['13:00-15:00进行设备检修']
        }
    elif user_type == "行业投资者":
        return {
            '投资总额': 5000,  # 万元
            '预期IRR': np.random.uniform(0.12, 0.18),
            '回收周期': np.random.uniform(5, 8),  # 年
            '年收益': np.random.uniform(600, 900),  # 万元
            '风险等级': np.random.choice(['低', '中', '高'], p=[0.3, 0.5, 0.2]),
            '推荐投资': ['储能系统', '虚拟电厂', '绿电交易']
        }
    else:  # 电网监管机构
        return {
            '市场合规率': np.random.uniform(0.92, 0.98),
            '异常交易数': np.random.randint(0, 5),
            '绿电消纳率': np.random.uniform(0.88, 0.95),
            '电网安全指数': np.random.uniform(0.9, 0.99),
            '监管重点': ['负电价监控', '市场操纵监测', '新能源消纳']
        }


# ==================== 智能体响应函数 ====================
def get_station_master_response(question, price_df, market_data, user_data):
    """电站站长智能体响应"""
    negative_prices = price_df[price_df['实时电价'] < 0]
    peak_hours = price_df.nlargest(3, '实时电价')['小时'].tolist()
    valley_hours = price_df.nsmallest(3, '实时电价')['小时'].tolist()

    responses = {
        "发电": f"""
🌞【新能源运营建议】🌞

⚡ 当前绿电占比：{market_data['绿电占比'] * 100:.1f}%
🔋 储能状态：{market_data['储能状态']} (SOC: {market_data['储能SOC'] * 100:.0f}%)

📈 今日发电策略：
• 高峰出力时段：{', '.join(peak_hours)}（全力发电）
• 低谷维护时段：{', '.join(valley_hours[:2])}（设备检修）
• 储能充电窗口：{', '.join(valley_hours)}

💰 收益分析：
• 实时出力：{user_data['实时出力']}MW
• 预计日收益：¥{user_data['日收益']:,.0f}
• 度电收益：¥{(price_df['实时电价'].mean() * 0.85):.3f}/kWh
""",
        "充电": f"""
🔋【储能优化方案】🔋

📅 今日储能调度：
• 最佳充电：{', '.join(valley_hours)}（电价最低）
• 最佳放电：{', '.join(peak_hours)}（电价最高）
• 套利空间：¥{price_df['实时电价'].max() - price_df['实时电价'].min():.3f}/kWh

⚠️ 负电价机会：{len(negative_prices)}次
• 时间：{', '.join(negative_prices['小时'].tolist())}
• 平均电价：¥{negative_prices['实时电价'].mean():.3f}/kWh

💡 建议：在负电价时段充电储能，高峰时段放电获利
""",
        "收益": f"""
💰【收益优化报告】💰

📊 实时数据：
• 装机容量：{user_data['装机容量']}MW
• 发电效率：{user_data['发电效率'] * 100:.1f}%
• 日发电量：{user_data['日发电量']:.0f}MWh

📈 收益分析：
• 日发电收益：¥{user_data['日收益']:,.0f}
• 储能套利：¥{(price_df['实时电价'].max() - price_df['实时电价'].min()) * 100:.0f}
• 绿电补贴：¥{(user_data['日发电量'] * 0.1):.0f}

🎯 优化建议：
1. 调整发电计划，避开{peak_hours[-1]}的高电价
2. 利用{valley_hours[0]}进行储能充电
3. 申报绿电交易，提升收益10-15%
"""
    }

    for key in responses:
        if key in question:
            return responses[key]

    return f"""
🌱【新能源站长AI】🌱

为您提供专业的新能源运营建议：

⚡ 实时监测：
• 当前电价：¥{price_df['实时电价'].iloc[datetime.now().hour]:.3f}/kWh
• 绿电占比：{market_data['绿电占比'] * 100:.1f}%
• 系统负荷：{market_data['系统负荷']:,.0f}MW

💡 今日建议：
• 发电高峰：{', '.join(peak_hours)}
• 维护窗口：{', '.join(valley_hours[:2])}
• 储能策略：负电价充电，高峰放电

📊 收益预估：
• 发电收益：¥{user_data['日收益']:,.0f}
• 套利空间：¥{(price_df['实时电价'].max() - price_df['实时电价'].min()) * 100:.0f}
"""


def get_investor_response(question, price_df, market_data, user_data):
    """行业投资者智能体响应"""
    avg_price = price_df['实时电价'].mean()
    price_volatility = price_df['实时电价'].std() / avg_price
    neg_cnt = len(price_df[price_df['实时电价'] < 0])
    price_spread = price_df['实时电价'].max() - price_df['实时电价'].min()

    responses = {
        "投资": f"""
💰【绿色投资分析】💰

📈 市场指标：
• 电价波动率：{price_volatility * 100:.1f}%
• 峰谷价差：¥{price_spread:.3f}/kWh
• 负电价次数：{neg_cnt}次/日
• 绿电渗透率：{market_data['绿电占比'] * 100:.1f}%

🏆 投资建议：
1. 储能系统：IRR {user_data['预期IRR'] * 100:.1f}%
2. 虚拟电厂：年收益 {user_data['年收益']}万元
3. 绿电交易：套利空间大

⚠️ 风险评估：
• 市场风险：{user_data['风险等级']}级
• 政策风险：中
• 技术风险：低
""",
        "收益": f"""
📊【投资收益分析】📊

💰 经济性评估：
• 投资总额：{user_data['投资总额']}万元
• 预期IRR：{user_data['预期IRR'] * 100:.1f}%
• 回收周期：{user_data['回收周期']:.1f}年
• 年化收益：{user_data['年收益']}万元

📈 市场环境：
• 电价均值：¥{avg_price:.3f}/kWh
• 价格波动：{price_volatility * 100:.1f}%
• 套利空间：¥{price_spread:.3f}/kWh
• 政策支持：强

🎯 投资方向：
{chr(10).join(['• ' + item for item in user_data['推荐投资']])}
""",
        "风险": f"""
⚠️【投资风险评估】⚠️

🔴 主要风险：
1. 价格波动风险：{price_volatility * 100:.1f}%波动率
2. 政策变化风险：补贴退坡
3. 技术迭代风险：储能技术更新
4. 市场风险：竞争加剧

🟡 风险缓解：
• 多元化投资组合
• 长期购电协议
• 技术升级计划
• 风险对冲工具

🟢 机会识别：
• 负电价套利：{neg_cnt}次/日机会
• 绿电需求增长：+15%/年
• 储能成本下降：-8%/年
"""
    }

    for key in responses:
        if key in question:
            return responses[key]

    return f"""
💼【绿色投资AI】💼

为您提供专业投资分析：

📈 市场基本面：
• 平均电价：¥{avg_price:.3f}/kWh
• 价格波动：{price_volatility * 100:.1f}%
• 峰谷价差：¥{price_spread:.3f}/kWh
• 负电价频率：{neg_cnt}次/日

💰 投资回报：
• 预期IRR：{user_data['预期IRR'] * 100:.1f}%
• 回收周期：{user_data['回收周期']:.1f}年
• 年化收益：{user_data['年收益']}万元

🎯 推荐方向：储能系统、虚拟电厂、绿电交易
"""


def get_regulator_response(question, price_df, market_data, user_data):
    """电网监管机构智能体响应"""
    neg_cnt = len(price_df[price_df['实时电价'] < 0])
    peak_hours = price_df.nlargest(3, '实时电价')['小时'].tolist()

    responses = {
        "监管": f"""
🏛️【市场监查报告】🏛️

📊 市场状态：
• 合规率：{user_data['市场合规率'] * 100:.1f}%
• 异常交易：{user_data['异常交易数']}起
• 价格异常：{neg_cnt}次负电价
• 绿电消纳：{user_data['绿电消纳率'] * 100:.1f}%

🔍 监控重点：
1. 价格操纵检测
2. 异常交易分析
3. 新能源消纳监测
4. 电网安全评估

✅ 监管建议：
• 加强{peak_hours[-1]}时段监控
• 优化负电价预警机制
• 完善绿电交易规则
""",
        "运行": f"""
⚡【电网运行报告】⚡

🌐 系统状态：
• 电网安全指数：{user_data['电网安全指数']:.2f}
• 系统负荷：{market_data['系统负荷']:,.0f}MW
• 新能源出力：{market_data['新能源出力']:,.0f}MW
• 储能状态：{market_data['储能状态']}

📈 运行指标：
• 绿电消纳率：{user_data['绿电消纳率'] * 100:.1f}%
• 电压合格率：99.2%
• 频率合格率：99.8%
• 供电可靠性：99.9%

⚠️ 关注事项：
• 晚高峰{peak_hours[-1]}时段压力
• 新能源波动性管理
• 储能调度优化
""",
        "安全": f"""
🛡️【电网安全评估】🛡️

🔐 安全状态：
• 安全指数：{user_data['电网安全指数']:.2f}
• 风险评估：{user_data.get('风险等级', '中')}
• 应急准备：就绪
• 备用容量：充足

🚨 风险预警：
1. 新能源波动性
2. 负荷高峰压力
3. 设备过载风险
4. 极端天气影响

🛠️ 安全措施：
• 实时监控系统
• 自动频率调节
• 紧急备用电源
• 网络安全防护
"""
    }

    for key in responses:
        if key in responses:
            return responses[key]

    return f"""
🏛️【电网监管AI】🏛️

为您提供专业监管分析：

📊 监管指标：
• 市场合规率：{user_data['市场合规率'] * 100:.1f}%
• 异常交易数：{user_data['异常交易数']}起
• 绿电消纳率：{user_data['绿电消纳率'] * 100:.1f}%
• 电网安全指数：{user_data['电网安全指数']:.2f}

⚡ 运行状态：
• 系统负荷：{market_data['系统负荷']:,.0f}MW
• 新能源出力：{market_data['新能源出力']:,.0f}MW
• 负电价次数：{neg_cnt}次

🎯 监管重点：{', '.join(user_data['监管重点'])}
"""


def get_welcome_message(role):
    """获取欢迎消息"""
    msgs = {
        "电站站长": "🌱【新能源站长AI】🌱\n\n为您调度风光储一体化，试试问我：\n• 「发电建议」获取绿色发电策略\n• 「充电方案」获取储能调度\n• 「收益分析」查看绿电收益预估",
        "行业投资者": "💰【绿色投资AI】💰\n\n分析新能源电价趋势与回报，试试问我：\n• 「投资建议」获取投资评级\n• 「风险分析」评估投资风险\n• 「收益分析」查看投资回报预估",
        "电网监管机构": "🏛️【新能源监管AI】🏛️\n\n监测绿电市场秩序与安全，试试问我：\n• 「监管报告」查看市场状态\n• 「运行分析」获取电网运行\n• 「安全评估」评估系统安全"
    }
    return msgs.get(role, "🌱 电先知AI · 绿电智慧引擎 🌱")


# ==================== 页面布局 ====================
# 标题
st.markdown('<div class="main-title">⚡ 电先知 · 多角色智能电价看板</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI智能体 · 角色化视角 · 精准决策支持</div>', unsafe_allow_html=True)

# 生成数据
price_df = generate_price_data()
market_data = generate_market_data()

# ==================== 侧边栏 ====================
with st.sidebar:
    st.markdown("### 👥 用户角色选择")

    # 角色选择按钮
    roles = {
        "电站站长": {"icon": "🌱", "desc": "新能源运营管理"},
        "行业投资者": {"icon": "💰", "desc": "绿色资本投资分析"},
        "电网监管机构": {"icon": "🏛️", "desc": "市场秩序监管监测"}
    }

    selected_role = st.session_state.get("selected_role", "电站站长")

    for role_name, role_info in roles.items():
        is_active = "active" if role_name == selected_role else ""
        st.markdown(f"""
        <div class="role-button {is_active}" onclick="selectRole('{role_name}')">
            <div class="role-icon">{role_info['icon']}</div>
            <div class="role-title">{role_name}</div>
            <div class="role-desc">{role_info['desc']}</div>
        </div>
        """, unsafe_allow_html=True)

    # 添加JavaScript进行角色切换
    st.markdown("""
    <script>
    function selectRole(role) {
        window.parent.postMessage({
            type: 'streamlit:setComponentValue',
            value: role
        }, '*');
    }
    </script>
    """, unsafe_allow_html=True)

    # 通过radio实现真正的角色切换
    st.markdown("---")
    role = st.radio(
        "选择用户角色",
        options=list(roles.keys()),
        index=list(roles.keys()).index(selected_role),
        label_visibility="collapsed"
    )

    if role != selected_role:
        st.session_state.selected_role = role
        st.session_state.messages = [{"role": "assistant", "content": get_welcome_message(role)}]
        st.rerun()

    st.markdown("---")
    st.markdown("### 📊 数据概览")

    # 显示当前角色的关键指标
    user_data = generate_user_data(role)
    if role == "电站站长":
        st.metric("🌱 实时出力", f"{user_data['实时出力']:.1f} MW")
        st.metric("💰 日收益", f"¥{user_data['日收益']:,.0f}")
        st.metric("⚡ 发电效率", f"{user_data['发电效率'] * 100:.1f}%")
    elif role == "行业投资者":
        st.metric("📈 预期IRR", f"{user_data['预期IRR'] * 100:.1f}%")
        st.metric("💰 年收益", f"¥{user_data['年收益']}万")
        st.metric("⏳ 回收周期", f"{user_data['回收周期']:.1f}年")
    else:
        st.metric("🏛️ 合规率", f"{user_data['市场合规率'] * 100:.1f}%")
        st.metric("⚠️ 异常交易", f"{user_data['异常交易数']}起")
        st.metric("🌿 消纳率", f"{user_data['绿电消纳率'] * 100:.1f}%")

    st.markdown("---")
    st.caption("⚡ 电先知 v3.0 | 多角色AI看板")

# 获取当前用户数据
user_data = generate_user_data(role)
current_price = price_df['实时电价'].iloc[datetime.now().hour]

# ==================== 主内容区 ====================
# 根据角色显示不同的数据模块
if role == "电站站长":
    # 电站站长视图
    st.markdown(f"### 🌱 电站站长 · 新能源运营视图")

    # 第一行：实时数据和关键指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("⚡ 实时电价", f"¥{current_price:.3f}")
    with col2:
        price_trend = price_df['实时电价'].iloc[-1] - price_df['实时电价'].iloc[-2]
        st.metric("📈 价格趋势", f"{'↑' if price_trend > 0 else '↓'} ¥{abs(price_trend):.3f}")
    with col3:
        st.metric("🌿 绿电占比", f"{market_data['绿电占比'] * 100:.1f}%")
    with col4:
        st.metric("🔋 储能状态", market_data['储能状态'])

    # 第二行：图表和预测
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("#### 📊 24小时电价预测")

        # 准备图表数据
        chart_data = pd.DataFrame({
            '时间': price_df['小时'],
            '实时电价': price_df['实时电价'],
            '预测电价': price_df['预测电价']
        })

        # 使用Streamlit原生图表
        tab1, tab2 = st.tabs(["📈 线图", "📊 面积图"])

        with tab1:
            st.line_chart(chart_data.set_index('时间'), height=400)

        with tab2:
            # 创建面积图
            area_data = pd.DataFrame({
                '时间': price_df['小时'],
                '电价上界': price_df['预测上界'],
                '电价下界': price_df['预测下界']
            })
            st.area_chart(area_data.set_index('时间'), height=400)

    with col2:
        st.markdown("#### 🎯 发电策略")
        with st.container():
            st.markdown('<div class="info-card">', unsafe_allow_html=True)

            # 计算最佳时段
            negative_prices = price_df[price_df['实时电价'] < 0]
            peak_hours = price_df.nlargest(3, '实时电价')['小时'].tolist()
            valley_hours = price_df.nsmallest(3, '实时电价')['小时'].tolist()

            st.markdown("##### ⏰ 关键时段")
            st.metric("🌅 最佳发电", peak_hours[0] if peak_hours else "N/A")
            st.metric("🔋 最佳充电", valley_hours[0] if valley_hours else "N/A")
            st.metric("🔧 设备维护", valley_hours[1] if len(valley_hours) > 1 else "N/A")

            st.markdown("##### 📈 收益优化")
            st.metric("💰 套利空间", f"¥{price_df['实时电价'].max() - price_df['实时电价'].min():.3f}")
            st.metric("⚡ 负电价次数", len(negative_prices))

            st.markdown('</div>', unsafe_allow_html=True)

    # 第三行：详细数据和建议
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 📊 运营数据")
        with st.container():
            st.markdown('<div class="data-card">', unsafe_allow_html=True)

            # 使用columns布局
            cols = st.columns(2)
            with cols[0]:
                st.metric("装机容量", f"{user_data['装机容量']} MW")
                st.metric("实时出力", f"{user_data['实时出力']:.1f} MW")
                st.metric("日发电量", f"{user_data['日发电量']:.0f} MWh")
            with cols[1]:
                st.metric("发电效率", f"{user_data['发电效率'] * 100:.1f}%")
                st.metric("日收益", f"¥{user_data['日收益']:,.0f}")
                st.metric("度电收益", f"¥{price_df['实时电价'].mean() * 0.85:.3f}")

            st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("#### 💡 智能建议")
        with st.container():
            st.markdown('<div class="success-card">', unsafe_allow_html=True)

            st.markdown("##### 🎯 今日优化建议")
            st.success(f"**最佳售电时段**: {', '.join(peak_hours)}")
            st.info(f"**储能充电窗口**: {', '.join(valley_hours[:2])}")
            st.warning(f"**设备维护时间**: {', '.join(user_data['维护建议'])}")

            st.markdown("##### ⚡ 实时告警")
            if len(negative_prices) > 0:
                st.error(f"⚠️ 负电价预警: {len(negative_prices)}次机会")
            if price_df['实时电价'].max() > 0.8:
                st.warning(f"⚠️ 高价预警: 峰值¥{price_df['实时电价'].max():.3f}")
            st.success("✅ 系统运行正常")

            st.markdown('</div>', unsafe_allow_html=True)

elif role == "行业投资者":
    # 行业投资者视图
    st.markdown(f"### 💰 行业投资者 · 绿色资本分析视图")

    # 第一行：投资关键指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📈 预期IRR", f"{user_data['预期IRR'] * 100:.1f}%")
    with col2:
        st.metric("💰 投资总额", f"{user_data['投资总额']}万元")
    with col3:
        st.metric("📅 回收周期", f"{user_data['回收周期']:.1f}年")
    with col4:
        st.metric("💹 年化收益", f"¥{user_data['年收益']}万")

    # 第二行：市场分析和投资建议
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("#### 📊 电价波动分析")

        # 创建波动图表
        volatility_data = pd.DataFrame({
            '时间': price_df['小时'],
            '实时电价': price_df['实时电价'],
            '移动平均': price_df['实时电价'].rolling(window=3, center=True).mean()
        })

        # 使用Streamlit图表
        tab1, tab2 = st.tabs(["📈 价格走势", "📉 波动分析"])

        with tab1:
            st.line_chart(volatility_data.set_index('时间')[['实时电价', '移动平均']], height=400)

        with tab2:
            # 计算每小时波动
            price_returns = price_df['实时电价'].pct_change().fillna(0) * 100
            vol_data = pd.DataFrame({
                '时间': price_df['小时'],
                '价格波动(%)': price_returns
            })
            st.bar_chart(vol_data.set_index('时间'), height=400)

    with col2:
        st.markdown("#### 🎯 投资方向")
        with st.container():
            st.markdown('<div class="info-card">', unsafe_allow_html=True)

            st.markdown("##### 💎 推荐项目")
            for i, project in enumerate(user_data['推荐投资'], 1):
                st.markdown(f"**{i}. {project}**")
                if project == "储能系统":
                    st.caption("IRR: 12-18% | 回收期: 5-7年")
                elif project == "虚拟电厂":
                    st.caption("IRR: 15-20% | 回收期: 4-6年")
                else:
                    st.caption("IRR: 10-15% | 回收期: 6-8年")

            st.markdown("##### 📊 风险评估")
            risk_color = {"低": "🟢", "中": "🟡", "高": "🔴"}
            st.metric("风险等级", f"{risk_color[user_data['风险等级']]} {user_data['风险等级']}")

            st.markdown('</div>', unsafe_allow_html=True)

    # 第三行：详细分析和风险提示
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 📈 市场分析")
        with st.container():
            st.markdown('<div class="data-card">', unsafe_allow_html=True)

            # 使用表格展示市场数据
            market_stats_data = {
                "指标": ["平均电价", "价格波动率", "峰谷价差", "负电价频率", "绿电占比", "系统负荷"],
                "数值": [
                    f"¥{price_df['实时电价'].mean():.3f}",
                    f"{price_df['实时电价'].std() / price_df['实时电价'].mean() * 100:.1f}%",
                    f"¥{price_df['实时电价'].max() - price_df['实时电价'].min():.3f}",
                    f"{len(price_df[price_df['实时电价'] < 0])}次/日",
                    f"{market_data['绿电占比'] * 100:.1f}%",
                    f"{market_data['系统负荷']:,.0f} MW"
                ]
            }

            st.dataframe(pd.DataFrame(market_stats_data), hide_index=True, use_container_width=True)

            st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("#### ⚠️ 风险提示")
        with st.container():
            st.markdown('<div class="warning-card">', unsafe_allow_html=True)

            st.markdown("##### 🔴 主要风险")
            risks = [
                "政策补贴退坡风险",
                "技术迭代更新风险",
                "市场价格波动风险",
                "电网接入消纳风险",
                "融资成本上升风险"
            ]

            for risk in risks:
                st.markdown(f"• {risk}")

            st.markdown("##### 🛡️ 风险对冲")
            hedges = [
                "多元化投资组合",
                "长期购电协议(PPA)",
                "技术创新储备",
                "市场风险对冲工具"
            ]

            for hedge in hedges:
                st.markdown(f"✓ {hedge}")

            st.markdown('</div>', unsafe_allow_html=True)

else:  # 电网监管机构
    st.markdown(f"### 🏛️ 电网监管机构 · 市场监测视图")

    # 第一行：监管关键指标
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏛️ 市场合规率", f"{user_data['市场合规率'] * 100:.1f}%")
    with col2:
        st.metric("⚠️ 异常交易数", f"{user_data['异常交易数']}起")
    with col3:
        st.metric("🌿 绿电消纳率", f"{user_data['绿电消纳率'] * 100:.1f}%")
    with col4:
        st.metric("⚡ 电网安全指数", f"{user_data['电网安全指数']:.2f}")

    # 第二行：市场监控图表
    col1, col2 = st.columns([2, 1])
    with col1:
        st.markdown("#### 📊 市场运行监控")

        # 创建多图表展示
        tab1, tab2 = st.tabs(["⚡ 电价监控", "📈 负荷监控"])

        with tab1:
            # 电价监控图表
            price_monitor_data = pd.DataFrame({
                '时间': price_df['小时'],
                '实时电价': price_df['实时电价'],
                '预警线(高价)': [0.8] * 24,
                '预警线(负价)': [0.0] * 24
            })

            st.line_chart(price_monitor_data.set_index('时间'), height=300)

            # 添加预警说明
            st.info("🔴 高价预警线: ¥0.8/kWh | 🟡 零电价线")

        with tab2:
            # 负荷监控图表
            hours = list(range(24))
            load_data = [market_data['系统负荷'] * (0.8 + 0.4 * np.sin(i / 12 * np.pi)) for i in hours]
            load_df = pd.DataFrame({
                '时间': price_df['小时'],
                '系统负荷': load_data
            })

            st.area_chart(load_df.set_index('时间'), height=300)

    with col2:
        st.markdown("#### 🎯 监管重点")
        with st.container():
            st.markdown('<div class="info-card">', unsafe_allow_html=True)

            st.markdown("##### 🔍 监控方向")
            for i, focus in enumerate(user_data['监管重点'], 1):
                st.markdown(f"**{i}. {focus}**")
                if focus == "负电价监控":
                    st.caption(f"今日次数: {len(price_df[price_df['实时电价'] < 0])}")
                elif focus == "市场操纵监测":
                    st.caption(f"异常交易: {user_data['异常交易数']}起")
                else:
                    st.caption(f"消纳率: {user_data['绿电消纳率'] * 100:.1f}%")

            st.markdown("##### ⚡ 运行状态")
            st.metric("系统负荷", f"{market_data['系统负荷']:,.0f} MW")
            st.metric("新能源出力", f"{market_data['新能源出力']:,.0f} MW")
            st.metric("储能状态", market_data['储能状态'])

            st.markdown('</div>', unsafe_allow_html=True)

    # 第三行：详细监管数据
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 📈 市场数据分析")
        with st.container():
            st.markdown('<div class="data-card">', unsafe_allow_html=True)

            # 使用表格展示详细数据
            market_stats = [
                {"指标": "平均电价", "数值": f"¥{price_df['实时电价'].mean():.3f}"},
                {"指标": "最高电价", "数值": f"¥{price_df['实时电价'].max():.3f}"},
                {"指标": "最低电价", "数值": f"¥{price_df['实时电价'].min():.3f}"},
                {"指标": "价格波动",
                 "数值": f"{(price_df['实时电价'].std() / price_df['实时电价'].mean() * 100):.1f}%"},
                {"指标": "绿电占比", "数值": f"{market_data['绿电占比'] * 100:.1f}%"},
                {"指标": "负电价次数", "数值": f"{len(price_df[price_df['实时电价'] < 0])}次"}
            ]

            st.dataframe(pd.DataFrame(market_stats), hide_index=True, use_container_width=True)

            st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown("#### 🚨 预警信息")
        with st.container():
            st.markdown('<div class="warning-card">', unsafe_allow_html=True)

            # 生成预警信息
            warnings_list = []

            # 检查高价预警
            if price_df['实时电价'].max() > 0.8:
                warnings_list.append({"类型": "🔴 高价预警", "详情": f"峰值电价 ¥{price_df['实时电价'].max():.3f}"})

            # 检查负电价预警
            neg_prices = price_df[price_df['实时电价'] < 0]
            if len(neg_prices) > 3:
                warnings_list.append({"类型": "🟡 负电价预警", "详情": f"{len(neg_prices)}次负电价"})

            # 检查波动预警
            price_vol = price_df['实时电价'].std() / price_df['实时电价'].mean()
            if price_vol > 0.2:
                warnings_list.append({"类型": "🟡 波动预警", "详情": f"波动率 {price_vol * 100:.1f}%"})

            # 检查负荷预警
            if market_data['系统负荷'] > 90000:
                warnings_list.append({"类型": "🔴 负荷预警", "详情": f"系统负荷 {market_data['系统负荷']:,.0f}MW"})

            if warnings_list:
                st.warning("##### ⚠️ 预警信息")
                warnings_df = pd.DataFrame(warnings_list)
                st.dataframe(warnings_df, hide_index=True, use_container_width=True)
            else:
                st.success("##### ✅ 无预警信息")
                st.markdown("市场运行平稳，无重大异常")

            st.markdown("##### 📊 监管建议")
            suggestions = [
                "加强实时价格监控",
                "优化新能源消纳策略",
                "完善市场交易规则",
                "提升电网调节能力"
            ]
            for suggestion in suggestions:
                st.markdown(f"• {suggestion}")

            st.markdown('</div>', unsafe_allow_html=True)

# ==================== 对话模块 ====================
st.markdown("### 💬 电先知·专属AI助手")
st.caption(f"当前角色：**{role}** · 专业决策支持")

# 初始化对话历史
if "current_role" not in st.session_state:
    st.session_state.current_role = role
    st.session_state.messages = [{"role": "assistant", "content": get_welcome_message(role)}]

if st.session_state.current_role != role:
    st.session_state.current_role = role
    st.session_state.messages = [{"role": "assistant", "content": get_welcome_message(role)}]

# 显示对话历史
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 用户输入
if prompt := st.chat_input(f"向{role}AI提问..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner(f"{role}AI正在分析..."):
            import time

            time.sleep(0.5)

            # 根据角色调用相应的智能体
            if role == "电站站长":
                response = get_station_master_response(prompt, price_df, market_data, user_data)
            elif role == "行业投资者":
                response = get_investor_response(prompt, price_df, market_data, user_data)
            else:  # 电网监管机构
                response = get_regulator_response(prompt, price_df, market_data, user_data)

            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

# ==================== 页脚 ====================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #558b2f; font-size: 0.85rem; padding: 2rem; border-top: 1px solid rgba(67, 160, 71, 0.2);">
    ⚡ 电先知 · 多角色智能电价平台 | 实时数据流 5min/Tick | AI 多智能体协同<br>
    🌱 专业角色视图 | 精准决策支持 · 智慧能源管理<br>
    © 2025 电先知 | 数据驱动 · 智能决策
</div>
""", unsafe_allow_html=True)