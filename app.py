import streamlit as st
import pandas as pd
import plotly.express as px
from model import ExpenseModel
import os
import database as db

# Initialize DB on startup
db.init_db()

# Check authentication
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="AI Expense Advisor",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS FOR MODERN UI ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #F3F4F6;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        text-align: center;
        border-left: 5px solid #3B82F6;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: bold;
        color: #10B981;
    }
    .metric-label {
        font-size: 1rem;
        color: #4B5563;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

if not st.session_state.authenticated:
    st.markdown('<div class="main-header" style="text-align: center;">Welcome to AI Expense Advisor</div>', unsafe_allow_html=True)
    
    # Create a centered login form
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab1, tab2 = st.tabs(["Log In", "Sign Up"])
        
        with tab1:
            st.subheader("Log in to your account")
            login_username = st.text_input("Username", key="login_user")
            login_password = st.text_input("Password", type="password", key="login_pass")
            if st.button("Log In", use_container_width=True):
                if db.verify_user(login_username, login_password):
                    st.session_state.authenticated = True
                    st.session_state.username = login_username
                    st.rerun()
                else:
                    st.error("Invalid username or password")
                    
        with tab2:
            st.subheader("Create a new account")
            signup_username = st.text_input("Username", key="signup_user")
            signup_password = st.text_input("Password", type="password", key="signup_pass")
            signup_confirm = st.text_input("Confirm Password", type="password", key="signup_conf")
            if st.button("Sign Up", use_container_width=True):
                if not signup_username:
                    st.error("Please provide a username.")
                elif signup_password != signup_confirm:
                    st.error("Passwords do not match!")
                elif len(signup_password) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    if db.create_user(signup_username, signup_password):
                        st.success("Account created successfully! You can now log in.")
                    else:
                        st.error("Username already exists. Please choose a different one.")
    
    # Stop execution of the rest of the app if not authenticated
    st.stop()



# --- CATEGORY EMOJIS ---
CATEGORY_EMOJIS = {
    "Food": "🍔",
    "Travel": "✈️",
    "Shopping": "🛍️",
    "Bills": "🧾",
    "Others": "📦"
}

# --- INITIALIZATION ---
# Cache the model so we don't retrain it on every UI interaction
@st.cache_resource
def load_model():
    model = ExpenseModel()
    # Let's train the model once at startup if sample data exists
    data_path = os.path.join(os.path.dirname(__file__), 'sample_data.csv')
    if os.path.exists(data_path):
        sample_df = pd.read_csv(data_path)
        model.train(sample_df)
    return model

model = load_model()

# --- SIDEBAR ---
with st.sidebar:
    st.write(f"👤 Logged in as **{st.session_state.username}**")
    if st.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.rerun()
    st.markdown("---")

    st.title("💸 Control Panel")
    
    st.subheader("Global Settings")
    currency = st.selectbox("Select Currency", ["$ (Dollar)", "£ (Pound)", "₹ (Rupee)", "₽ (Ruble)"])
    currency_sym = currency[0]
    
    st.subheader("1. Data Upload")
    uploaded_file = st.file_uploader("Upload Bank Transactions (CSV)", type=["csv"], help="Format: Date, Description, Amount")
    
    # Load sample if not uploaded
    if uploaded_file is None:
        st.info("No file uploaded. Using sample data.")
        data_path = os.path.join(os.path.dirname(__file__), 'sample_data.csv')
        if os.path.exists(data_path):
            df = pd.read_csv(data_path)
            # Ensure Date is datetime type
            df['Date'] = pd.to_datetime(df['Date'])
        else:
            st.error("Sample data not found. Please upload a file.")
            st.stop()
    else:
        df = pd.read_csv(uploaded_file)
        # Ensure Date is datetime type
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
        else:
            st.error("CSV must contain a 'Date' column.")
            st.stop()

    st.subheader(f"2. Set Budgets ({currency_sym})")
    budgets = {
        "Food": st.number_input(f"🍔 Food Budget ({currency_sym})", value=300),
        "Travel": st.number_input(f"✈️ Travel Budget ({currency_sym})", value=200),
        "Shopping": st.number_input(f"🛍️ Shopping Budget ({currency_sym})", value=400),
        "Bills": st.number_input(f"🧾 Bills Budget ({currency_sym})", value=500),
        "Others": st.number_input(f"📦 Others Budget ({currency_sym})", value=200)
    }

# --- MAIN APP LAYOUT ---
st.markdown('<div class="main-header">AI-Powered Expense Categorization & Advisor</div>', unsafe_allow_html=True)

# 1. AI Categorization Pipeline
# Use session state to avoid re-predicting on every UI update, which would overwrite manual edits!
file_id = uploaded_file.file_id if uploaded_file else "sample_data"

if 'current_file_id' not in st.session_state or st.session_state.current_file_id != file_id:
    st.session_state.current_file_id = file_id
    if 'Category' not in df.columns:
        with st.spinner("Our AI is categorizing your transactions... 🤖"):
            df['Category'] = model.predict(df['Description'].tolist())
            st.toast("Transactions successfully categorized!")
    st.session_state.processed_df = df.copy()

# Add a section to preview and manually override AI categories
st.subheader("📋 Verify & Edit Categorized Transactions")
st.info("The AI did its best, but you can manually fix any incorrect categories below! The dashboard will update instantly.")

allowed_categories = ["Food", "Travel", "Shopping", "Bills", "Others"]

edited_df = st.data_editor(
    st.session_state.processed_df,
    column_config={
        "Category": st.column_config.SelectboxColumn(
            "Category",
            help="Select the right category for this expense",
            options=allowed_categories,
            required=True
        )
    },
    use_container_width=True,
    hide_index=True,
    key=f"data_editor_{file_id}"
)

# Save manual edits to session state for persistence
st.session_state.processed_df = edited_df

# Working DataFrame for all metrics and visualizations
working_df = st.session_state.processed_df.copy()

# Display data mapping emojis for better UI visualisations
working_df['Category_Emoji'] = working_df['Category'].map(lambda c: CATEGORY_EMOJIS.get(c, "❓") + " " + c)

# Metrics Summary
total_spent = working_df['Amount'].sum()
top_category = working_df.groupby('Category')['Amount'].sum().idxmax() if not working_df.empty else "N/A"
total_txns = len(working_df)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Total Spent</div>
        <div class="metric-value">{currency_sym}{total_spent:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Top Category</div>
        <div class="metric-value" style="color:#EF4444;">{CATEGORY_EMOJIS.get(top_category, '')} {top_category}</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">Transactions</div>
        <div class="metric-value" style="color:#3B82F6;">{total_txns}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Visualizations
st.subheader("📊 Spending Breakdown")
viz_col1, viz_col2 = st.columns(2)

# Group by category for pie chart
category_data = working_df.groupby('Category', as_index=False)['Amount'].sum()

with viz_col1:
    # Pie chart of category-wise expenses
    if not category_data.empty:
        fig_pie = px.pie(category_data, values='Amount', names='Category',
                         title="Category-wise Expenses", hole=0.4,
                         color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.write("No data for pie chart.")

with viz_col2:
    # Monthly spending by extracting Month-Year
    if 'Date' in working_df.columns and not working_df.empty:
        working_df['MonthYear'] = working_df['Date'].dt.to_period('M').astype(str)
        monthly_data = working_df.groupby('MonthYear', as_index=False)['Amount'].sum()
        monthly_data = monthly_data.sort_values(by='MonthYear')
        
        # Bar chart for monthly trend
        fig_bar = px.bar(monthly_data, x='MonthYear', y='Amount',
                         title="Monthly Spending Trend", text_auto='.2s',
                         color='MonthYear', color_discrete_sequence=px.colors.qualitative.Set2)
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.write("No data for bar chart.")

# Generate AI Insights and Budget Alerts
st.markdown("---")
st.subheader("🤖 AI Insights & Recommendations")

# Compute budget variances
insights = []
budget_warnings = []

for idx, row in category_data.iterrows():
    cat = row['Category']
    spent = row['Amount']
    budget = budgets.get(cat, 0)
    
    if spent > budget:
        # User overspent in this category
        over_amount = spent - budget
        over_pct = (over_amount / budget) * 100 if budget > 0 else 100
        budget_warnings.append(f"🚨 **{cat}**: You exceeded your budget by {currency_sym}{over_amount:,.2f} ({over_pct:.1f}%).")
        insights.append(f"💡 Recommendation: Try to reduce your {cat.lower()} spending by at least {over_pct:.0f}% next month to stay within your limits.")
    elif spent > (budget * 0.9):
        # User is close to overspending
        budget_warnings.append(f"⚠️ **{cat}**: You are approaching your budget! Spent: {currency_sym}{spent:,.2f} out of {currency_sym}{budget:,.2f}.")

# Display alerts and insights
if budget_warnings:
    st.error("### Budget Alerts\n" + "\n\n".join(budget_warnings))
else:
    st.success("🎉 You are within budget for all categories! Outstanding job!")

if insights:
    st.info("### Tailored Advice\n" + "\n\n".join(set(insights)))
else:
    st.info("### Tailored Advice\n💡 Keep up the good work adhering to your budget plans!")
