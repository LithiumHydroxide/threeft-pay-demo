import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import numpy as np

# Page configuration
st.set_page_config(
    page_title="ThreeftPay - Vendor Dashboard",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #1f77b4;
    }
    .loan-approval {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #28a745;
    }
</style>
""", unsafe_allow_html=True)

class ThreeftPayDemo:
    def __init__(self):
        self.transaction_data = self.generate_sample_data()
        self.loan_products = [
            {"name": "Quick Capital", "amount": "KSh 5,000-50,000", "term": "1-3 months", "rate": "5%"},
            {"name": "Growth Loan", "amount": "KSh 50,000-500,000", "term": "6-12 months", "rate": "7%"},
            {"name": "Expansion Plus", "amount": "KSh 500,000-2M", "term": "12-24 months", "rate": "9%"}
        ]
    
    def generate_sample_data(self):
        """Generate sample transaction data"""
        dates = pd.date_range(start='2024-01-01', end=datetime.now(), freq='D')
        payment_methods = ['M-Pesa', 'Card', 'Mobile Wallet']
        categories = ['Retail', 'Food & Beverage', 'Services', 'Healthcare']
        
        data = []
        for date in dates:
            for _ in range(random.randint(5, 20)):
                amount = random.randint(100, 50000)
                fee = amount * 0.02
                data.append({
                    'date': date,
                    'transaction_id': f"TXN{random.randint(10000, 99999)}",
                    'customer_id': f"CUST{random.randint(1000, 9999)}",
                    'amount': amount,
                    'fee': fee,
                    'net_amount': amount - fee,
                    'payment_method': random.choice(payment_methods),
                    'category': random.choice(categories),
                    'status': 'Completed'
                })
        
        return pd.DataFrame(data)
    
    def display_header(self):
        """Display the application header"""
        st.markdown('<h1 class="main-header">💰 ThreeftPay Vendor Dashboard</h1>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.subheader("Welcome, Jane's Supermarket 👋")
            st.write("Manage your payments, track sales, and access financial services")
        
        with col2:
            st.metric("Today's Sales", "KSh 12,450")
        
        with col3:
            st.metric("Pending Balance", "KSh 8,920")
    
    def display_key_metrics(self):
        """Display key performance metrics"""
        st.subheader("📊 Business Overview")
        
        col1, col2, col3, col4 = st.columns(4)
        
        total_sales = self.transaction_data['amount'].sum()
        avg_daily = self.transaction_data.groupby(self.transaction_data['date'].dt.date)['amount'].sum().mean()
        successful_txns = len(self.transaction_data)
        mpesa_percentage = len(self.transaction_data[self.transaction_data['payment_method'] == 'M-Pesa']) / len(self.transaction_data) * 100
        
        with col1:
            st.metric("Total Sales", f"KSh {total_sales:,.0f}")
        
        with col2:
            st.metric("Avg Daily Sales", f"KSh {avg_daily:,.0f}")
        
        with col3:
            st.metric("Transactions", f"{successful_txns:,}")
        
        with col4:
            st.metric("M-Pesa Usage", f"{mpesa_percentage:.1f}%")
    
    def display_sales_charts(self):
        """Display sales visualization charts"""
        st.subheader("📈 Sales Analytics")
        
        # Daily sales trend
        daily_sales = self.transaction_data.groupby(self.transaction_data['date'].dt.date)['amount'].sum().reset_index()
        daily_sales.columns = ['date', 'total_sales']
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.line(daily_sales, x='date', y='total_sales', 
                         title='Daily Sales Trend',
                         labels={'total_sales': 'Sales (KSh)', 'date': 'Date'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Payment method distribution
            payment_dist = self.transaction_data['payment_method'].value_counts()
            fig = px.pie(payment_dist, values=payment_dist.values, names=payment_dist.index,
                        title='Payment Method Distribution')
            st.plotly_chart(fig, use_container_width=True)
        
        # Category performance
        col3, col4 = st.columns(2)
        
        with col3:
            category_sales = self.transaction_data.groupby('category')['amount'].sum().sort_values(ascending=False)
            fig = px.bar(category_sales, x=category_sales.index, y=category_sales.values,
                        title='Sales by Category',
                        labels={'y': 'Total Sales (KSh)', 'x': 'Category'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            # Weekly pattern
            self.transaction_data['day_of_week'] = self.transaction_data['date'].dt.day_name()
            weekly_pattern = self.transaction_data.groupby('day_of_week')['amount'].mean().reindex([
                'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'
            ])
            fig = px.line(weekly_pattern, x=weekly_pattern.index, y=weekly_pattern.values,
                         title='Average Sales by Day of Week',
                         labels={'y': 'Average Sales (KSh)', 'x': 'Day'})
            st.plotly_chart(fig, use_container_width=True)
    
    def display_recent_transactions(self):
        """Display recent transactions table"""
        st.subheader("💳 Recent Transactions")
        
        recent_txns = self.transaction_data.sort_values('date', ascending=False).head(10)
        recent_txns_display = recent_txns[['date', 'transaction_id', 'amount', 'payment_method', 'category', 'status']].copy()
        recent_txns_display['date'] = recent_txns_display['date'].dt.strftime('%Y-%m-%d %H:%M')
        recent_txns_display['amount'] = recent_txns_display['amount'].apply(lambda x: f"KSh {x:,.0f}")
        
        st.dataframe(recent_txns_display, use_container_width=True)
    
    def display_loan_section(self):
        """Display microloan application section"""
        st.subheader("🚀 Access Microloans")
        
        st.markdown("""
        <div class="loan-approval">
            <h4>🎯 Pre-Qualified Loan Offers</h4>
            <p>Based on your transaction history, you're eligible for instant loan approval!</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("### Available Loan Products")
        
        for i, product in enumerate(self.loan_products, 1):
            with st.expander(f"{product['name']}"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Amount:** {product['amount']}")
                with col2:
                    st.write(f"**Term:** {product['term']}")
                with col3:
                    st.write(f"**Interest Rate:** {product['rate']}")
                
                if st.button(f"Apply for {product['name']}", key=f"apply_{i}"):
                    st.success(f"✅ Application submitted for {product['name']}! You'll receive funds within 24 hours.")
        
        # Loan calculator
        st.write("### Loan Calculator")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            loan_amount = st.number_input("Loan Amount (KSh)", min_value=5000, max_value=2000000, value=50000, step=5000)
        
        with col2:
            loan_term = st.selectbox("Loan Term", ["1 month", "3 months", "6 months", "12 months"])
        
        with col3:
            interest_rate = st.slider("Interest Rate (%)", min_value=1.0, max_value=15.0, value=7.0, step=0.5)
        
        # Calculate loan details
        if loan_term == "1 month":
            months = 1
        elif loan_term == "3 months":
            months = 3
        elif loan_term == "6 months":
            months = 6
        else:
            months = 12
        
        monthly_interest = interest_rate / 100 / 12
        monthly_payment = loan_amount * monthly_interest * (1 + monthly_interest) ** months / ((1 + monthly_interest) ** months - 1)
        total_repayment = monthly_payment * months
        
        col4, col5, col6 = st.columns(3)
        with col4:
            st.metric("Monthly Payment", f"KSh {monthly_payment:,.0f}")
        with col5:
            st.metric("Total Repayment", f"KSh {total_repayment:,.0f}")
        with col6:
            st.metric("Total Interest", f"KSh {total_repayment - loan_amount:,.0f}")
    
    def display_cash_flow(self):
        """Display cash flow analysis"""
        st.subheader("💵 Cash Flow Analysis")
        
        # Monthly cash flow
        monthly_data = self.transaction_data.copy()
        monthly_data['month'] = monthly_data['date'].dt.to_period('M')
        monthly_cashflow = monthly_data.groupby('month').agg({
            'amount': 'sum',
            'fee': 'sum',
            'net_amount': 'sum'
        }).reset_index()
        monthly_cashflow['month'] = monthly_cashflow['month'].astype(str)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(name='Gross Sales', x=monthly_cashflow['month'], y=monthly_cashflow['amount']))
        fig.add_trace(go.Bar(name='Fees', x=monthly_cashflow['month'], y=monthly_cashflow['fee']))
        fig.add_trace(go.Bar(name='Net Amount', x=monthly_cashflow['month'], y=monthly_cashflow['net_amount']))
        
        fig.update_layout(barmode='group', title='Monthly Cash Flow Breakdown')
        st.plotly_chart(fig, use_container_width=True)
    
    def display_banking_partners(self):
        """Display partner banks section"""
        st.subheader("🏦 Partner Financial Institutions")
        
        partners = [
            {"name": "Equity Bank", "services": "Business Loans, Savings Accounts", "rating": "★★★★★"},
            {"name": "KCB Bank", "services": "Asset Financing, Overdrafts", "rating": "★★★★☆"},
            {"name": "Co-operative Bank", "services": "Agribusiness Loans, Insurance", "rating": "★★★★☆"},
            {"name": "Absa Bank", "services": "Digital Banking, Investment Products", "rating": "★★★★★"}
        ]
        
        for partner in partners:
            with st.expander(f"{partner['name']} - {partner['rating']}"):
                st.write(f"**Services:** {partner['services']}")
                st.progress(0.8)
                st.write("**Compatibility Score:** 85% match with your business profile")
                
                if st.button(f"Connect with {partner['name']}", key=f"connect_{partner['name']}"):
                    st.success(f"Connection request sent to {partner['name']}! They will review your business profile.")

    def run(self):
        """Run the main application"""
        self.display_header()
        
        # Sidebar
        with st.sidebar:
            st.image("https://via.placeholder.com/150x50/1f77b4/ffffff?text=ThreeftPay", use_column_width=True)
            st.title("Navigation")
            
            menu = st.radio("Go to", [
                "Dashboard",
                "Transactions",
                "Cash Flow",
                "Microloans",
                "Banking Partners",
                "Settings"
            ])
            
            st.markdown("---")
            st.subheader("Quick Actions")
            if st.button("💳 Receive Payment"):
                st.info("Share your payment link: https://threeftpay.com/janes-supermarket")
            
            if st.button("📊 Download Report"):
                st.success("Sales report downloaded successfully!")
            
            if st.button("🆘 Support"):
                st.info("Contact support: support@threeftpay.com")
        
        # Main content based on menu selection
        if menu == "Dashboard":
            self.display_key_metrics()
            self.display_sales_charts()
            self.display_recent_transactions()
        
        elif menu == "Transactions":
            self.display_recent_transactions()
            
            # Transaction filters
            st.subheader("Filter Transactions")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                date_filter = st.date_input("Select Date", [])
            
            with col2:
                method_filter = st.multiselect("Payment Method", ['M-Pesa', 'Card', 'Mobile Wallet'])
            
            with col3:
                amount_range = st.slider("Amount Range (KSh)", 0, 50000, (0, 50000))
            
            if st.button("Apply Filters"):
                st.success("Filters applied!")
        
        elif menu == "Cash Flow":
            self.display_cash_flow()
            self.display_key_metrics()
        
        elif menu == "Microloans":
            self.display_loan_section()
        
        elif menu == "Banking Partners":
            self.display_banking_partners()
        
        elif menu == "Settings":
            st.subheader("Vendor Settings")
            
            with st.form("vendor_profile"):
                col1, col2 = st.columns(2)
                
                with col1:
                    business_name = st.text_input("Business Name", "Jane's Supermarket")
                    business_type = st.selectbox("Business Type", ["Retail", "Food & Beverage", "Services", "Healthcare", "Other"])
                    phone = st.text_input("Phone Number", "+254 712 345 678")
                
                with col2:
                    email = st.text_input("Email", "jane@business.co.ke")
                    location = st.text_input("Location", "Nairobi, Kenya")
                    tax_id = st.text_input("Tax ID", "P0512345678")
                
                if st.form_submit_button("Update Profile"):
                    st.success("Profile updated successfully!")

# Run the application
if __name__ == "__main__":
    app = ThreeftPayDemo()
    app.run()