#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import asyncio
import warnings
import contextlib

# ============================================
# FIX: Windows Connection Reset Error
# Python 3.14+ Compatible
# ============================================

# Suppress specific deprecation warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=ResourceWarning)

if sys.platform == "win32":
    try:
        with contextlib.suppress(Exception):
            # For Python 3.7-3.13
            if hasattr(asyncio, 'WindowsSelectorEventLoopPolicy'):
                # Try to set the policy
                try:
                    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
                except (DeprecationWarning, RuntimeError, TypeError):
                    # If it's already deprecated or not available, just continue
                    pass
            
            # Alternative: create a new event loop
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            except Exception:
                pass
    except Exception:
        # If everything fails, just continue
        pass

# ============================================
# IMPORT ALL LIBRARIES
# ============================================

# Suppress warnings during imports
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    
    import streamlit as st
    import pandas as pd
    import plotly.express as px
    import plotly.graph_objects as go
    from datetime import datetime
    import io
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    import base64

# Import custom modules
from validators.phone_validator import PhoneValidator
from validators.date_validator import DateValidator
from validators.integrity_validator import IntegrityValidator
from services.cleaner import DataCleaner
from services.chunker import DataChunker
from utils.config import COUNTRY_CONFIG, ALLOWED_PAYMENT_MODES, CHUNK_SIZE

# ... rest of your code

# ... rest of your code continues

# Import custom modules
from validators.phone_validator import PhoneValidator
from validators.date_validator import DateValidator
from validators.integrity_validator import IntegrityValidator
from services.cleaner import DataCleaner
from services.chunker import DataChunker
from utils.config import COUNTRY_CONFIG, ALLOWED_PAYMENT_MODES, CHUNK_SIZE

