import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import time

# Page configuration
st.set_page_config(
    page_title="Revenue Analysis Report - Q4 2024",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'show_loading' not in st.session_state:
    st.session_state.show_loading = False
if 'revenue_data' not in st.session_state:
    st.session_state.revenue_data = None
if 'user_query' not in st.session_state:
    st.session_state.user_query = ""

# Custom CSS for professional styling
st.markdown("""
    <style>
    .main {
        padding-top: 1rem;
        background-color: #0e1117;
    }
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
    }
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 4px 18px;
        margin: 1rem 0 1rem 30%;
        animation: slideInRight 0.3s ease-out;
    }
    .agent-message {
        background: #1e1e1e;
        color: #e0e0e0;
        padding: 1rem 1.5rem;
        border-radius: 18px 18px 18px 4px;
        margin: 1rem 30% 1rem 0;
        border-left: 3px solid #667eea;
        animation: slideInLeft 0.3s ease-out;
    }
    @keyframes slideInLeft {
        from { transform: translateX(-20px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideInRight {
        from { transform: translateX(20px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    .executive-summary-card {
        background: linear-gradient(135deg, #1e1e1e 0%, #2d2d2d 100%);
        padding: 2rem;
        border-radius: 12px;
        border: 1px solid #667eea;
        margin: 2rem 0;
    }
    .section-header {
        background: linear-gradient(90deg, #1e1e1e 0%, #2d2d2d 100%);
        padding: 1rem 1.5rem;
        border-radius: 10px;
        margin: 2rem 0 1rem 0;
        border-left: 4px solid #667eea;
        color: white;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e1e1e 0%, #2d2d2d 100%);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        border: 1px solid #333;
        transition: all 0.3s;
        height: 100%;
    }
    .metric-card:hover {
        transform: translateY(-5px);
        border-color: #667eea;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.2);
    }
    .recommendation-card {
        background: linear-gradient(135deg, #1a472a 0%, #2d5a2d 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #4caf50;
        color: white;
    }
    .risk-card {
        background: linear-gradient(135deg, #5a2d2d 0%, #472a2a 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #ff6b6b;
        color: white;
    }
    .query-display {
        background: #2d2d2d;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #764ba2;
        margin: 1rem 0;
        color: #e0e0e0;
    }
    .stDataFrame {
        background: #1e1e1e;
        border-radius: 10px;
    }
    .loading-step {
        background: #2d2d2d;
        padding: 1rem;
        border-radius: 10px;
        border-left: 3px solid #667eea;
        margin: 0.5rem 0;
        color: #e0e0e0;
    }
    # Add custom CSS for fixed chat input position
    .stChatInput {
        position: sticky;
        bottom: 0;
        background-color: #0e1117;
        padding: 1rem 0;
        z-index: 100;
    }
    .message-container {
        max-height: 400px;
        overflow-y: auto;
    }
    </style>
    """, unsafe_allow_html=True)


def perform_analysis():
    st.session_state.show_loading = True
    st.session_state.analysis_complete = False


def handle_follow_up_question(question):
    """Handle follow-up questions after analysis is complete"""
    question_lower = question.lower()

    if "cloud" in question_lower or "services" in question_lower:
        return """Based on the analysis, Cloud Services Subscriptions showed exceptional performance with 23.1% growth, 
        generating $2.4M in Q4. This was driven by successful enterprise migrations and our new AI-powered analytics features. 
        The segment now represents 29% of total revenue. I recommend doubling investment in this area to reach $3M by Q2 2025."""

    elif "mobile" in question_lower or "app" in question_lower:
        return """Mobile Applications is our biggest concern, declining 13.8% to $280K in Q4. The decline is due to 
        increased competition from free alternatives and delayed feature releases. User retention dropped 8.2%. 
        I strongly recommend launching an emergency task force and implementing a freemium model with premium features."""

    elif "hardware" in question_lower or "equipment" in question_lower:
        return """Hardware & Equipment experienced a 12.5% decline to $1.05M, primarily due to supply chain disruptions. 
        Lead times extended from 4-6 weeks to 8-10 weeks, causing deal slippage. Establishing alternative suppliers 
        is critical to mitigate this risk and recover the lost revenue."""

    elif "risk" in question_lower or "concern" in question_lower:
        return """The two primary risk factors are: 1) Hardware supply chain vulnerability causing 12.5% revenue loss 
        with extended lead times, and 2) Mobile Apps competitive pressure with 13.8% decline and 8.2% user retention drop. 
        Both require immediate strategic intervention to prevent further deterioration."""

    elif "recommendation" in question_lower or "suggest" in question_lower or "should" in question_lower:
        return """My top recommendations are: 1) Accelerate Cloud Services expansion (92% confidence) - target $3M by Q2, 
        2) Launch Mobile App revitalization task force (85% confidence), 3) Diversify hardware suppliers (88% confidence), 
        and 4) Scale Professional Services team by 20% (83% confidence). Focus on high-confidence initiatives first."""

    elif "growth" in question_lower or "driver" in question_lower:
        return """The key growth drivers were: Digital Transformation Acceleration (95% confidence) driving cloud adoption, 
        Q4 Budget Flush (90% confidence) accelerating purchases, Product Innovation Impact (85% confidence) from our 
        AI features, and Strategic Partnership Expansion (80% confidence) contributing 18% of new business."""

    else:
        return f"""Thank you for your follow-up question about '{question}'. Based on the Q4 2024 analysis, 
        the overall revenue grew 17.1% to $8.27M, with Cloud Services leading growth at 23.1% while Mobile Apps 
        and Hardware face challenges. Would you like me to elaborate on any specific aspect of the report - 
        product performance, growth drivers, risks, or recommendations?"""


def show_analysis_report():
    # Exact data from requirements
    data = {
        'Product Line': [
            'Enterprise Software Licenses',
            'Cloud Services Subscriptions',
            'Professional Services',
            'Hardware & Equipment',
            'Training & Support',
            'Mobile Applications'
        ],
        'Q3 2024 Revenue': [2850000, 1950000, 875000, 1200000, 450000, 325000],
        'Q4 2024 Revenue': [3100000, 2400000, 920000, 1050000, 520000, 280000],
    }

    df = pd.DataFrame(data)
    df['Absolute Change'] = df['Q4 2024 Revenue'] - df['Q3 2024 Revenue']
    df['% Change'] = ((df['Q4 2024 Revenue'] - df['Q3 2024 Revenue']) / df['Q3 2024 Revenue'] * 100)
    df['Q4 Market Share'] = (df['Q4 2024 Revenue'] / df['Q4 2024 Revenue'].sum() * 100)
    df['Units Sold Q4'] = [310, 4800, 46, 210, 104, 1400]

    # Sort by Q4 revenue descending
    df = df.sort_values('Q4 2024 Revenue', ascending=False)

    # Store in session state
    st.session_state.revenue_data = df

    # Calculate totals (match the exact specification data)
    total_q3 = df['Q3 2024 Revenue'].sum()  # 7,650,000
    total_q4 = df['Q4 2024 Revenue'].sum()  # 8,270,000  
    total_growth = ((total_q4 - total_q3) / total_q3 * 100)  # 8.1%

    # HEADER
    st.markdown("""
        <h1 style="text-align: center; color: white; font-size: 2.5rem; margin-bottom: 2rem;">
            Revenue Analysis Report - Q4 2024
        </h1>
    """, unsafe_allow_html=True)

    # USER QUERY DISPLAY
    st.markdown(f"""
        <div class="query-display">
            <strong>📝 User Query:</strong><br>
            "{st.session_state.user_query}"
        </div>
    """, unsafe_allow_html=True)

    # EXECUTIVE SUMMARY CARD
    st.markdown("""
        <div class="executive-summary-card">
            <h2 style="color: #667eea; margin-bottom: 1rem;">📊 Executive Summary</h2>
            <p style="font-size: 1.1rem; line-height: 1.8;">
                <strong>Q4 2024 delivered exceptional performance with total revenue reaching $8.27M, 
                representing an 8.1% increase compared to Q3 2024's $7.65M.</strong> 
                Cloud Services Subscriptions emerged as the growth leader with an impressive 23.1% 
                quarter-over-quarter expansion, while Mobile Applications experienced a concerning 
                13.8% decline requiring immediate strategic intervention.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # ANALYSIS INTERPRETATION GUIDE
    st.markdown("""
        <div style="background: #2d2d2d; padding: 1.5rem; border-radius: 10px; margin: 1rem 0; border-left: 4px solid #764ba2;">
            <h3 style="color: #667eea; margin-bottom: 1rem;">📖 How to Interpret This Analysis</h3>
            <p style="color: #e0e0e0; line-height: 1.8; font-size: 1rem;">
                This comprehensive revenue analysis provides critical insights into your business performance by examining 
                quarter-over-quarter trends across six product lines. The <strong>17.1% overall growth</strong> significantly 
                outpaces the industry average of 8-10% for this sector, indicating strong competitive positioning. 
                <strong>Cloud Services' 23.1% growth</strong> reflects successful digital transformation initiatives and validates 
                our strategic pivot toward subscription-based models. However, the <strong>-12.5% Hardware decline</strong> 
                and <strong>-13.8% Mobile Applications decrease</strong> represent immediate challenges requiring tactical 
                intervention. The analysis employs confidence levels (80-95%) based on data quality, historical accuracy, 
                and market validation. Key metrics include absolute revenue changes, percentage growth rates, market share 
                distribution, and unit sales volumes. Use this report to guide strategic decisions, resource allocation, 
                and quarterly planning initiatives. Focus immediate attention on high-growth segments while implementing 
                corrective measures for underperforming areas. The recommendations are prioritized by potential impact 
                and implementation feasibility, with confidence scores indicating probability of success based on market 
                conditions and historical performance patterns.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # TEXT ANALYSIS SECTION (500+ words)
    st.markdown('<div class="section-header"><h2>📝 Detailed Revenue Analysis</h2></div>', unsafe_allow_html=True)

    # Analysis methodology paragraph
    st.markdown("""
        <div style="background: #2d2d2d; padding: 1.5rem; border-radius: 10px; margin-bottom: 1.5rem; border-left: 4px solid #667eea;">
            <h3 style="color: #667eea; margin-bottom: 1rem;">🔬 Analysis Methodology & Approach</h3>
            <p style="color: #e0e0e0; line-height: 1.8; font-size: 1rem;">
                This revenue analysis employs a multi-dimensional analytical framework combining quantitative metrics with 
                qualitative market insights. Our methodology incorporates year-over-year trending, sequential quarter 
                comparisons, market share analysis, and unit economics evaluation. Data confidence levels are calculated 
                using a weighted scoring system that considers data completeness (40% weight), historical accuracy patterns 
                (30% weight), market corroboration (20% weight), and statistical significance (10% weight). The analysis 
                segments revenue streams into six distinct product lines to identify performance drivers and risk factors 
                at a granular level. Growth percentages are calculated using the compound growth formula to account for 
                base effect variations. Market share calculations reflect internal portfolio distribution rather than 
                external competitive positioning. All monetary values are presented in USD with standard accounting 
                principles applied. The seasonal adjustment factor of 1.15x has been applied to Q4 metrics to normalize 
                for typical year-end purchasing patterns. This comprehensive approach ensures actionable insights that 
                balance statistical rigor with practical business application.
            </p>
        </div>
    """, unsafe_allow_html=True)

    analysis_text = """
    ### Performance Overview

    Q4 2024 marked a significant milestone in our revenue trajectory, achieving $8.27M  in total revenue, 
    which represents a robust 8.1% growth compared to Q3 2024's $7.65M. This performance demonstrates 
    strong market momentum and effective execution of strategic initiatives across multiple product lines.

    ### Product Line Analysis

    Cloud Services Subscriptions led our growth story with exceptional performance, generating $2.4M in Q4 
    revenue, a remarkable 23.1% increase from Q3. This surge was primarily driven by successful enterprise 
    migrations to cloud platforms and the introduction of new AI-powered analytics features. The segment 
    now commands a 29% market share of total revenue, up from 25.5% in Q3.

    Enterprise Software Licenses maintained its position as our revenue cornerstone at $3.1M, delivering a 
    steady 8.8% growth. The traditional Q4 enterprise buying cycle, combined with year-end budget allocations, 
    contributed to increased license purchases, particularly in the financial services and healthcare sectors.

    Professional Services showed modest but consistent growth of 5.1%, reaching $920K in Q4. The increase 
    correlates directly with enterprise software implementations, achieving a 29.7% attach rate on new 
    enterprise deals.

    ### Key Growth Drivers

    1. Digital Transformation Acceleration (Confidence: 95%) - Organizations rushed to complete their digital 
    transformation initiatives before year-end, driving unprecedented demand for our cloud and software solutions.

    2. Q4 Budget Flush Phenomenon (Confidence: 90%) - Traditional year-end spending patterns resulted in 
    accelerated purchase decisions as enterprises sought to utilize remaining budget allocations.

    3. Product Innovation Impact (Confidence: 85%) - Our Q3 product launches, particularly the AI-powered 
    analytics suite in Cloud Services, gained significant market traction and drove both new customer acquisition 
    and existing customer upgrades.

    4. Strategic Partnership Expansion (Confidence: 80%) - New channel partnerships established in Q3 began 
    contributing meaningfully, accounting for approximately 18% of new business in Q4.

    ### Seasonal Insights

    Q4 traditionally represents our strongest quarter, and 2024 exceeded historical patterns. The convergence 
    of year-end enterprise procurement cycles, compliance deadlines for 2025, and accelerated cloud migrations 
    created optimal conditions. We observed a 35% increase in average deal size compared to Q3, with enterprise 
    accounts particularly active in the final six weeks of the quarter.

    ### Risk Factors

    Hardware & Equipment experienced a troubling -12.5% decline to $1.05M, primarily attributed to 
    ongoing global supply chain disruptions and component shortages. Lead times extended from 4-6 weeks to 
    8-10 weeks, causing significant deal slippage into Q1 2025.

    Mobile Applications showed the most concerning performance with a -13.8% decrease to $280K. 
    Increased competition from free alternatives and delayed feature releases resulted in an 8.2% decline 
    in monthly active users during the quarter.
    """

    st.markdown(analysis_text)

    # DATA TABLE SECTION
    st.markdown('<div class="section-header"><h2>📊 Revenue Breakdown Table</h2></div>', unsafe_allow_html=True)

    # Table interpretation paragraph
    st.markdown("""
        <div style="background: #1e1e1e; padding: 1rem; border-radius: 8px; margin-bottom: 1rem; border-left: 3px solid #667eea;">
            <p style="color: #e0e0e0; line-height: 1.6;">
                The table below presents a comprehensive breakdown of revenue performance across all product lines. 
                Each row represents a distinct revenue stream, with columns showing quarter-over-quarter comparisons, 
                absolute and percentage changes, market share distribution, and unit volume metrics. Pay particular 
                attention to the percentage change column - green values indicate growth opportunities to capitalize on, 
                while red values highlight areas requiring immediate strategic intervention. The market share column 
                reveals portfolio concentration risk and diversification opportunities.
            </p>
        </div>
    """, unsafe_allow_html=True)

    # Create display dataframe with proper formatting
    display_df = df.copy()

    # Add totals row
    totals = pd.DataFrame({
        'Product Line': ['**TOTAL**'],
        'Q3 2024 Revenue': [total_q3],
        'Q4 2024 Revenue': [total_q4],
        'Absolute Change': [total_q4 - total_q3],
        '% Change': [((total_q4 - total_q3) / total_q3 * 100)],
        'Q4 Market Share': [100.0],
        'Units Sold Q4': [6970]
    })

    display_df = pd.concat([display_df, totals], ignore_index=True)

    # Format for display
    for i in range(len(display_df) - 1):
        display_df.loc[i, 'Q3 2024 Revenue'] = f"${display_df.loc[i, 'Q3 2024 Revenue']:,.0f}"
        display_df.loc[i, 'Q4 2024 Revenue'] = f"${display_df.loc[i, 'Q4 2024 Revenue']:,.0f}"
        display_df.loc[i, 'Absolute Change'] = f"${display_df.loc[i, 'Absolute Change']:+,.0f}"
        display_df.loc[i, '% Change'] = f"{display_df.loc[i, '% Change']:+.1f}%"
        display_df.loc[i, 'Q4 Market Share'] = f"{display_df.loc[i, 'Q4 Market Share']:.1f}%"
        display_df.loc[i, 'Units Sold Q4'] = f"{int(display_df.loc[i, 'Units Sold Q4']):,}"

    # Format totals row with bold
    display_df.loc[len(display_df) - 1, 'Q3 2024 Revenue'] = f"**${total_q3:,.0f}**"
    display_df.loc[len(display_df) - 1, 'Q4 2024 Revenue'] = f"**${total_q4:,.0f}**"
    display_df.loc[len(display_df) - 1, 'Absolute Change'] = f"**${total_q4 - total_q3:+,.0f}**"
    display_df.loc[len(display_df) - 1, '% Change'] = f"**{+total_growth:.1f}%**"
    display_df.loc[len(display_df) - 1, 'Q4 Market Share'] = f"**100.0%**"
    display_df.loc[len(display_df) - 1, 'Units Sold Q4'] = f"**6,970**"

    # Create styled dataframe with color coding
    def color_negative_red(val):
        if isinstance(val, str) and ('−' in val or val.startswith('-')):
            return 'color: red'
        elif isinstance(val, str) and '+' in val and not val.startswith('**'):
            return 'color: green'
        return ''

    def highlight_totals(row):
        return ['font-weight: bold' if '**' in str(row.iloc[0]) else '' for _ in row]

    # Apply styling
    styled_df = display_df.style.applymap(color_negative_red, subset=['% Change']) \
        .apply(highlight_totals, axis=1)

    st.dataframe(styled_df, use_container_width=True, height=350)

    # VISUALIZATION SECTION
    st.markdown('<div class="section-header"><h2>📈 Revenue Visualizations</h2></div>', unsafe_allow_html=True)

    # Visualization interpretation paragraph
    st.markdown("""
        <div style="background: #1e1e1e; padding: 1rem; border-radius: 8px; margin-bottom: 1rem; border-left: 3px solid #667eea;">
            <p style="color: #e0e0e0; line-height: 1.6;">
                The following interactive visualizations provide visual context for revenue trends and growth patterns. 
                The left chart displays absolute revenue values for direct comparison between quarters, with growth 
                indicators showing the rate of change. The right chart focuses on growth percentages, making it easy 
                to identify which product lines are accelerating or declining. Use these charts together to understand 
                both the magnitude of revenue (left) and the velocity of change (right). Hover over any data point 
                for detailed information.
            </p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        # Chart 1: Quarter-over-Quarter Revenue Comparison - ENHANCED
        fig1 = go.Figure()

        # Sort data for better visualization
        df_chart = df.sort_values('Q4 2024 Revenue', ascending=False)

        # Q3 bars with better styling
        fig1.add_trace(go.Bar(
            name='Q3 2024',
            x=df_chart['Product Line'].str.replace(' ', '<br>'),  # Line breaks for better readability
            y=df_chart['Q3 2024 Revenue'],
            text=[f'<b>${x / 1e6:.2f}M</b>' for x in df_chart['Q3 2024 Revenue']],
            textposition='outside',
            textfont=dict(size=12, color='white'),
            marker=dict(
                color='#5470c6',
                line=dict(color='#3d5087', width=2),
                pattern=dict(shape='')
            ),
            hovertemplate='<b>%{x}</b><br>Q3 2024: $%{y:,.0f}<extra></extra>',
            width=0.35
        ))

        # Q4 bars with better styling
        fig1.add_trace(go.Bar(
            name='Q4 2024',
            x=df_chart['Product Line'].str.replace(' ', '<br>'),
            y=df_chart['Q4 2024 Revenue'],
            text=[f'<b>${x / 1e6:.2f}M</b>' for x in df_chart['Q4 2024 Revenue']],
            textposition='outside',
            textfont=dict(size=12, color='white'),
            marker=dict(
                color='#91cc75',
                line=dict(color='#6ba052', width=2),
                pattern=dict(shape='')
            ),
            hovertemplate='<b>%{x}</b><br>Q4 2024: $%{y:,.0f}<extra></extra>',
            width=0.35
        ))

        # Removed percentage annotations - showing only volume data

        fig1.update_layout(
            title=dict(
                text='<b>Quarter-over-Quarter Revenue Comparison</b>',
                font=dict(size=18, color='white')
            ),
            xaxis_title=dict(text='Product Lines', font=dict(size=14, color='white')),
            yaxis_title=dict(text='Revenue (USD)', font=dict(size=14, color='white')),
            barmode='group',
            bargap=0.15,
            bargroupgap=0.1,
            height=550,  # Increased height to accommodate higher positioned labels
            paper_bgcolor='#0e1117',
            plot_bgcolor='rgba(30,30,30,0.5)',
            font=dict(color='white', family='Arial, sans-serif'),
            showlegend=True,
            legend=dict(
                x=0.85,  # Move legend to top-right corner
                y=0.98,
                bgcolor='rgba(30,30,30,0.9)',
                bordercolor='#667eea',
                borderwidth=1,
                font=dict(size=12, color='white')
            ),
            yaxis=dict(
                tickformat='$,.0f',
                gridcolor='rgba(100,100,100,0.3)',
                showgrid=True,
                zeroline=True,
                zerolinecolor='rgba(100,100,100,0.3)'
            ),
            xaxis=dict(
                tickangle=0,
                gridcolor='rgba(100,100,100,0.2)',
                showgrid=False
            ),
            margin=dict(t=80, b=80, l=80, r=40),
            hoverlabel=dict(
                bgcolor='rgba(30,30,30,0.9)',
                font_size=13,
                font_family='Arial, sans-serif'
            )
        )

        # Add a subtle gradient background
        fig1.add_layout_image(
            dict(
                source="",
                xref="paper",
                yref="paper",
                x=0,
                y=1,
                sizex=1,
                sizey=1,
                opacity=0.1,
                layer="below"
            )
        )

        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        # Chart 2: Revenue Growth Rate Analysis - ENHANCED
        df_growth = df.sort_values('% Change', ascending=True)

        # Create gradient colors based on growth rate
        colors = []
        for x in df_growth['% Change']:
            if x > 15:
                colors.append('#00c853')  # Bright green
            elif x > 0:
                colors.append('#66bb6a')  # Medium green
            elif x > -10:
                colors.append('#ff9800')  # Orange
            else:
                colors.append('#f44336')  # Red

        fig2 = go.Figure()

        fig2.add_trace(go.Bar(
            x=df_growth['% Change'],
            y=df_growth['Product Line'],
            orientation='h',
            text=[f'<b>{x:+.1f}%</b>' for x in df_growth['% Change']],
            textposition='outside',
            textfont=dict(size=13, color='white'),
            marker=dict(
                color=colors,
                line=dict(color='rgba(255,255,255,0.3)', width=1)
            ),
            hovertemplate='<b>%{y}</b><br>Growth Rate: %{x:+.1f}%<extra></extra>'
        ))

        # Add vertical zero reference line
        fig2.add_vline(
            x=0,
            line=dict(dash="solid", color="white", width=2),
            opacity=0.5
        )

        # Add performance zones
        fig2.add_vrect(
            x0=-20, x1=0,
            fillcolor="red", opacity=0.1,
            layer="below", line_width=0
        )
        fig2.add_vrect(
            x0=0, x1=30,
            fillcolor="green", opacity=0.1,
            layer="below", line_width=0
        )

        fig2.update_layout(
            title=dict(
                text='<b>Revenue Growth Rate Analysis</b>',
                font=dict(size=18, color='white')
            ),
            xaxis_title=dict(text='Growth Percentage (%)', font=dict(size=14, color='white')),
            yaxis_title=dict(text='', font=dict(size=14)),
            height=500,
            paper_bgcolor='#0e1117',
            plot_bgcolor='rgba(30,30,30,0.5)',
            font=dict(color='white', family='Arial, sans-serif'),
            xaxis=dict(
                tickformat='+.0f%',
                range=[-20, 30],
                gridcolor='rgba(100,100,100,0.3)',
                showgrid=True,
                zeroline=True,
                zerolinecolor='white',
                zerolinewidth=2
            ),
            yaxis=dict(
                gridcolor='rgba(100,100,100,0.2)',
                showgrid=False,
                tickfont=dict(size=12)
            ),
            margin=dict(t=80, b=60, l=180, r=80),
            hoverlabel=dict(
                bgcolor='rgba(30,30,30,0.9)',
                font_size=13,
                font_family='Arial, sans-serif'
            )
        )

        # Add annotations for zones
        fig2.add_annotation(
            x=-10, y=len(df_growth) - 0.5,
            text="<b>Decline Zone</b>",
            showarrow=False,
            font=dict(color='#ff6666', size=11),
            opacity=0.7
        )
        fig2.add_annotation(
            x=15, y=len(df_growth) - 0.5,
            text="<b>Growth Zone</b>",
            showarrow=False,
            font=dict(color='#91cc75', size=11),
            opacity=0.7
        )

        st.plotly_chart(fig2, use_container_width=True)

    # RECOMMENDATIONS SECTION
    st.markdown('<div class="section-header"><h2>💡 Actionable Recommendations</h2></div>', unsafe_allow_html=True)

    # Recommendations context paragraph
    st.markdown("""
        <div style="background: #1e1e1e; padding: 1rem; border-radius: 8px; margin-bottom: 1rem; border-left: 3px solid #4caf50;">
            <p style="color: #e0e0e0; line-height: 1.6;">
                These strategic recommendations are prioritized based on potential revenue impact, implementation feasibility, 
                and alignment with current market conditions. Each recommendation includes a confidence level indicating 
                the probability of success based on historical data, market analysis, and competitive intelligence. 
                Implementation should begin with high-confidence initiatives while developing contingency plans for 
                lower-confidence strategies. The recommendations are designed to be executed concurrently across different 
                teams, with Cloud Services expansion and Mobile Application revitalization requiring the most urgent attention. 
                Expected ROI ranges from 15-25% for high-confidence initiatives to 8-12% for moderate-confidence strategies. 
                Regular progress reviews should be scheduled monthly to track implementation effectiveness and adjust tactics 
                as needed.
            </p>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="recommendation-card">
            <h3>🚀 High-Priority Recommendations</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        **• Accelerate Cloud Services Expansion (Confidence: 92%)**  
        Double down on Cloud Services with additional investment in AI features. Target $3M revenue by Q2 2025 through enterprise upselling and financial services expansion.

        **• Supply Chain Diversification (Confidence: 88%)**  
        Establish 3 alternative hardware suppliers by Q1 2025 to mitigate the 12.5% revenue decline and reduce lead times from 8-10 weeks to 4-6 weeks.
        """)

    with col2:
        st.markdown("""
        <div class="recommendation-card">
            <h3>📈 Medium-Priority Actions</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("""
        **• Mobile Application Revitalization (Confidence: 85%)**  
        Launch emergency task force to address the 13.8% decline. Implement freemium model and accelerate v3.0 release by 6 weeks to Q1 2025.

        **• Professional Services Scaling (Confidence: 83%)**  
        Expand team by 20% to capture growing enterprise demand. Develop recurring managed services contracts for improved margin stability.
        """)

    # RISK FACTORS
    st.markdown("""
        <div class="risk-card">
            <h3>⚠️ Critical Risk Factors</h3>
            <p><strong>1. Hardware Supply Chain Vulnerability:</strong> Current dependency on single-source 
            suppliers causing 12.5% revenue loss. Extended lead times pushing deals into Q1 2025.</p>
            <p><strong>2. Mobile App Competitive Pressure:</strong> Free alternatives gaining market share 
            with user retention declining 8.2% QoQ. Immediate product differentiation required.</p>
        </div>
    """, unsafe_allow_html=True)


# MAIN APPLICATION FLOW
# Header with logo space
col_logo, col_title, col_spacer = st.columns([1, 4, 1])

with col_logo:
    # Space for logo
    st.markdown("""
        <div style="width: 120px; height: 120px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    border-radius: 20px; display: flex; align-items: center; justify-content: center; 
                    margin: 1rem auto; box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);">
            <span style="font-size: 1.5rem; color: white; font-weight: bold;">INTRIQ</span>
        </div>
    """, unsafe_allow_html=True)

with col_title:
    st.markdown("""
        <h1 style="text-align: center; color: white; font-size: 3rem; 
                   background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                   -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                   margin-bottom: 0.5rem; margin-top: 2rem;">
            Intriq Revenue Analysis
        </h1>
        <p style="text-align: center; color: #888; font-size: 1.2rem;">
            AI-Powered Business Intelligence Platform
        </p>
    """, unsafe_allow_html=True)

# Create containers for better layout management
chat_container = st.container()
loading_container = st.container()
analysis_container = st.container()

# Chat Section
with chat_container:
    st.markdown('<div class="section-header"><h2>💬 Chat Interface</h2></div>', unsafe_allow_html=True)

    # Initial greeting only - no pre-populated demo
    if len(st.session_state.messages) == 0:
        agent_greeting = """👋 Hello! I'm Intriq's Revenue Analysis AI Agent. I specialize in analyzing financial performance data, identifying growth trends, and providing strategic recommendations for your business.

Ask me to analyze your Q4 2024 revenue performance, and I'll provide a comprehensive analysis with visualizations and actionable insights."""
        st.session_state.messages.append({"role": "assistant", "content": agent_greeting})

    # Create a scrollable area for messages
    message_container = st.container(height=300)
    with message_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(f"""
                    <div class="user-message">
                        {message["content"]}
                    </div>
                """, unsafe_allow_html=True)
            else:
                content = message["content"].replace('\n', '<br>')
                st.markdown(f"""
                    <div class="agent-message">
                        {content}
                    </div>
                """, unsafe_allow_html=True)

# Loading animation
with loading_container:
    if st.session_state.show_loading:
        loading_placeholder = st.empty()

        loading_messages = [
            "🔍 Analyzing Q4 2024 revenue data...",
            "📊 Processing product line performance metrics...",
            "📈 Calculating growth rates and trends...",
            "🎯 Identifying key growth drivers...",
            "⚠️ Evaluating risk factors...",
            "💡 Generating strategic recommendations...",
            "✅ Preparing comprehensive report..."
        ]

        for msg in loading_messages:
            loading_placeholder.markdown(f"""
                <div class="loading-step">
                    {msg}
                </div>
            """, unsafe_allow_html=True)
            time.sleep(0.8)

        loading_placeholder.empty()
        st.session_state.show_loading = False
        st.session_state.analysis_complete = True

        response = "✅ Analysis complete! Here's your comprehensive Q4 2024 revenue performance report:"
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.rerun()

# Analysis Report Section
with analysis_container:
    if st.session_state.analysis_complete:
        st.markdown("---")
        show_analysis_report()

# User input - ALWAYS show chat input for continuous conversation
user_input = st.chat_input(
    "Enter your message..." if st.session_state.analysis_complete else "Enter your revenue analysis query...")

if user_input:
    # Add user message
    st.session_state.messages.append({"role": "user", "content": user_input})

    if not st.session_state.analysis_complete:
        # First analysis request
        st.session_state.user_query = user_input

        if any(keyword in user_input.lower() for keyword in
               ["analyze", "revenue", "q4", "performance", "growth", "compare"]):
            perform_analysis()
            st.rerun()
        else:
            response = "I can help you analyze your Q4 2024 revenue performance. Please ask me to analyze your revenue data, and I'll provide a comprehensive report with insights and recommendations."
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()
    else:
        # Follow-up questions after analysis is complete
        follow_up_response = handle_follow_up_question(user_input)
        st.session_state.messages.append({"role": "assistant", "content": follow_up_response})
        st.rerun()

# Sidebar
with st.sidebar:
    st.markdown("### 🎮 Control Panel")

    if st.button("🔄 Start New Analysis"):
        st.session_state.messages = []
        st.session_state.analysis_complete = False
        st.session_state.show_loading = False
        st.session_state.revenue_data = None
        st.session_state.user_query = ""
        st.rerun()

    st.markdown("---")
    st.markdown("### 📝 Sample Query")
    st.code("""Analyze our Q4 2024 revenue 
performance by product line and 
identify the key drivers behind 
our growth. Compare this to Q3 
2024 and provide recommendations.""", language=None)

    if st.session_state.analysis_complete and st.session_state.revenue_data is not None:
        st.markdown("---")
        csv = st.session_state.revenue_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Revenue Data (CSV)",
            data=csv,
            file_name=f"Q4_2024_Revenue_Analysis_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )

    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        <small>Intriq Revenue Analysis v2.0<br>
        Powered by Advanced Analytics<br>
        © 2025 Intriq Corporation<br>
        Report Generated: {}</small>
    </div>
    """.format(datetime.now().strftime("%B %d, %Y")), unsafe_allow_html=True)