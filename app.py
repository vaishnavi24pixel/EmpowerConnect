import streamlit as st
import requests
import pandas as pd
import numpy as np
import plotly.express as px
from streamlit_autorefresh import st_autorefresh
from st_aggrid import AgGrid, GridOptionsBuilder, DataReturnMode, GridUpdateMode
# from gtts import gTTS  # Uncomment if using gTTS for audio narration
import os
import datetime
import streamlit.components.v1 as components
from pytrends.request import TrendReq  # For fetching Google Trends data

# SQLAlchemy and authentication imports
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
from werkzeug.security import generate_password_hash, check_password_hash

# -----------------------
# Database Setup (using SQLite for demonstration)
# -----------------------
DATABASE_URL = "sqlite:///empowerconnect.db"  # For production, consider PostgreSQL or another DB.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default="user")  # default role is "user"

Base.metadata.create_all(bind=engine)

def register_user(email: str, password: str, role: str = "user"):
    db = SessionLocal()
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        db.close()
        return False, "User already exists."
    hashed_pw = generate_password_hash(password)
    user = User(email=email, password_hash=hashed_pw, role=role)
    db.add(user)
    db.commit()
    db.close()
    return True, "Registration successful!"

def login_user(email: str, password: str):
    db = SessionLocal()
    user = db.query(User).filter(User.email == email).first()
    db.close()
    if user and check_password_hash(user.password_hash, password):
        return True, user
    else:
        return False, None

# -----------------------
# Utility Functions for Data Feeds
# -----------------------
def fetch_live_msme_data():
    """
    Fetch real live MSME market data feed from a real API endpoint.
    Replace the URL with your actual MSME live data endpoint.
    The function expects keys: Title, Deadline, Description, and Link.
    """
    API_ENDPOINT = "https://api.example.com/msme/opportunities"  # Replace with your actual endpoint
    try:
        response = requests.get(API_ENDPOINT, timeout=10)
        response.raise_for_status()
        data = response.json()
        if "opportunities" in data:
            df = pd.DataFrame(data["opportunities"])
            return df
        else:
            st.warning("Unexpected data structure from MSME API.")
            return pd.DataFrame()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching MSME data: {e}")
        # For development, return sample data:
        sample_data = [
            {"Title": "Local Organic Produce Fair", "Deadline": "2025-05-15", 
             "Description": "Participate in a local organic produce fair focused on sustainable farming practices.", 
             "Link": "https://example.com/organic-fair"},
            {"Title": "Handicraft Exhibition", "Deadline": "2025-06-01", 
             "Description": "Showcase and sell unique handmade crafts at a regional exhibition.", 
             "Link": "https://example.com/handicrafts"},
            {"Title": "Startup Funding Pitch", "Deadline": "2025-04-30", 
             "Description": "Pitch your business idea to local investors at the annual MSME startup funding event.", 
             "Link": "https://example.com/funding-pitch"}
        ]
        return pd.DataFrame(sample_data)

def load_sample_procurement_data():
    sample_data = [
        {"Tender ID": "TND001", "Title": "Supply of Eco-friendly Packaging", "Deadline": "2025-04-15"},
        {"Tender ID": "TND002", "Title": "Logistics Partnership for Rural Distribution", "Deadline": "2025-05-01"},
        {"Tender ID": "TND003", "Title": "Procurement of Organic Raw Materials", "Deadline": "2025-04-30"},
    ]
    return sample_data