# Page configuration
st.set_page_config(
    page_title="Transaction Data Validation Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# SESSION STATE INITIALIZATION
# ============================================
if 'uploaded_file' not in st.session_state:
    st.session_state.uploaded_file = None
if 'uploaded_file_size' not in st.session_state:
    st.session_state.uploaded_file_size = 0
if 'df' not in st.session_state:
    st.session_state.df = None
if 'validated_df' not in st.session_state:
    st.session_state.validated_df = None
if 'cleaned_df' not in st.session_state:
    st.session_state.cleaned_df = None
if 'invalid_df' not in st.session_state:
    st.session_state.invalid_df = None
if 'page' not in st.session_state:
    st.session_state.page = "Home"
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False
if 'quality_score' not in st.session_state:
    st.session_state.quality_score = 0
if 'quality_level' not in st.session_state:
    st.session_state.quality_level = ""

# Required columns
REQUIRED_COLUMNS = [
    'order_id', 'product_id', 'customer_name', 'phone_number',
    'country', 'payment_mode', 'order_date', 'order_time', 'amount'
]

# ============================================
# ENHANCED CUSTOM CSS
# ============================================
def get_css(dark_mode=False):
    bg_color = "#0F172A" if dark_mode else "#F8FAFC"
    card_bg = "rgba(30, 41, 59, 0.8)" if dark_mode else "rgba(255,255,255,0.9)"
    text_color = "#F8FAFC" if dark_mode else "#0F172A"
    text_secondary = "#94A3B8" if dark_mode else "#64748B"
    border_color = "rgba(255,255,255,0.05)" if dark_mode else "rgba(0,0,0,0.05)"
    
    return f"""
    <style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}
    
    /* Hide default Streamlit branding */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    
    /* Dark/Light Mode */
    .stApp {{
        background: {bg_color};
        transition: background 0.3s;
    }}
    
    /* ========================================
       SIDEBAR - MODERN GLASS DESIGN
       ======================================== */
    .css-1d391kg {{
        background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%);
        padding-top: 1.5rem;
        border-right: 1px solid rgba(255,255,255,0.05);
    }}
    
    .sidebar-brand {{
        text-align: center;
        padding: 1rem 0 2rem 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
        margin-bottom: 1.5rem;
    }}
    
    .sidebar-brand-icon {{
        font-size: 2.5rem;
        display: block;
        margin-bottom: 0.5rem;
    }}
    
    .sidebar-brand-title {{
        color: white;
        font-size: 1.25rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.025em;
    }}
    
    .sidebar-brand-subtitle {{
        color: #94A3B8;
        font-size: 0.75rem;
        font-weight: 400;
        margin: 0;
    }}
    
    /* Sidebar Navigation */
    .css-1d391kg .stRadio > div {{
        gap: 0.5rem;
        padding: 0 0.5rem;
    }}
    
    .css-1d391kg .stRadio label {{
        padding: 0.75rem 1rem;
        border-radius: 0.75rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        font-weight: 500;
        color: #94A3B8;
        cursor: pointer;
        border: 1px solid transparent;
        background: transparent;
    }}
    
    .css-1d391kg .stRadio label:hover {{
        background: rgba(255, 255, 255, 0.05);
        color: white;
        transform: translateX(4px);
    }}
    
    .css-1d391kg .stRadio label[data-checked="true"] {{
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.2), rgba(14, 165, 233, 0.1));
        color: white;
        border-color: rgba(37, 99, 235, 0.3);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.15);
    }}
    
    .css-1d391kg .stRadio label[data-checked="true"]:hover {{
        transform: translateX(4px);
    }}
    
    /* ========================================
       HERO SECTION
       ======================================== */
    .hero-section {{
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 50%, #1E293B 100%);
        padding: 3rem 2.5rem;
        border-radius: 1.5rem;
        margin-bottom: 2rem;
        color: white;
        box-shadow: 0 20px 40px -10px rgba(0,0,0,0.3);
        position: relative;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.05);
    }}
    
    .hero-section::before {{
        content: '';
        position: absolute;
        top: -50%;
        right: -20%;
        width: 500px;
        height: 500px;
        background: radial-gradient(circle, rgba(37, 99, 235, 0.15), transparent 70%);
        border-radius: 50%;
        pointer-events: none;
    }}
    
    .hero-title {{
        font-size: 2.75rem;
        font-weight: 800;
        margin-bottom: 0.75rem;
        letter-spacing: -0.025em;
        position: relative;
        z-index: 1;
        background: linear-gradient(135deg, #FFFFFF 0%, #94A3B8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}
    
    .hero-subtitle {{
        font-size: 1.1rem;
        color: #94A3B8;
        margin-bottom: 1.5rem;
        position: relative;
        z-index: 1;
        max-width: 600px;
    }}
    
    .hero-stats {{
        display: flex;
        gap: 1.5rem;
        margin-top: 1.5rem;
        position: relative;
        z-index: 1;
        flex-wrap: wrap;
    }}
    
    .hero-stat {{
        background: rgba(255,255,255,0.05);
        padding: 0.75rem 1.5rem;
        border-radius: 0.75rem;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.05);
        transition: all 0.3s;
        text-align: center;
        min-width: 120px;
    }}
    
    .hero-stat:hover {{
        background: rgba(255,255,255,0.08);
        transform: translateY(-2px);
    }}
    
    .hero-stat-number {{
        font-size: 1.75rem;
        font-weight: 700;
        display: block;
        background: linear-gradient(135deg, #60A5FA, #0EA5E9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}
    
    .hero-stat-label {{
        font-size: 0.75rem;
        color: #94A3B8;
        margin-top: 0.25rem;
        display: block;
    }}
    
    /* ========================================
       METRIC CARDS
       ======================================== */
    .metric-card {{
        background: {card_bg};
        backdrop-filter: blur(10px);
        padding: 1.5rem;
        border-radius: 1rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        border: 1px solid {border_color};
        margin-bottom: 0.5rem;
        position: relative;
        overflow: hidden;
        color: {text_color};
    }}
    
    .metric-card:hover {{
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(0,0,0,0.08);
    }}
    
    .metric-card::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #2563EB, #0EA5E9);
    }}
    
    .metric-card-success::before {{
        background: linear-gradient(90deg, #22C55E, #16A34A);
    }}
    
    .metric-card-warning::before {{
        background: linear-gradient(90deg, #F59E0B, #D97706);
    }}
    
    .metric-card-error::before {{
        background: linear-gradient(90deg, #EF4444, #DC2626);
    }}
    
    .metric-number {{
        font-size: 2rem;
        font-weight: 700;
        color: {text_color};
        margin-bottom: 0.25rem;
    }}
    
    .metric-label {{
        font-size: 0.85rem;
        color: {text_secondary};
        font-weight: 500;
    }}
    
    /* ========================================
       QUALITY GAUGE
       ======================================== */
    .quality-gauge {{
        background: {card_bg};
        backdrop-filter: blur(10px);
        padding: 2rem;
        border-radius: 1rem;
        text-align: center;
        border: 1px solid {border_color};
    }}
    
    .quality-score {{
        font-size: 4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #2563EB, #0EA5E9);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }}
    
    .quality-label {{
        font-size: 1rem;
        color: {text_secondary};
        margin-top: 0.5rem;
    }}
    
    /* ========================================
       INSIGHT CARDS
       ======================================== */
    .insight-card {{
        background: {card_bg};
        backdrop-filter: blur(10px);
        padding: 1.25rem;
        border-radius: 0.75rem;
        border-left: 4px solid #2563EB;
        margin: 0.5rem 0;
        border: 1px solid {border_color};
        color: {text_color};
    }}
    
    .insight-card.warning {{
        border-left-color: #F59E0B;
    }}
    
    .insight-card.success {{
        border-left-color: #22C55E;
    }}
    
    .insight-card.error {{
        border-left-color: #EF4444;
    }}
    
    .insight-icon {{
        font-size: 1.5rem;
        margin-right: 0.75rem;
    }}
    
    /* ========================================
       BADGES
       ======================================== */
    .badge {{
        padding: 0.3rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.7rem;
        font-weight: 600;
        display: inline-block;
        transition: all 0.3s;
    }}
    
    .badge-success {{
        background: #DCFCE7;
        color: #166534;
    }}
    
    .badge-error {{
        background: #FEE2E2;
        color: #991B1B;
    }}
    
    .badge-warning {{
        background: #FEF3C7;
        color: #92400E;
    }}
    
    .badge-info {{
        background: #DBEAFE;
        color: #1E40AF;
    }}
    
    /* ========================================
       BUTTONS
       ======================================== */
    .stButton > button {{
        background: linear-gradient(135deg, #2563EB 0%, #0EA5E9 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.75rem;
        border-radius: 0.75rem;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        cursor: pointer;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.3);
        width: 100%;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(37, 99, 235, 0.4);
    }}
    
    /* ========================================
       ALERTS
       ======================================== */
    .alert {{
        padding: 1rem 1.25rem;
        border-radius: 0.75rem;
        margin: 1rem 0;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        background: {card_bg};
        border: 1px solid {border_color};
        color: {text_color};
    }}
    
    .alert-success {{
        border-left: 4px solid #22C55E;
    }}
    
    .alert-error {{
        border-left: 4px solid #EF4444;
    }}
    
    .alert-warning {{
        border-left: 4px solid #F59E0B;
    }}
    
    .alert-info {{
        border-left: 4px solid #2563EB;
    }}
    
    /* ========================================
       UPLOAD AREA
       ======================================== */
    .upload-zone {{
        border: 2px dashed rgba(37, 99, 235, 0.3);
        border-radius: 1.5rem;
        padding: 4rem 2rem;
        text-align: center;
        transition: all 0.3s;
        background: {card_bg};
        backdrop-filter: blur(10px);
        border: 2px dashed {border_color};
        color: {text_color};
    }}
    
    .upload-zone:hover {{
        border-color: #2563EB;
        background: rgba(37, 99, 235, 0.05);
        transform: scale(1.01);
    }}
    
    .upload-icon {{
        font-size: 4rem;
        display: block;
        margin-bottom: 1rem;
    }}
    
    /* ========================================
       RESPONSIVE
       ======================================== */
    @media (max-width: 768px) {{
        .hero-title {{
            font-size: 2rem;
        }}
        
        .hero-stats {{
            flex-direction: column;
            gap: 0.75rem;
        }}
        
        .hero-stat {{
            width: 100%;
        }}
    }}
    
    /* Custom Progress Bar */
    .custom-progress {{
        height: 8px;
        border-radius: 9999px;
        background: #E2E8F0;
        overflow: hidden;
        margin: 0.75rem 0;
    }}
    
    .custom-progress-bar {{
        height: 100%;
        background: linear-gradient(90deg, #2563EB, #0EA5E9);
        border-radius: 9999px;
        transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
    }}
    
    /* Status Card */
    .status-card {{
        padding: 0.75rem 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid;
        margin: 0.5rem 0;
        background: {card_bg};
        border: 1px solid {border_color};
        color: {text_color};
    }}
    
    .status-card-success {{
        border-color: #22C55E;
    }}
    
    .status-card-error {{
        border-color: #EF4444;
    }}
    
    .status-card-warning {{
        border-color: #F59E0B;
    }}
    
    /* Floating Action Button */
    .fab {{
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        background: linear-gradient(135deg, #2563EB, #0EA5E9);
        color: white;
        width: 56px;
        height: 56px;
        border-radius: 50%;
        border: none;
        box-shadow: 0 4px 20px rgba(37, 99, 235, 0.4);
        font-size: 1.5rem;
        cursor: pointer;
        transition: all 0.3s;
        z-index: 999;
    }}
    
    .fab:hover {{
        transform: scale(1.1);
        box-shadow: 0 8px 30px rgba(37, 99, 235, 0.5);
    }}
    
    /* Footer */
    .app-footer {{
        text-align: center;
        padding: 2rem 0 1rem 0;
        color: {text_secondary};
        font-size: 0.85rem;
        border-top: 1px solid {border_color};
        margin-top: 2rem;
    }}
    
    .app-footer a {{
        color: #2563EB;
        text-decoration: none;
    }}
    
    .app-footer a:hover {{
        text-decoration: underline;
    }}
    </style>
    """

# Apply CSS
st.markdown(get_css(st.session_state.dark_mode), unsafe_allow_html=True)

# ============================================
# HELPER FUNCTIONS
# ============================================
def load_sample_data():
    """Generate sample transaction data"""
    sample_data = {
        'order_id': [1001, 1002, 1003, 1004, 1005, 1006, 1007, 1008, 1009, 1010],
        'product_id': ['P001', 'P002', 'P003', 'P004', 'P005', 'P006', 'P007', 'P008', 'P009', 'P010'],
        'customer_name': ['Raj Kumar', 'Priya Sharma', 'Amit Singh', 'Neha Patel', 'Vikram Reddy',
                         'Ananya Gupta', 'Suresh Nair', 'Meera Iyer', 'Ravi Desai', 'Kavya Menon'],
        'phone_number': ['9876543210', '8765432109', '7654321098', '6543210987', '5432109876',
                        '4321098765', '3210987654', '2109876543', '1098765432', '987654321'],
        'country': ['IN', 'IN', 'IN', 'IN', 'IN', 'SG', 'SG', 'IN', 'IN', 'IN'],
        'payment_mode': ['UPI', 'Card', 'Net Banking', 'Cash', 'Wallet',
                        'UPI', 'Card', 'Cash', 'UPI', 'Invalid_Mode'],
        'order_date': ['2024-01-15', '15-01-2024', '2024/01/15', '2024-01-15', '2024-01-16',
                      '2024-01-16', '2024-01-17', '2024-01-17', '2024-01-18', '2024-01-18'],
        'order_time': ['10:30:00', '11:45:30', '14:20:15', '09:15:00', '16:00:00',
                      '17:30:45', '18:20:10', '19:45:30', '20:10:00', '21:30'],
        'amount': [1500.50, 2500.00, 3000.75, 1200.00, 4500.00,
                  5500.25, 6000.00, 3500.00, -500.00, 2800.00]
    }
    return pd.DataFrame(sample_data)

def create_metric_card(label, value, icon, color="primary", change=None):
    """Create a styled metric card"""
    color_class = {
        "primary": "",
        "success": "metric-card-success",
        "warning": "metric-card-warning",
        "error": "metric-card-error"
    }.get(color, "")
    
    change_html = ""
    if change is not None:
        change_class = "metric-change-positive" if change >= 0 else "metric-change-negative"
        change_html = f'<div class="metric-change {change_class}">{change:+.1f}%</div>'
    
    return f"""
    <div class="metric-card {color_class}">
        <div style="display: flex; justify-content: space-between; align-items: start;">
            <div>
                <div class="metric-number">{value}</div>
                <div class="metric-label">{label}</div>
                {change_html}
            </div>
            <div style="font-size: 2rem; opacity: 0.7;">{icon}</div>
        </div>
    </div>
    """

def calculate_quality_score(df):
    """Calculate data quality score from 0-100"""
    if df is None or len(df) == 0:
        return 0, "No Data"
    
    total = len(df)
    scores = []
    
    # 1. Missing values (20 points)
    missing = df.isnull().sum().sum()
    missing_score = max(0, 20 - (missing / total) * 20)
    scores.append(missing_score)
    
    # 2. Duplicates (20 points)
    if 'order_id' in df.columns:
        duplicates = df.duplicated('order_id').sum()
        dup_score = max(0, 20 - (duplicates / total) * 20)
    else:
        dup_score = 20
    scores.append(dup_score)
    
    # 3. Phone validation (20 points)
    if 'phone_validation_status' in df.columns:
        invalid_phone = (df['phone_validation_status'] == 'Invalid').sum()
        phone_score = max(0, 20 - (invalid_phone / total) * 20)
    else:
        phone_score = 20
    scores.append(phone_score)
    
    # 4. Date validation (15 points)
    if 'date_validation_status' in df.columns:
        invalid_date = (df['date_validation_status'] == 'Invalid').sum()
        date_score = max(0, 15 - (invalid_date / total) * 15)
    else:
        date_score = 15
    scores.append(date_score)
    
    # 5. Time validation (15 points)
    if 'time_validation_status' in df.columns:
        invalid_time = (df['time_validation_status'] == 'Invalid').sum()
        time_score = max(0, 15 - (invalid_time / total) * 15)
    else:
        time_score = 15
    scores.append(time_score)
    
    # 6. Integrity (10 points)
    if 'integrity_status' in df.columns:
        invalid_integrity = (df['integrity_status'] == 'Invalid').sum()
        integrity_score = max(0, 10 - (invalid_integrity / total) * 10)
    else:
        integrity_score = 10
    scores.append(integrity_score)
    
    total_score = sum(scores)
    
    # Determine quality level
    if total_score >= 90:
        level = "Excellent"
    elif total_score >= 75:
        level = "Good"
    elif total_score >= 50:
        level = "Average"
    else:
        level = "Poor"
    
    return round(total_score, 1), level

def generate_ai_insights(df):
    """Generate AI-powered insights without external APIs"""
    insights = []
    
    if df is None or len(df) == 0:
        return ["No data available for insights."]
    
    total = len(df)
    
    # 1. Missing values insight
    missing = df.isnull().sum().sum()
    if missing > 0:
        missing_pct = (missing / (total * len(df.columns))) * 100
        insights.append({
            'type': 'warning' if missing_pct > 5 else 'info',
            'icon': '📊',
            'text': f"{missing_pct:.1f}% of data contains missing values. Consider cleaning these records."
        })
    
    # 2. Duplicate insight
    if 'order_id' in df.columns:
        duplicates = df.duplicated('order_id').sum()
        if duplicates > 0:
            dup_pct = (duplicates / total) * 100
            insights.append({
                'type': 'error' if dup_pct > 5 else 'warning',
                'icon': '🔄',
                'text': f"{dup_pct:.1f}% of orders are duplicates. Remove them for accurate analysis."
            })
    
    # 3. Phone validation insight
    if 'phone_validation_status' in df.columns:
        invalid_phone = (df['phone_validation_status'] == 'Invalid').sum()
        if invalid_phone > 0:
            phone_pct = (invalid_phone / total) * 100
            insights.append({
                'type': 'error' if phone_pct > 10 else 'warning',
                'icon': '📱',
                'text': f"{phone_pct:.1f}% of phone numbers are invalid. Check country-specific formats."
            })
    
    # 4. Country distribution insight
    if 'country' in df.columns:
        top_country = df['country'].value_counts().index[0]
        top_pct = (df['country'].value_counts().iloc[0] / total) * 100
        insights.append({
            'type': 'info',
            'icon': '🌍',
            'text': f"Country {top_country} contributes {top_pct:.1f}% of all transactions."
        })
    
    # 5. Payment mode insight
    if 'payment_mode' in df.columns and df['payment_mode'].notna().any():
        top_payment = df['payment_mode'].value_counts().index[0]
        payment_pct = (df['payment_mode'].value_counts().iloc[0] / total) * 100
        insights.append({
            'type': 'success',
            'icon': '💳',
            'text': f"{top_payment} is the most frequently used payment method ({payment_pct:.1f}%)."
        })
    
    # 6. Overall quality insight
    score, level = calculate_quality_score(df)
    if score >= 90:
        insights.append({
            'type': 'success',
            'icon': '🌟',
            'text': f"Excellent data quality! Score: {score}/100 - {level} level."
        })
    elif score >= 75:
        insights.append({
            'type': 'info',
            'icon': '📈',
            'text': f"Good data quality. Score: {score}/100 - {level} level. Minor improvements needed."
        })
    elif score >= 50:
        insights.append({
            'type': 'warning',
            'icon': '⚠️',
            'text': f"Average data quality. Score: {score}/100 - {level} level. Consider data cleaning."
        })
    else:
        insights.append({
            'type': 'error',
            'icon': '🔴',
            'text': f"Poor data quality. Score: {score}/100 - {level} level. Immediate cleaning required."
        })
    
    # 7. Date range insight
    if 'order_date' in df.columns and df['order_date'].notna().any():
        try:
            dates = pd.to_datetime(df['order_date'], errors='coerce')
            if dates.notna().any():
                date_range = dates.max() - dates.min()
                insights.append({
                    'type': 'info',
                    'icon': '📅',
                    'text': f"Transactions span {date_range.days} days from {dates.min().strftime('%Y-%m-%d')} to {dates.max().strftime('%Y-%m-%d')}."
                })
        except:
            pass
    
    return insights

def create_quality_gauge(score):
    """Create a quality gauge chart"""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': "Data Quality Score", 'font': {'size': 16}},
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "#2563EB"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 49], 'color': '#EF4444'},
                {'range': [50, 74], 'color': '#F59E0B'},
                {'range': [75, 89], 'color': '#60A5FA'},
                {'range': [90, 100], 'color': '#22C55E'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': score
            }
        }
    ))
    fig.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': "Inter, sans-serif"}
    )
    return fig

