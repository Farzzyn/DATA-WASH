import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
import io

# set page configuration
st.set_page_config(
    page_title="Data Cleaning & EDA Tool",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .main {
        background-color: #f5f5f5;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 24px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    h1 {
        color: #2c3e50;
        font-family: 'Helvetica', sans-serif;
    }
    h2, h3 {
        color: #34495e;
    }
    .stSidebar {
        background-color: #2c3e50;
        color: white;
    }
    .css-1d391kg {
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Session State Management
if 'df' not in st.session_state:
    st.session_state.df = None
if 'file_name' not in st.session_state:
    st.session_state.file_name = None

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Data Ingestion", "Data Cleaning", "EDA Suite", "Export"])

st.sidebar.markdown("---")
st.sidebar.info("Upload your dataset to get started!")

# ----------------- MODULE 1: DATA INGESTION -----------------
if page == "Data Ingestion":
    st.title("📂 Data Ingestion")
    st.markdown("Upload your dataset (CSV or Excel) to begin the analysis.")

    uploaded_file = st.file_uploader("Upload a file", type=["csv", "xlsx"])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            st.session_state.df = df
            st.session_state.file_name = uploaded_file.name
            st.success("File uploaded successfully!")
            
            st.subheader("📊 Dataset Overview")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.info(f"**Rows:** {df.shape[0]}")
            with col2:
                st.info(f"**Columns:** {df.shape[1]}")
            with col3:
                mem_usage = df.memory_usage(deep=True).sum() / 1024**2
                st.info(f"**Memory Usage:** {mem_usage:.2f} MB")

            st.subheader("👀 Data Preview")
            st.dataframe(df.head())

            st.subheader("ℹ️ Column Information")
            buffer = io.StringIO()
            df.info(buf=buffer)
            s = buffer.getvalue()
            st.text(s)
            
        except Exception as e:
            st.error(f"Error loading file: {e}")
    
    elif st.session_state.df is not None:
        st.info(f"Current loaded file: {st.session_state.file_name}")
        st.dataframe(st.session_state.df.head())

# ----------------- MODULE 2: DATA CLEANING -----------------
elif page == "Data Cleaning":
    st.title("🧹 Data Cleaning Suite")
    
    if st.session_state.df is None:
        st.warning("Please upload a dataset in the 'Data Ingestion' module first.")
    else:
        df = st.session_state.df.copy() # Work on a copy initially
        
        tab1, tab2, tab3, tab4 = st.tabs(["Missing Values", "Duplicates", "Data Types", "Text Standardization"])
        
        # --- Missing Values ---
        with tab1:
            st.subheader("Handle Missing Values")
            missing_data = df.isnull().sum()
            if missing_data.sum() > 0:
                st.write("Missing values per column:")
                st.bar_chart(missing_data[missing_data > 0])
                
                col_to_clean = st.selectbox("Select Column to Clean", df.columns[df.isnull().any()])
                
                if col_to_clean:
                    method = st.radio("Imputation Method", ["Drop Rows", "Fill with Mean", "Fill with Median", "Fill with Mode", "Fill with Constant"])
                    
                    if st.button("Apply Missing Value Fix"):
                        if method == "Drop Rows":
                            df = df.dropna(subset=[col_to_clean])
                        elif method == "Fill with Mean" and pd.api.types.is_numeric_dtype(df[col_to_clean]):
                            df[col_to_clean] = df[col_to_clean].fillna(df[col_to_clean].mean())
                        elif method == "Fill with Median" and pd.api.types.is_numeric_dtype(df[col_to_clean]):
                            df[col_to_clean] = df[col_to_clean].fillna(df[col_to_clean].median())
                        elif method == "Fill with Mode":
                            df[col_to_clean] = df[col_to_clean].fillna(df[col_to_clean].mode()[0])
                        elif method == "Fill with Constant":
                           val = st.text_input("Enter value:")
                           if val:
                               df[col_to_clean] = df[col_to_clean].fillna(val)
                        else:
                            st.error("Selected method not applicable for this data type.")
                        
                        st.session_state.df = df
                        st.success(f"Applied {method} to {col_to_clean}. Missing values: {df[col_to_clean].isnull().sum()}")
            else:
                st.success("No missing values found!")

        # --- Duplicates ---
        with tab2:
            st.subheader("Remove Duplicates")
            duplicates = df.duplicated().sum()
            st.write(f"Total duplicate rows: {duplicates}")
            
            if duplicates > 0:
                if st.button("Remove Duplicates"):
                    df = df.drop_duplicates()
                    st.session_state.df = df
                    st.success(f"Removed {duplicates} duplicate rows.")
            else:
                st.info("No duplicates to remove.")

        # --- Data Types ---
        with tab3:
            st.subheader("Change Data Types")
            st.dataframe(df.dtypes.astype(str), height=200)
            
            col_to_change = st.selectbox("Select Column", df.columns)
            new_type = st.selectbox("Select New Type", ["int", "float", "str", "datetime"])
            
            if st.button("Convert Type"):
                try:
                    if new_type == "int":
                        df[col_to_change] = pd.to_numeric(df[col_to_change], errors='coerce').fillna(0).astype('int64')
                    elif new_type == "float":
                        df[col_to_change] = pd.to_numeric(df[col_to_change], errors='coerce')
                    elif new_type == "str":
                        df[col_to_change] = df[col_to_change].astype(str)
                    elif new_type == "datetime":
                        df[col_to_change] = pd.to_datetime(df[col_to_change], errors='coerce')
                    
                    st.session_state.df = df
                    st.success(f"Converted {col_to_change} to {new_type}")
                except Exception as e:
                    st.error(f"Error converting type: {e}")

        # --- Text Standardization ---
        with tab4:
            st.subheader("Standardize Text")
            text_cols = df.select_dtypes(include=['object']).columns
            
            if len(text_cols) > 0:
                col_text = st.selectbox("Select Text Column", text_cols)
                cleaning_options = st.multiselect("Select Operations", ["Lowercase", "Remove Special Characters", "Remove Whitespace"])
                
                if st.button("Apply Text Cleaning"):
                    if "Lowercase" in cleaning_options:
                        df[col_text] = df[col_text].str.lower()
                    if "Remove Whitespace" in cleaning_options:
                        df[col_text] = df[col_text].str.strip()
                    if "Remove Special Characters" in cleaning_options:
                        df[col_text] = df[col_text].str.replace(r'[^\w\s]', '', regex=True)
                    
                    st.session_state.df = df
                    st.success(f"Text cleaned for column: {col_text}")
            else:
                st.info("No text columns available.")

# ----------------- MODULE 3: EDA SUITE -----------------
elif page == "EDA Suite":
    st.title("📈 Exploratory Data Analysis (EDA)")
    
    if st.session_state.df is None:
        st.warning("Please upload a dataset first.")
    else:
        df = st.session_state.df
        
        # Descriptive Statistics
        st.subheader("Descriptive Statistics")
        st.dataframe(df.describe())
        
        col1, col2 = st.columns(2)
        
        # Correlation Heatmap
        with col1:
            st.subheader("Correlation Heatmap")
            numeric_df = df.select_dtypes(include=[np.number])
            if not numeric_df.empty:
                corr = numeric_df.corr()
                fig_corr = px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale='RdBu_r')
                st.plotly_chart(fig_corr, use_container_width=True)
            else:
                st.info("Not enough numeric columns for correlation.")

        # Distribution Plots
        with col2:
            st.subheader("Distribution Plot")
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                dist_col = st.selectbox("Select Column for Distribution", numeric_cols)
                fig_dist = px.histogram(df, x=dist_col, marginal="box", title=f"Distribution of {dist_col}")
                st.plotly_chart(fig_dist, use_container_width=True)
            else:
                st.info("No numeric columns found.")
                
        # Count Plots for Categorical
        st.subheader("Categorical Count Plots")
        cat_cols = df.select_dtypes(include=['object', 'category']).columns
        if len(cat_cols) > 0:
            cat_col = st.selectbox("Select Categorical Feature", cat_cols)
            counts = df[cat_col].value_counts().reset_index()
            counts.columns = [cat_col, 'Count']
            fig_count = px.bar(counts, x=cat_col, y='Count', title=f"Count Plot of {cat_col}")
            st.plotly_chart(fig_count, use_container_width=True)
        else:
            st.info("No categorical columns found.")

# ----------------- MODULE 4: EXPORT -----------------
elif page == "Export":
    st.title("💾 Export Data")
    
    if st.session_state.df is None:
        st.warning("No data to export.")
    else:
        st.success("Your data is ready for export!")
        st.dataframe(st.session_state.df.head())
        
        @st.cache_data
        def convert_df(df):
            return df.to_csv(index=False).encode('utf-8')

        csv = convert_df(st.session_state.df)

        st.download_button(
            label="Download Cleaned CSV",
            data=csv,
            file_name=f"cleaned_{st.session_state.file_name}" if st.session_state.file_name else "cleaned_data.csv",
            mime='text/csv',
        )