# -----------------------
# Custom CSS & Bootstrap with Enhanced Colors & Animations
# -----------------------
def local_css():
    st.markdown("""
        <link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css">
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #f0f4f8, #d9e2ec);
            }
            .main-content {
                padding: 2rem;
                background-color: #ffffff;
                border-radius: 12px;
                margin-bottom: 2rem;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                transition: transform 0.2s ease;
            }
            .main-content:hover {
                transform: scale(1.02);
            }
            .sidebar .sidebar-content {
                background-color: #1d3557;
                color: #f1faee;
                padding: 1rem;
                border-radius: 12px;
                margin-bottom: 1rem;
            }
            .footer {
                text-align: center;
                margin-top: 2rem;
                padding: 1rem;
                font-size: 0.9rem;
                color: #1d3557;
            }
            /* E-commerce Access Page Specific Styles */
            .ecom-access {
                background: linear-gradient(135deg, #ff9a9e, #fad0c4);
                padding: 2rem;
                border-radius: 12px;
                color: #1d3557;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            }
            .ecom-access a {
                color: #e63946;
                font-weight: bold;
                transition: color 0.3s ease;
            }
            .ecom-access a:hover {
                color: #d62828;
            }
            .ecom-access button {
                background-color: #e63946;
                color: white;
                border: none;
                padding: 0.7rem 1.2rem;
                border-radius: 6px;
                transition: background-color 0.3s ease;
            }
            .ecom-access button:hover {
                background-color: #d62828;
            }
            /* Opportunity Cards styling */
            .opportunity-card {
                border: 1px solid #dee2e6;
                border-radius: 12px;
                padding: 1.5rem;
                margin-bottom: 1.5rem;
                background-color: #ffffff;
                transition: box-shadow 0.3s ease, transform 0.3s ease;
            }
            .opportunity-card:hover {
                box-shadow: 0 6px 12px rgba(0,0,0,0.15);
                transform: translateY(-2px);
            }
            /* Social Media Integration Styles */
            .social-share-buttons a {
                margin: 0 0.5rem;
                text-decoration: none;
                font-size: 1.2rem;
                color: #1d3557;
                transition: color 0.3s ease;
            }
            .social-share-buttons a:hover {
                color: #e63946;
            }
            .social-feed {
                border: 1px solid #dee2e6;
                border-radius: 12px;
                overflow: hidden;
                margin-top: 1rem;
            }
        </style>
    """, unsafe_allow_html=True)