def create_country_chart(df):
    """Create country distribution chart"""
    if 'country' not in df.columns:
        return None
    country_counts = df['country'].value_counts()
    fig = px.bar(
        x=country_counts.index,
        y=country_counts.values,
        title="Transactions by Country",
        color=country_counts.index,
        color_discrete_sequence=px.colors.qualitative.Set3,
        labels={'x': 'Country', 'y': 'Number of Transactions'}
    )
    fig.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': "Inter, sans-serif"},
        showlegend=False
    )
    return fig

def create_payment_chart(df):
    """Create payment mode distribution chart"""
    if 'payment_mode' not in df.columns:
        return None
    payment_counts = df['payment_mode'].value_counts()
    fig = px.pie(
        values=payment_counts.values,
        names=payment_counts.index,
        title="Payment Mode Distribution",
        color_discrete_sequence=px.colors.qualitative.Set2
    )
    fig.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': "Inter, sans-serif"}
    )
    return fig

def create_error_breakdown(df):
    """Create error breakdown chart"""
    if df is None:
        return None
    errors = {}
    if 'phone_validation_status' in df.columns:
        errors['Phone'] = (df['phone_validation_status'] == 'Invalid').sum()
    if 'date_validation_status' in df.columns:
        errors['Date'] = (df['date_validation_status'] == 'Invalid').sum()
    if 'time_validation_status' in df.columns:
        errors['Time'] = (df['time_validation_status'] == 'Invalid').sum()
    if 'integrity_status' in df.columns:
        errors['Integrity'] = (df['integrity_status'] == 'Invalid').sum()
    
    if not errors:
        return None
    
    fig = px.bar(
        x=list(errors.keys()),
        y=list(errors.values()),
        title="Validation Error Breakdown",
        color=list(errors.keys()),
        color_discrete_sequence=['#EF4444', '#F59E0B', '#8B5CF6', '#EC4899'],
        labels={'x': 'Validation Type', 'y': 'Error Count'}
    )
    fig.update_layout(
        height=300,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': "Inter, sans-serif"},
        showlegend=False
    )
    return fig

def generate_pdf_report(df, score, level, insights):
    """Generate PDF report"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2563EB'),
        alignment=1,
        spaceAfter=30
    )
    story.append(Paragraph("Data Quality Validation Report", title_style))
    story.append(Spacer(1, 12))
    
    # Summary
    story.append(Paragraph(f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles['Normal']))
    story.append(Spacer(1, 12))
    
    # Quality Score
    story.append(Paragraph(f"Data Quality Score: {score}/100 - {level}", styles['Heading2']))
    story.append(Spacer(1, 12))
    
    # Metrics
    if df is not None:
        total = len(df)
        valid = df['overall_valid'].sum() if 'overall_valid' in df.columns else 0
        invalid = total - valid if 'overall_valid' in df.columns else 0
        duplicates = df.duplicated('order_id').sum() if 'order_id' in df.columns else 0
        missing = df.isnull().sum().sum()
        
        data = [
            ['Metric', 'Value'],
            ['Total Records', str(total)],
            ['Valid Records', str(valid)],
            ['Invalid Records', str(invalid)],
            ['Duplicates', str(duplicates)],
            ['Missing Values', str(missing)],
            ['Quality Score', f"{score}/100"]
        ]
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563EB')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
        story.append(Spacer(1, 20))
    
    # Insights
    story.append(Paragraph("AI-Powered Insights", styles['Heading2']))
    story.append(Spacer(1, 12))
    for insight in insights[:5]:
        story.append(Paragraph(f"• {insight['text']}", styles['Normal']))
        story.append(Spacer(1, 6))
    
    # Footer
    story.append(Spacer(1, 30))
    story.append(Paragraph("Generated by Transaction Data Validation Platform", styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

def validate_dataset(df):
    """Run all validations on the dataset"""
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing_cols:
        st.error(f"❌ Missing required columns: {', '.join(missing_cols)}")
        return df, pd.DataFrame()
    
    phone_validator = PhoneValidator()
    date_validator = DateValidator()
    integrity_validator = IntegrityValidator()
    
    result_df = df.copy()
    
    result_df['phone_validation_status'] = result_df.apply(
        lambda row: phone_validator.validate(row['phone_number'], row['country']),
        axis=1
    )
    
    result_df['date_validation_status'] = result_df['order_date'].apply(
        date_validator.validate
    )
    
    result_df['time_validation_status'] = result_df['order_time'].apply(
        date_validator.validate_time
    )
    
    result_df['integrity_status'] = result_df.apply(
        lambda row: integrity_validator.validate_all(row, df), axis=1
    )
    
    result_df['overall_valid'] = result_df.apply(
        lambda row: (row['phone_validation_status'] == 'Valid' and
                    row['date_validation_status'] == 'Valid' and
                    row['time_validation_status'] == 'Valid' and
                    row['integrity_status'] == 'Valid'),
        axis=1
    )
    
    return result_df, result_df[result_df['overall_valid'] == False]

def display_file_info(df, filename):
    """Display uploaded file information with enhanced UI"""
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(create_metric_card("File Name", filename[:20] + "..." if len(filename) > 20 else filename, "📄", "primary"), unsafe_allow_html=True)
    with col2:
        st.markdown(create_metric_card("Total Rows", f"{df.shape[0]:,}", "📊", "primary"), unsafe_allow_html=True)
    with col3:
        st.markdown(create_metric_card("Total Columns", df.shape[1], "📋", "primary"), unsafe_allow_html=True)
    with col4:
        try:
            if st.session_state.get('uploaded_file_size', 0) > 0:
                size_bytes = st.session_state.uploaded_file_size
                if size_bytes < 1024:
                    size_display = f"{size_bytes} B"
                elif size_bytes < 1024 * 1024:
                    size_display = f"{size_bytes/1024:.2f} KB"
                else:
                    size_display = f"{size_bytes/(1024*1024):.2f} MB"
            else:
                size_bytes = sys.getsizeof(df)
                if size_bytes < 1024:
                    size_display = f"{size_bytes} B"
                elif size_bytes < 1024 * 1024:
                    size_display = f"{size_bytes/1024:.2f} KB"
                else:
                    size_display = f"{size_bytes/(1024*1024):.2f} MB"
        except:
            size_display = "Unknown"
        
        st.markdown(create_metric_card("File Size", size_display, "💾", "primary"), unsafe_allow_html=True)

def display_validation_summary(df):
    """Display validation summary with enhanced UI"""
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    
    total = len(df)
    valid = df['overall_valid'].sum()
    invalid = total - valid
    duplicates = df.duplicated('order_id').sum()
    missing = df.isnull().sum().sum()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(create_metric_card("Total Records", f"{total:,}", "📊", "primary"), unsafe_allow_html=True)
    with col2:
        pct = (valid/total*100) if total > 0 else 0
        st.markdown(create_metric_card("Valid Records", f"{valid:,}", "✅", "success", pct), unsafe_allow_html=True)
    with col3:
        pct = (invalid/total*100) if total > 0 else 0
        st.markdown(create_metric_card("Invalid Records", f"{invalid:,}", "❌", "error", -pct), unsafe_allow_html=True)
    with col4:
        st.markdown(create_metric_card("Duplicates Found", f"{duplicates:,}", "🔄", "warning"), unsafe_allow_html=True)
    
    # Quality Score
    st.markdown("---")
    score, level = calculate_quality_score(df)
    st.session_state.quality_score = score
    st.session_state.quality_level = level
    
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(create_quality_gauge(score), use_container_width=True)
    with col2:
        st.markdown(f"""
        <div class="quality-gauge">
            <div class="quality-score">{score}/100</div>
            <div class="quality-label">Quality Level: <strong>{level}</strong></div>
            <div style="margin-top: 1rem; padding: 0.5rem; background: {'#DCFCE7' if score >= 90 else '#FEF3C7' if score >= 75 else '#FEE2E2'}; border-radius: 0.5rem;">
                <span style="font-size: 0.9rem;">{'🌟 Excellent' if score >= 90 else '📈 Good' if score >= 75 else '⚠️ Average' if score >= 50 else '🔴 Poor'}</span>
            </div>
            <div style="margin-top: 1rem; font-size: 0.85rem; color: #64748B;">
                Based on: Missing Values, Duplicates, Phone, Date, Time & Integrity
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # AI Insights
    st.markdown("---")
    st.markdown("### 🤖 AI-Powered Insights")
    insights = generate_ai_insights(df)
    
    cols = st.columns(2)
    for i, insight in enumerate(insights[:6]):
        with cols[i % 2]:
            icon_map = {
                'success': '✅',
                'warning': '⚠️',
                'error': '❌',
                'info': 'ℹ️'
            }
            st.markdown(f"""
            <div class="insight-card {insight['type']}">
                <div style="display: flex; align-items: start;">
                    <span class="insight-icon">{insight['icon']}</span>
                    <div>{insight['text']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    # Charts
    st.markdown("---")
    st.markdown("### 📊 Advanced Analytics")
    
    col1, col2 = st.columns(2)
    with col1:
        country_chart = create_country_chart(df)
        if country_chart:
            st.plotly_chart(country_chart, use_container_width=True)
    with col2:
        payment_chart = create_payment_chart(df)
        if payment_chart:
            st.plotly_chart(payment_chart, use_container_width=True)
    
    col3, col4 = st.columns(2)
    with col3:
        error_chart = create_error_breakdown(df)
        if error_chart:
            st.plotly_chart(error_chart, use_container_width=True)
    
    # Validation details
    st.markdown("---")
    st.markdown("### 🔍 Validation Details")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        valid_phone = df['phone_validation_status'].value_counts().get('Valid', 0)
        invalid_phone = df['phone_validation_status'].value_counts().get('Invalid', 0)
        st.markdown(f"""
        <div class="status-card status-card-success">
            <strong>📱 Phone</strong>
            <div style="display:flex; gap:0.5rem; margin-top:0.25rem;">
                <span class="badge badge-success">{valid_phone} Valid</span>
                <span class="badge badge-error">{invalid_phone} Invalid</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        valid_date = df['date_validation_status'].value_counts().get('Valid', 0)
        invalid_date = df['date_validation_status'].value_counts().get('Invalid', 0)
        st.markdown(f"""
        <div class="status-card status-card-success">
            <strong>📅 Date</strong>
            <div style="display:flex; gap:0.5rem; margin-top:0.25rem;">
                <span class="badge badge-success">{valid_date} Valid</span>
                <span class="badge badge-error">{invalid_date} Invalid</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        valid_time = df['time_validation_status'].value_counts().get('Valid', 0)
        invalid_time = df['time_validation_status'].value_counts().get('Invalid', 0)
        st.markdown(f"""
        <div class="status-card status-card-success">
            <strong>⏰ Time</strong>
            <div style="display:flex; gap:0.5rem; margin-top:0.25rem;">
                <span class="badge badge-success">{valid_time} Valid</span>
                <span class="badge badge-error">{invalid_time} Invalid</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        valid_integrity = df['integrity_status'].value_counts().get('Valid', 0)
        invalid_integrity = df['integrity_status'].value_counts().get('Invalid', 0)
        st.markdown(f"""
        <div class="status-card status-card-success">
            <strong>🔒 Integrity</strong>
            <div style="display:flex; gap:0.5rem; margin-top:0.25rem;">
                <span class="badge badge-success">{valid_integrity} Valid</span>
                <span class="badge badge-error">{invalid_integrity} Invalid</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

def display_invalid_records(invalid_df):
    """Display invalid records with enhanced UI"""
    st.markdown('<div class="fade-in">', unsafe_allow_html=True)
    
    if invalid_df is not None and len(invalid_df) > 0:
        st.markdown(f"""
        <div class="alert alert-error">
            <span class="alert-icon">⚠️</span>
            <div>
                <strong>Found {len(invalid_df)} invalid records</strong>
                <span style="font-size:0.875rem;display:block;">Please review the records below and take necessary action.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        error_df = invalid_df.copy()
        error_df['error_reason'] = error_df.apply(lambda row: 
            '; '.join([reason for reason in [
                '📱 Invalid Phone' if row['phone_validation_status'] == 'Invalid' else '',
                '📅 Invalid Date' if row['date_validation_status'] == 'Invalid' else '',
                '⏰ Invalid Time' if row['time_validation_status'] == 'Invalid' else '',
                '🔒 Integrity Issue' if row['integrity_status'] == 'Invalid' else ''
            ] if reason != '']), axis=1
        )
        
        # Global Search
        st.markdown("### 🔍 Global Search")
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search_term = st.text_input("Search", placeholder="Search by Order ID, Product ID, Customer Name, or Country...")
        with col2:
            filter_status = st.selectbox(
                "Status",
                ["All", "Valid", "Invalid"]
            )
        with col3:
            filter_type = st.selectbox(
                "Error Type",
                ["All", "Phone", "Date", "Time", "Integrity"]
            )
        
        # Apply filters
        filtered_df = error_df.copy()
        
        if search_term:
            search_cols = ['order_id', 'product_id', 'customer_name', 'country']
            mask = False
            for col in search_cols:
                if col in filtered_df.columns:
                    mask = mask | filtered_df[col].astype(str).str.contains(search_term, case=False, na=False)
            filtered_df = filtered_df[mask]
        
        if filter_status == "Valid":
            filtered_df = filtered_df[filtered_df['overall_valid'] == True]
        elif filter_status == "Invalid":
            filtered_df = filtered_df[filtered_df['overall_valid'] == False]
        
        if filter_type != "All":
            filtered_df = filtered_df[filtered_df['error_reason'].str.contains(filter_type, na=False)]
        
        st.dataframe(
            filtered_df,
            use_container_width=True,
            height=400
        )
        
        # Error Explorer
        st.markdown("---")
        st.markdown("### 🔍 Error Explorer")
        
        error_categories = {
            "Phone Validation": {
                'count': (error_df['phone_validation_status'] == 'Invalid').sum(),
                'fix': "Ensure phone numbers are 10 digits for IN or 8 digits for SG"
            },
            "Date Validation": {
                'count': (error_df['date_validation_status'] == 'Invalid').sum(),
                'fix': "Use YYYY-MM-DD or DD-MM-YYYY format"
            },
            "Time Validation": {
                'count': (error_df['time_validation_status'] == 'Invalid').sum(),
                'fix': "Use HH:MM:SS format"
            },
            "Integrity Issues": {
                'count': (error_df['integrity_status'] == 'Invalid').sum(),
                'fix': "Check missing values, duplicates, negative amounts, or invalid payment modes"
            }
        }
        
        for category, info in error_categories.items():
            if info['count'] > 0:
                with st.expander(f"{category} - {info['count']} errors"):
                    st.markdown(f"""
                    <div style="padding: 0.5rem; background: #F8FAFC; border-radius: 0.5rem;">
                        <strong>📊 Error Count:</strong> {info['count']} records<br>
                        <strong>💡 Recommended Fix:</strong> {info['fix']}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Download Report Button
        st.markdown("---")
        if st.button("📄 Generate PDF Report", use_container_width=True):
            with st.spinner("Generating report..."):
                df = st.session_state.validated_df
                score, level = calculate_quality_score(df)
                insights = generate_ai_insights(df)
                pdf_buffer = generate_pdf_report(df, score, level, insights)
                
                st.download_button(
                    label="📥 Download Validation Report",
                    data=pdf_buffer,
                    file_name=f"Validation_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
        
    else:
        st.markdown("""
        <div class="alert alert-success">
            <span class="alert-icon">✅</span>
            <div>
                <strong>All Records are Valid!</strong>
                <span style="font-size:0.875rem;display:block;">No invalid records found in your dataset.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ============================================
# SIDEBAR NAVIGATION
# ============================================
st.sidebar.markdown("""
<div class="sidebar-brand">
    <span class="sidebar-brand-icon">📊</span>
    <h3 class="sidebar-brand-title">Data Validator</h3>
    <p class="sidebar-brand-subtitle">Transaction Processing Platform</p>
</div>
""", unsafe_allow_html=True)

# Dark Mode Toggle
dark_mode = st.sidebar.toggle("🌙 Dark Mode", value=st.session_state.dark_mode)
if dark_mode != st.session_state.dark_mode:
    st.session_state.dark_mode = dark_mode
    st.rerun()

st.sidebar.markdown("---")

# Navigation
nav_items = {
    "🏠 Home": "Home",
    "📁 Upload Dataset": "Upload",
    "📊 Validation Summary": "Summary",
    "📋 Invalid Records": "Invalid",
    "🧹 Data Cleaning": "Clean",
    "📥 Downloads": "Download",
    "🔪 File Chunking": "Chunk"
}

page = st.sidebar.radio(
    "Navigation",
    list(nav_items.keys()),
    index=0,
    label_visibility="collapsed"
)

# ============================================
# MAIN CONTENT
# ============================================
st.markdown('<div class="main-content">', unsafe_allow_html=True)

if page == "🏠 Home":
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <div>
            <h1 class="hero-title">🚀 Transaction Data Validation Platform</h1>
            <p class="hero-subtitle">
                Validate, Clean, Analyze and Export Transaction Data Efficiently
                <br>
                Built for data quality assurance and compliance.
            </p>
        </div>
        <div class="hero-stats">
            <div class="hero-stat">
                <span class="hero-stat-number">📤</span>
                <span class="hero-stat-label">Upload CSV</span>
            </div>
            <div class="hero-stat">
                <span class="hero-stat-number">✅</span>
                <span class="hero-stat-label">Smart Validation</span>
            </div>
            <div class="hero-stat">
                <span class="hero-stat-number">🧹</span>
                <span class="hero-stat-label">Auto Cleaning</span>
            </div>
            <div class="hero-stat">
                <span class="hero-stat-number">📥</span>
                <span class="hero-stat-label">Easy Download</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Action Buttons
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📤 Upload Your Dataset", use_container_width=True):
            st.session_state.page = "Upload"
            st.rerun()
    with col2:
        if st.button("📊 Load Sample Data", use_container_width=True):
            sample_df = load_sample_data()
            st.session_state.df = sample_df
            st.session_state.uploaded_file = "sample_data.csv"
            st.success("✅ Sample data loaded successfully!")
            st.rerun()
    with col3:
        if st.session_state.validated_df is not None:
            if st.button("📈 View Dashboard", use_container_width=True):
                st.session_state.page = "Summary"
                st.rerun()
        else:
            st.button("📈 View Dashboard", use_container_width=True, disabled=True)
    
    # Quick stats if data exists
    if st.session_state.validated_df is not None:
        st.markdown("---")
        st.markdown("### 📊 Current Dataset Overview")
        df = st.session_state.validated_df
        score, level = calculate_quality_score(df)
        
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.markdown(create_metric_card("Total Records", f"{len(df):,}", "📊", "primary"), unsafe_allow_html=True)
        with col2:
            valid_count = df['overall_valid'].sum()
            st.markdown(create_metric_card("Valid Records", f"{valid_count:,}", "✅", "success"), unsafe_allow_html=True)
        with col3:
            invalid_count = len(df) - valid_count
            st.markdown(create_metric_card("Invalid Records", f"{invalid_count:,}", "❌", "error"), unsafe_allow_html=True)
        with col4:
            duplicates = df.duplicated('order_id').sum()
            st.markdown(create_metric_card("Duplicates", f"{duplicates:,}", "🔄", "warning"), unsafe_allow_html=True)
        with col5:
            st.markdown(create_metric_card("Quality Score", f"{score}/100", "⭐", "primary"), unsafe_allow_html=True)
    
    # Features Section
    st.markdown("---")
    st.markdown("### ✨ Key Features")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        <div class="feature-card" style="background: white; padding: 1.5rem; border-radius: 1rem; box-shadow: 0 4px 20px rgba(0,0,0,0.05); border: 1px solid rgba(0,0,0,0.05); height: 100%;">
            <span style="font-size: 2.5rem;">📱</span>
            <h4 style="margin-top: 0.5rem;">Data Validation</h4>
            <p style="color: #64748B; font-size: 0.9rem; line-height: 1.6;">Phone, Date, Time & Integrity validation with country-specific rules.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card" style="background: white; padding: 1.5rem; border-radius: 1rem; box-shadow: 0 4px 20px rgba(0,0,0,0.05); border: 1px solid rgba(0,0,0,0.05); height: 100%;">
            <span style="font-size: 2.5rem;">🧹</span>
            <h4 style="margin-top: 0.5rem;">Data Cleaning</h4>
            <p style="color: #64748B; font-size: 0.9rem; line-height: 1.6;">Remove duplicates, invalid records, and standardize data automatically.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card" style="background: white; padding: 1.5rem; border-radius: 1rem; box-shadow: 0 4px 20px rgba(0,0,0,0.05); border: 1px solid rgba(0,0,0,0.05); height: 100%;">
            <span style="font-size: 2.5rem;">📊</span>
            <h4 style="margin-top: 0.5rem;">Analytics & Reporting</h4>
            <p style="color: #64748B; font-size: 0.9rem; line-height: 1.6;">Interactive charts, quality score, AI insights, and PDF reports.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Tech Stack & About
    st.markdown("---")
    st.markdown("### 🛠️ Tech Stack")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: #F8FAFC; border-radius: 0.75rem;">
            <span style="font-size: 2rem;">🐍</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 600;">Python</p>
            <p style="font-size: 0.75rem; color: #64748B; margin: 0;">Backend Logic</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: #F8FAFC; border-radius: 0.75rem;">
            <span style="font-size: 2rem;">📊</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 600;">Streamlit</p>
            <p style="font-size: 0.75rem; color: #64748B; margin: 0;">Frontend & UI</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: #F8FAFC; border-radius: 0.75rem;">
            <span style="font-size: 2rem;">📈</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 600;">Plotly</p>
            <p style="font-size: 0.75rem; color: #64748B; margin: 0;">Interactive Charts</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: #F8FAFC; border-radius: 0.75rem;">
            <span style="font-size: 2rem;">📄</span>
            <p style="margin: 0.5rem 0 0 0; font-weight: 600;">ReportLab</p>
            <p style="font-size: 0.75rem; color: #64748B; margin: 0;">PDF Reports</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("""
    <div class="app-footer">
        <p>© 2024 Transaction Data Validation Platform | Built with ❤️ using Streamlit</p>
        <p>
            <a href="#" target="_blank">GitHub</a> • 
            <a href="#" target="_blank">Documentation</a> • 
            <a href="#" target="_blank">Deployment</a>
        </p>
        <p style="font-size: 0.75rem; color: #94A3B8;">v2.0 - Enterprise Data Quality Platform</p>
    </div>
    """, unsafe_allow_html=True)

elif page == "📁 Upload Dataset":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h2 style="font-size:2rem;font-weight:700;color:#0F172A;">📁 Upload Dataset</h2>
        <p style="color:#64748B;">Upload your CSV file to begin validation and processing.</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        help="Upload a CSV file with transaction data",
        label_visibility="collapsed"
    )
    
    if uploaded_file is not None:
        try:
            uploaded_file.seek(0, 2)
            file_size = uploaded_file.tell()
            uploaded_file.seek(0)
            st.session_state.uploaded_file_size = file_size
            
            df = pd.read_csv(uploaded_file)
            st.session_state.df = df
            st.session_state.uploaded_file = uploaded_file.name
            
            st.success(f"✅ File '{uploaded_file.name}' uploaded successfully!")
            
            display_file_info(df, uploaded_file.name)
            
            with st.spinner("Validating dataset..."):
                validated_df, invalid_df = validate_dataset(df)
                st.session_state.validated_df = validated_df
                st.session_state.invalid_df = invalid_df
            
            display_validation_summary(validated_df)
            
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
    
    else:
        if st.session_state.df is not None and st.session_state.uploaded_file is not None:
            st.info(f"📄 Current file: **{st.session_state.uploaded_file}**")
            
            if st.button("🔄 Re-validate Dataset", use_container_width=True):
                with st.spinner("Re-validating..."):
                    validated_df, invalid_df = validate_dataset(st.session_state.df)
                    st.session_state.validated_df = validated_df
                    st.session_state.invalid_df = invalid_df
                    display_validation_summary(validated_df)
                    st.rerun()
        else:
            st.markdown("""
            <div class="upload-zone">
                <span class="upload-icon">📤</span>
                <h3 class="upload-title">Drop your CSV file here</h3>
                <p class="upload-subtitle">or click the button above to browse</p>
                <p style="color:#94A3B8;font-size:0.8rem;margin-top:1rem;">Supported format: CSV • Max size: 200MB</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("📊 Load Sample Data", use_container_width=True):
                sample_df = load_sample_data()
                st.session_state.df = sample_df
                st.session_state.uploaded_file = "sample_data.csv"
                st.success("✅ Sample data loaded successfully!")
                st.rerun()

elif page == "📊 Validation Summary":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h2 style="font-size:2rem;font-weight:700;color:#0F172A;">📊 Validation Summary</h2>
        <p style="color:#64748B;">Comprehensive overview of your data validation results.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.validated_df is not None:
        display_validation_summary(st.session_state.validated_df)
    else:
        st.warning("⚠️ No data available. Please upload a dataset first.")

elif page == "📋 Invalid Records":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h2 style="font-size:2rem;font-weight:700;color:#0F172A;">📋 Invalid Records</h2>
        <p style="color:#64748B;">Review and analyze records that failed validation.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.invalid_df is not None:
        display_invalid_records(st.session_state.invalid_df)
    else:
        st.warning("⚠️ No data available. Please upload and validate a dataset first.")

elif page == "🧹 Data Cleaning":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h2 style="font-size:2rem;font-weight:700;color:#0F172A;">🧹 Data Cleaning</h2>
        <p style="color:#64748B;">Clean your dataset by removing invalid records and duplicates.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.validated_df is not None:
        cleaner = DataCleaner()
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div style="background:#F8FAFC;padding:1.5rem;border-radius:0.75rem;text-align:center;border:1px solid #E2E8F0;">
                <div style="font-size:2rem;font-weight:700;color:#0F172A;">{len(st.session_state.validated_df):,}</div>
                <div style="color:#64748B;">Original Records</div>
            </div>
            """, unsafe_allow_html=True)
        
        if st.button("🧹 Run Data Cleaning", use_container_width=True):
            with st.spinner("Cleaning data..."):
                cleaned_df, removed_count = cleaner.clean_data(st.session_state.validated_df)
                st.session_state.cleaned_df = cleaned_df
                
                with col2:
                    st.markdown(f"""
                    <div style="background:#DCFCE7;padding:1.5rem;border-radius:0.75rem;text-align:center;border:2px solid #22C55E;">
                        <div style="font-size:2rem;font-weight:700;color:#166534;">{len(cleaned_df):,}</div>
                        <div style="color:#166534;">Cleaned Records</div>
                        <div style="font-size:0.875rem;color:#166534;">🗑️ {removed_count} records removed</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.success(f"✅ Data cleaning complete! {removed_count} records removed.")
                st.rerun()
        
        if st.session_state.cleaned_df is not None:
            st.markdown("---")
            st.markdown("### 📋 Cleaned Data Preview")
            st.dataframe(st.session_state.cleaned_df.head(10), use_container_width=True)
            
            original = len(st.session_state.validated_df)
            cleaned = len(st.session_state.cleaned_df)
            progress = (cleaned / original) * 100 if original > 0 else 0
            
            st.markdown(f"""
            <div>
                <div style="display:flex;justify-content:space-between;font-size:0.875rem;color:#64748B;">
                    <span>Data Quality: {progress:.1f}%</span>
                    <span>{cleaned} / {original} records</span>
                </div>
                <div class="custom-progress">
                    <div class="custom-progress-bar" style="width:{progress}%;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.warning("⚠️ No data available. Please upload and validate a dataset first.")

elif page == "📥 Downloads":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h2 style="font-size:2rem;font-weight:700;color:#0F172A;">📥 Downloads</h2>
        <p style="color:#64748B;">Download your processed data in CSV format.</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.cleaned_df is not None:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            <div class="download-card">
                <span class="download-icon">✅</span>
                <h4>Cleaned Dataset</h4>
                <p style="color:#64748B;font-size:0.85rem;">Download the fully cleaned and validated dataset.</p>
            </div>
            """, unsafe_allow_html=True)
            
            csv = st.session_state.cleaned_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Cleaned CSV",
                data=csv,
                file_name="cleaned_transactions.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            st.markdown("""
            <div class="download-card">
                <span class="download-icon">📋</span>
                <h4>Invalid Records</h4>
                <p style="color:#64748B;font-size:0.85rem;">Download all records that failed validation.</p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.session_state.invalid_df is not None and len(st.session_state.invalid_df) > 0:
                csv = st.session_state.invalid_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download Invalid CSV",
                    data=csv,
                    file_name="invalid_records.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            else:
                st.info("No invalid records to download.")
    else:
        st.warning("⚠️ No processed data available. Please clean your dataset first.")

elif page == "🔪 File Chunking":
    st.markdown("""
    <div style="margin-bottom:2rem;">
        <h2 style="font-size:2rem;font-weight:700;color:#0F172A;">🔪 File Chunking</h2>
        <p style="color:#64748B;">Split large datasets into smaller, manageable chunks.</p>
    </div>
    """, unsafe_allow_html=True)
    
    split_df = st.session_state.cleaned_df if st.session_state.cleaned_df is not None else st.session_state.df
    
    if split_df is not None and len(split_df) > 0:
        st.info(f"📊 Dataset size: {len(split_df):,} rows")
        
        chunk_size = st.slider(
            "Rows per chunk",
            min_value=100,
            max_value=50000,
            value=CHUNK_SIZE,
            step=1000
        )
        
        chunker = DataChunker(chunk_size=chunk_size)
        chunks = chunker.split_dataframe(split_df)
        
        st.markdown(f"""
        <div style="background:#F8FAFC;padding:1rem;border-radius:0.75rem;margin:1rem 0;border:1px solid #E2E8F0;">
            <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;">
                <span>📦 Total Chunks: <strong>{len(chunks)}</strong></span>
                <span>📏 Rows per chunk: <strong>{chunk_size:,}</strong></span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("📦 Generate All Chunks", use_container_width=True):
            for i, chunk in enumerate(chunks, 1):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"""
                    <div style="background:white;padding:0.75rem 1rem;border-radius:0.5rem;border:1px solid #E2E8F0;">
                        <span>📄 Chunk {i}</span>
                        <span style="margin-left:1rem;color:#64748B;font-size:0.875rem;">{len(chunk):,} rows</span>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    csv = chunk.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="⬇️ Download",
                        data=csv,
                        file_name=f"chunk_{i}.csv",
                        mime="text/csv",
                        key=f"chunk_{i}",
                        use_container_width=True
                    )
    else:
        st.warning("⚠️ No data available for splitting. Please upload or clean data first.")

st.markdown('</div>', unsafe_allow_html=True)

# Floating Action Button
st.markdown("""
<button class="fab" onclick="window.scrollTo({top: 0, behavior: 'smooth'})">
    ↑
</button>
""", unsafe_allow_html=True)