# -----------------------
# App Pages (Business Modules)
# -----------------------
def home():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Welcome to EmpowerConnect")
    st.write("""
        EmpowerConnect is a digital platform dedicated to empowering women-led MSMEs.
        Explore market opportunities, build your digital presence, and integrate seamlessly 
        into formal supply chains.
    """)
    st.image("ideawom.jpg",caption="Innovative Women Entrepreneurs", use_column_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

def market_opportunities():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Market Opportunities")
    st.write("""
        Discover new buyers, tender announcements, and procurement channels.
        Explore the live MSME data feed below to find opportunities tailored to your market.
    """)
    st_autorefresh(interval=10000, limit=100, key="msme_data_refresh")
    st.subheader("Live MSME Opportunities")
    msme_df = fetch_live_msme_data()
    if msme_df.empty:
        st.info("No live MSME data available at the moment. Showing sample opportunities:")
    for idx, row in msme_df.iterrows():
        with st.expander(f"**{row.get('Title', 'Opportunity')}**"):
            st.markdown(f"<div class='opportunity-card'>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Deadline:</strong> {row.get('Deadline', 'N/A')}</p>", unsafe_allow_html=True)
            st.markdown(f"<p><strong>Description:</strong> {row.get('Description', 'No description available.')}</p>", unsafe_allow_html=True)
            if "Link" in row and pd.notnull(row["Link"]):
                st.markdown(f"<p><a href='{row['Link']}' target='_blank'>View Full Details</a></p>", unsafe_allow_html=True)
            else:
                st.markdown("<p>No additional details available.</p>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    
    # New Subsection: Google Trends Marketing Opportunities using Pytrends
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Marketing Opportunities from Google Trends")
    st.write("Below are the current trending searches in the United States which can serve as marketing insights:")
    try:
        pytrends = TrendReq(hl='en-US', tz=360)
        trending_searches_df = pytrends.trending_searches(pn='united_states')
        trending_searches_df.columns = ['Trending Searches']
        st.dataframe(trending_searches_df)
        # Display a horizontal bar chart of top 10 trending searches
        top_trends = trending_searches_df.head(10).reset_index(drop=True)
        fig = px.bar(top_trends, x="Trending Searches", y=top_trends.index, orientation='h', 
                     title="Top 10 Trending Searches")
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Error fetching Google Trends data: {e}")
    st.markdown("</div>", unsafe_allow_html=True)

def digital_portfolio():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Digital Portfolio Builder")
    st.write("""
        Create and manage your online product catalog.
        - **Upload Product Images & Videos**
        - **Detailed Descriptions & Certifications**
        - **Customer Reviews & Testimonials**
    """)
    if "portfolio" not in st.session_state:
        st.session_state.portfolio = []
    with st.form("portfolio_form", clear_on_submit=True):
        business_name = st.text_input("Business Name")
        description = st.text_area("Business Description")
        uploaded_file = st.file_uploader("Upload Product Image", type=["jpg", "png"])
        if st.form_submit_button("Save Portfolio"):
            entry = {
                "Business Name": business_name, 
                "Description": description, 
                "Image": uploaded_file.name if uploaded_file else None
            }
            st.session_state.portfolio.append(entry)
            st.success("Portfolio entry saved successfully!")
    if st.session_state.portfolio:
        st.subheader("Your Portfolio Entries")
        portfolio_df = pd.DataFrame(st.session_state.portfolio)
        st.dataframe(portfolio_df)
    st.markdown("</div>", unsafe_allow_html=True)

def procurement_insights():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Procurement Insights")
    st.write("""
        Understand the procurement landscape and discover tender opportunities.
        - **Guides & Checklists:** Step-by-step procurement process.
        - **Certification Assistance:** Learn what certifications are required.
        - **Automated Documentation:** Templates for bids and proposals.
    """)
    st.subheader("Current Tender Opportunities")
    procurement_data = load_sample_procurement_data()
    df_procurement = pd.DataFrame(procurement_data)
    st.table(df_procurement)
    st.markdown("For detailed tender guidelines, visit our [Procurement Resource Center](https://example.com/procurement-resources).")
    st.markdown("</div>", unsafe_allow_html=True)

def analytics():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Business Performance Analytics")
    st.write("""
        Monitor and visualize your business performance by editing your data directly in the table below.
        Update your monthly Sales and Expenses data to generate a performance graph.
    """)
    default_data = pd.DataFrame({
        'Month': ['January', 'February', 'March', 'April'],
        'Sales': [0, 0, 0, 0],
        'Expenses': [0, 0, 0, 0]
    })
    st.write("Edit your business performance data below:")
    gb = GridOptionsBuilder.from_dataframe(default_data)
    gb.configure_default_column(editable=True)
    gridOptions = gb.build()
    grid_response = AgGrid(
        default_data,
        gridOptions=gridOptions,
        data_return_mode=DataReturnMode.FILTERED_AND_SORTED,
        update_mode=GridUpdateMode.MODEL_CHANGED,
        fit_columns_on_grid_load=True,
        enable_enterprise_modules=False,
        height=200,
        reload_data=True,
    )
    user_data = pd.DataFrame(grid_response['data'])
    if all(col in user_data.columns for col in ['Month', 'Sales', 'Expenses']):
        try:
            data_chart = user_data.set_index('Month')[['Sales', 'Expenses']]
            st.line_chart(data_chart)
        except Exception as e:
            st.error(f"Error generating the performance graph: {e}")
    else:
        st.error("The data must include 'Month', 'Sales', and 'Expenses' columns.")
    
    st.write("Additional Analytics:")
    dates = pd.date_range("2025-01-01", periods=30)
    sales = np.random.randint(10, 50, size=(30,))
    df_sales = pd.DataFrame({"Date": dates, "Sales": sales}).set_index("Date")
    fig = px.line(df_sales, x=df_sales.index, y="Sales", title="Random Sales Trend")
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

def resources():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Resource Hub")
    st.write("""
        Access helpful guides and resources:
        - **E-commerce Best Practices**
        - **Supply Chain Management Tips**
        - **Procurement Processes**
    """)
    st.markdown("""
    - [Download E-commerce Guide](https://example.com/ecommerce-guide)
    - [Download Supply Chain Management Best Practices](https://example.com/supply-chain-best-practices)
    - [Download Procurement Process Templates](https://example.com/procurement-templates)
    """)
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------
# Financial Calculators
# -----------------------
def budget_calculator():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Budget Calculator")
    st.write("Calculate your monthly budget surplus or deficit.")
    monthly_income = st.number_input("Enter your total monthly income ($)", value=0.0)
    monthly_expenses = st.number_input("Enter your total monthly expenses ($)", value=0.0)
    if st.button("Calculate Budget", key="budget_calc"):
        net_budget = monthly_income - monthly_expenses
        if net_budget >= 0:
            st.success(f"You have a surplus of ${net_budget:.2f} this month.")
        else:
            st.error(f"You have a deficit of ${abs(net_budget):.2f} this month.")
    st.markdown("</div>", unsafe_allow_html=True)

def break_even_calculator():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Break-even Analysis")
    fixed_costs = st.number_input("Monthly Fixed Costs ($)", value=1000.0)
    variable_cost = st.number_input("Variable Cost per Unit ($)", value=10.0)
    selling_price = st.number_input("Selling Price per Unit ($)", value=20.0)
    if st.button("Calculate Break-even Point", key="be_calc"):
        if selling_price > variable_cost:
            units = fixed_costs / (selling_price - variable_cost)
            st.success(f"Break-even at approximately {units:.0f} units per month.")
        else:
            st.error("Selling price must be greater than variable cost.")
    st.markdown("</div>", unsafe_allow_html=True)

def roi_calculator():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("ROI Projections")
    investment = st.number_input("Enter initial investment ($)", value=1000.0)
    net_profit = st.number_input("Enter net profit after a period ($)", value=500.0)
    if st.button("Calculate ROI", key="roi_calc"):
        if investment > 0:
            roi = (net_profit / investment) * 100
            st.success(f"ROI is {roi:.2f}%")
        else:
            st.error("Investment must be greater than zero.")
    st.markdown("</div>", unsafe_allow_html=True)

def cash_flow_forecast():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Cash Flow Forecasting")
    num_months = st.number_input("Enter number of months to forecast", value=6, min_value=1, max_value=36)
    revenue = []
    expenses = []
    for i in range(int(num_months)):
        rev = st.number_input(f"Month {i+1} Revenue ($)", value=1000.0, key=f"rev_{i}")
        exp = st.number_input(f"Month {i+1} Expenses ($)", value=800.0, key=f"exp_{i}")
        revenue.append(rev)
        expenses.append(exp)
    if st.button("Forecast Cash Flow", key="cf_forecast"):
        net_cash_flow = [r - e for r, e in zip(revenue, expenses)]
        df_cf = pd.DataFrame({
            "Month": [f"Month {i+1}" for i in range(int(num_months))],
            "Net Cash Flow": net_cash_flow
        })
        st.success("Cash Flow Forecast Generated")
        st.dataframe(df_cf)
        fig = px.bar(df_cf, x="Month", y="Net Cash Flow", title="Cash Flow Forecast")
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

def financial_calculators():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Financial Calculators")
    tool_choice = st.selectbox("Select a Calculator", 
                                 ["Budget Calculator", "Break-even Analysis", "ROI Projections", "Cash Flow Forecasting"])
    if tool_choice == "Budget Calculator":
        budget_calculator()
    elif tool_choice == "Break-even Analysis":
        break_even_calculator()
    elif tool_choice == "ROI Projections":
        roi_calculator()
    elif tool_choice == "Cash Flow Forecasting":
        cash_flow_forecast()
    st.markdown("</div>", unsafe_allow_html=True)

def ecommerce_access():
    st.markdown("<div class='ecom-access'>", unsafe_allow_html=True)
    st.header("E-commerce Platforms Access")
    st.write("""
        Expand your market reach by accessing top e-commerce platforms. Here are some resources to help you get started:
    """)
    st.markdown("""
        - **Amazon Seller Central:** [Sign up here](https://sellercentral.amazon.in)
        - **Flipkart Seller Hub:** [Register here](https://seller.flipkart.com)
        - **Shopify:** [Learn More](https://www.shopify.com)
        - **Etsy:** [Start Selling](https://www.etsy.com/sell)
    """)
    st.write("These platforms offer tools to list products, manage inventory, and reach millions of customers. Click the links above to get started!")
    st.markdown("</div>", unsafe_allow_html=True)

def create_advertisement():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Create Advertisement")
    st.write("Fill in the details to generate a video advertisement with audio narration describing your product.")
    
    with st.form("ad_form", clear_on_submit=True):
        product_name = st.text_input("Product Name")
        tagline = st.text_input("Tagline")
        description = st.text_area("Description")
        call_to_action = st.text_input("Call to Action (e.g., 'Buy Now', 'Learn More')")
        submit_ad = st.form_submit_button("Generate Advertisement")
    
    if submit_ad:
        st.success("Advertisement Generated!")
        narration_text = f"Introducing {product_name}. {tagline}. {description}. Don't miss out, {call_to_action} now!"
        # Uncomment below if gTTS is installed and configured:
        # tts = gTTS(text=narration_text, lang='en')
        # audio_filename = "ad_audio.mp3"
        # tts.save(audio_filename)
        # For demonstration, we use a sample audio URL:
        audio_filename = "https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3"
        
        st.video("https://www.youtube.com/watch?v=ScMzIvxBSi4")
        st.audio(audio_filename, format="audio/mp3")
        
        st.markdown(f"""
        <div style="padding: 1rem; border: 2px dashed #e63946; border-radius: 8px; background-color: #ffedd5; margin-top: 1rem;">
            <h3 style="color: #e63946;">{product_name}</h3>
            <p><strong>Tagline:</strong> {tagline}</p>
            <p><strong>Description:</strong> {description}</p>
            <p><strong>Call to Action:</strong> {call_to_action}</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

def social_media_integration():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Social Media Integration")
    st.write("""
        Enhance your online presence with integrated social media tools:
        - **Social Sharing Buttons:** Share your content on Facebook, Twitter, and LinkedIn.
        - **Embedded Social Feed:** View a live Instagram feed directly within the app.
        - **Schedule Posts:** Plan and schedule your social media posts.
    """)
    
    # Social Sharing Buttons
    st.subheader("Share Your Success")
    st.markdown("""
        <div class="social-share-buttons">
            <a href="https://www.facebook.com/sharer/sharer.php?u=https://yourwebsite.com" target="_blank">Facebook</a>
            <a href="https://twitter.com/intent/tweet?url=https://yourwebsite.com" target="_blank">Twitter</a>
            <a href="https://www.linkedin.com/shareArticle?mini=true&url=https://yourwebsite.com" target="_blank">LinkedIn</a>
        </div>
    """, unsafe_allow_html=True)
    
    # Embedded Social Feed (example using Instagram embed)
    st.subheader("Live Instagram Feed")
    instagram_embed_html = """
    <iframe src="https://www.instagram.com/p/CQ8XJRhF8J6/embed" 
            width="320" height="440" frameborder="0" scrolling="no" allowtransparency="true"></iframe>
    """
    st.components.v1.html(instagram_embed_html, height=500)
    
    # Schedule Posts Section
    st.subheader("Schedule Your Social Media Post")
    with st.form("schedule_post_form", clear_on_submit=True):
        post_content = st.text_area("Enter your post content:")
        post_date = st.date_input("Select post date:", datetime.date.today())
        post_time = st.time_input("Select post time:", datetime.time(12, 0))
        submit_post = st.form_submit_button("Schedule Post")
    
    if submit_post:
        if "scheduled_posts" not in st.session_state:
            st.session_state.scheduled_posts = []
        scheduled_datetime = datetime.datetime.combine(post_date, post_time)
        st.session_state.scheduled_posts.append({
            "Content": post_content,
            "Scheduled Time": scheduled_datetime
        })
        st.success("Post scheduled successfully!")
    
    if "scheduled_posts" in st.session_state and st.session_state.scheduled_posts:
        st.subheader("Scheduled Posts")
        df_scheduled = pd.DataFrame(st.session_state.scheduled_posts)
        st.dataframe(df_scheduled)
    
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------
# Authentication Pages
# -----------------------
def login_page():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        success, user = login_user(email, password)
        if success:
            st.session_state.logged_in = True
            st.session_state.user = {"email": user.email, "role": user.role}
            st.success("Logged in successfully!")
        else:
            st.error("Invalid credentials.")
    st.markdown("</div>", unsafe_allow_html=True)

def register_page():
    st.markdown("<div class='main-content'>", unsafe_allow_html=True)
    st.header("Register")
    email = st.text_input("Email", key="reg_email")
    password = st.text_input("Password", type="password", key="reg_password")
    role = st.selectbox("Select Role", options=["user", "admin"])
    if st.button("Register"):
        success, message = register_user(email, password, role)
        if success:
            st.success(message)
        else:
            st.error(message)
    st.markdown("</div>", unsafe_allow_html=True)

# -----------------------
# Main App Layout with Authentication
# -----------------------
def main():
    st.set_page_config(page_title="EmpowerConnect", layout="wide")
    local_css()  # Inject custom CSS and Bootstrap
    
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "user" not in st.session_state:
        st.session_state.user = None

    if not st.session_state.logged_in:
        st.sidebar.markdown("<div class='sidebar-content'><h2>EmpowerConnect</h2></div>", unsafe_allow_html=True)
        auth_choice = st.sidebar.radio("Authentication", ["Login", "Register"])
        if auth_choice == "Login":
            login_page()
        else:
            register_page()
        st.stop()

    st.sidebar.markdown("<div class='sidebar-content'><h2>EmpowerConnect</h2></div>", unsafe_allow_html=True)
    st.sidebar.write(f"Logged in as: {st.session_state.user['email']} (Role: {st.session_state.user['role']})")
    page = st.sidebar.radio("Go to", [
        "Home", 
        "Market Opportunities", 
        "Digital Portfolio", 
        "Procurement Insights", 
        "Analytics", 
        "Financial Calculators",
        "E-commerce Access",
        "Social Media Integration",
        "Create Advertisement",
        "Resources"
    ])
    
    if page == "Home":
        home()
    elif page == "Market Opportunities":
        market_opportunities()
    elif page == "Digital Portfolio":
        digital_portfolio()
    elif page == "Procurement Insights":
        procurement_insights()
    elif page == "Analytics":
        analytics()
    elif page == "Financial Calculators":
        financial_calculators()
    elif page == "E-commerce Access":
        ecommerce_access()
    elif page == "Social Media Integration":
        social_media_integration()
    elif page == "Create Advertisement":
        create_advertisement()
    elif page == "Resources":
        resources()
    
    st.markdown("<div class='footer'>© 2025 EmpowerConnect. All rights reserved.</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
