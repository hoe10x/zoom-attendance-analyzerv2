import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import io

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Zoom Attendance Pro", layout="wide")

# --- SESSION STATE ---
if 'history' not in st.session_state:
    st.session_state.history = []
if 'active_view' not in st.session_state:
    st.session_state.active_view = 'input'

# --- HELPER: VIEW CALLBACK ---
def show_report_view():
    st.session_state.active_view = 'report'

# --- CUSTOM CSS ---
st.markdown("""
<style>
    div.stButton > button {
        width: 100%;
        border-radius: 8px;
        font-weight: 600;
        height: 2.5em;
    }
    div.block-container {
        padding-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

st.title("📊 Zoom Attendance Analyzer")

# --- TIMESTAMP DATABASE (RENAMED WITH START TIMES) ---
TIMESTAMP_LIBRARY = {
    "L1": {
        "AI UAE (20:30 Start)": "20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30, 21:40, 21:50, 22:00, 22:15, 22:20, 22:30, 22:40, 22:50, 23:00, 23:10, 23:20",
        "AI UAE (21:20 Start)": "21:20, 21:30, 21:40, 21:50, 22:00, 22:10, 22:20, 22:30, 22:45, 23:00, 23:15, 23:30, 23:45, 23:48, 00:00, 00:15, 00:20",
        "AI UAE (12:20 Start)": "12:20, 12:30, 12:35, 12:40, 12:45, 13:00, 13:10, 13:15, 13:30, 13:45, 13:55, 14:00, 14:15, 14:30, 14:45, 14:50, 15:00, 15:15",
        
        "AI (18:50 Start)": "18:50, 19:00, 19:05, 19:10, 19:15, 19:20, 19:25, 19:30, 19:45, 20:00, 20:15, 20:20, 20:30, 20:45, 20:55, 21:00, 21:15, 21:20, 21:30, 21:38, 21:50, 22:00, 22:05, 22:10, 22:15, 22:20, 22:25, 22:30",
        "AI (10:50 Start)": "10:50, 11:00, 11:05, 11:10, 11:15, 11:30, 11:40, 11:45, 12:00, 12:15, 12:25, 12:30, 12:45, 13:00, 13:15, 13:25, 13:32, 13:38, 13:45, 13:50, 14:00, 14:10, 14:15, 14:20, 14:25, 14:30, 14:35, 14:40",
        
        "OM Excel (18:50 Start)": "18:50, 19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:10, 21:20, 21:30, 21:42, 21:50, 22:00, 22:15, 22:25, 22:30",
        "OM Excel (10:50 Start)": "10:50, 11:00, 11:05, 11:10, 11:15, 11:30, 11:35, 11:40, 11:45, 11:55, 12:00, 12:15, 12:30, 12:45, 13:00, 13:15, 13:20, 13:30, 13:42, 13:50, 14:00, 14:05, 14:15, 14:25, 14:30",
        
        "Power BI (18:50 Start)": "18:50, 19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:48, 22:00, 22:15, 22:30",
        "Power BI (10:50 Start)": "10:50, 11:00, 11:05, 11:10, 11:15, 11:30, 11:35, 11:45, 12:00, 12:15, 12:25, 12:30, 12:45, 13:00, 13:15, 13:20, 13:30, 13:40, 13:45, 13:48, 13:55, 14:00, 14:10, 14:15, 14:25, 14:30",
        
        "Dr. Finance (18:50 Start)": "18:50, 19:00, 19:05, 19:10, 19:15, 19:25, 19:30, 19:45, 20:00, 20:15, 20:30, 20:40, 20:45, 21:00, 21:10, 21:15, 21:20, 21:25, 21:30, 21:35, 21:40, 21:43, 21:50, 22:00, 22:15, 22:30",
        "Dr. Finance (10:50 Start)": "10:50, 10:55, 11:00, 11:05, 11:10, 11:15, 11:20, 11:25, 11:30, 11:40, 11:45, 11:50, 12:00, 12:15, 12:30, 12:35, 12:45, 13:00, 13:15, 13:30, 13:42, 13:45, 14:00, 14:10, 14:15, 14:20, 14:25",
        
        "Python (18:45 Start)": "18:45, 18:50, 19:00, 19:10, 19:20, 19:30, 19:45, 20:00, 20:15, 20:18, 20:30, 20:45, 20:54, 21:00, 21:15, 21:30, 21:41, 21:50, 22:00, 22:10, 22:15, 22:20, 22:27",
        "Python (10:50 Start)": "10:50, 10:55, 11:00, 11:05, 11:10, 11:15, 11:20, 11:25, 11:30, 11:35, 11:40, 11:45, 11:50, 11:55, 12:00, 12:15, 12:30, 12:37, 12:45, 12:55, 13:05, 13:10, 13:15, 13:20, 13:30, 13:35, 13:41, 13:50, 14:00, 14:05, 14:10, 14:15, 14:20",
        
        "SQL (18:50 Start)": "18:50, 18:55, 19:00, 19:10, 19:20, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 20:54, 21:00, 21:10, 21:20, 21:30, 21:40, 21:49, 22:00, 22:10, 22:23",
        "SQL (10:50 Start)": "10:50, 10:55, 11:00, 11:05, 11:10, 11:15, 11:20, 11:25, 11:30, 11:35, 11:40, 11:45, 11:50, 11:55, 12:00, 12:15, 12:30, 12:45, 13:00, 13:05, 13:15, 13:20, 13:25, 13:30, 13:35, 13:40, 13:45, 13:49, 14:00, 14:05, 14:10, 14:15, 14:20, 14:23, 14:30",
        
        "SMAI (18:25 Start)": "18:25, 18:30, 18:45, 19:00, 19:15, 19:18, 19:30, 19:45, 19:54, 20:00, 20:15, 20:30, 20:45, 20:50, 20:55, 21:00, 21:05, 21:10, 21:15, 21:30, 21:45, 22:00, 22:05, 22:10, 22:15, 22:25",
        "SMAI (10:50 Start)": "10:50, 11:00, 11:05, 11:10, 11:15, 11:20, 11:25, 11:30, 11:35, 11:45, 12:00, 12:15, 12:18, 12:30, 12:45, 12:54, 13:00, 13:15, 13:30, 13:37, 13:40, 13:50, 13:55, 14:00, 14:05, 14:10, 14:15, 14:20, 14:30, 14:35, 14:40, 14:50, 15:00, 15:05, 15:10, 15:15, 15:20",
        
        "ProfitUni (10:50 Start)": "10:50, 11:00, 11:05, 11:10, 11:15, 11:20, 11:30, 11:40, 11:45, 12:00, 12:15, 12:30, 12:40, 12:45, 13:00, 13:04, 13:15, 13:20, 13:23, 13:30, 13:45, 14:00, 14:15, 14:30, 14:45, 15:00, 15:15, 15:30",
        "ProfitUni (19:00 Start)": "19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00, 22:15, 22:30, 22:45",
        "ProfitUni (20:00 Start)": "20:00, 20:05, 20:10, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00",
        
        "Tech Gurukul (10:50 Start)": "10:50, 10:55, 11:00, 11:05, 11:10, 11:15, 11:25, 11:30, 11:40, 11:45, 12:00, 12:15, 12:30, 12:35, 12:44, 12:45, 12:48, 12:57, 13:00, 13:15, 13:17, 13:30, 13:42, 13:45, 13:55, 14:00, 14:07, 14:15, 14:30, 14:45, 15:00",
        "Tech Gurukul (19:00 Start)": "19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00, 22:15",
        "Tech Gurukul (20:00 Start)": "20:00, 20:05, 20:10, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00"
    },
    
    "L2": {
        "Q/A (19:30 Start)": "19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00",
        "Q/A (18:00 Start)": "18:00, 18:15, 18:30, 18:45, 19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00",
        "Q/A (18:30 Start)": "18:30, 18:45, 19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30",
        "Intro (19:30 Start)": "19:30, 19:40, 19:50, 20:00, 20:10, 20:20, 20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30, 21:40, 21:50, 22:00, 22:10, 22:20",
        "Intro (20:00 Start)": "20:00, 20:10, 20:20, 20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30, 21:40, 21:50",
        "Intro (21:00 Start)": "21:00, 21:10, 21:20, 21:30, 21:40, 21:50, 22:00, 22:10, 22:20, 22:30, 23:30, 23:45, 00:00",
        "Weekly (19:30 Start)": "19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00, 22:15, 22:30",
        "Weekly (19:00 Start)": "19:00, 19:15, 19:30, 19:45, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00, 22:15, 22:20",
        "Weekly (11:00 Start)": "11:00, 11:15, 11:30, 11:45, 12:00, 12:15, 12:30, 12:45, 13:00, 13:15, 13:30, 13:45, 14:00, 14:15, 14:30, 14:45, 15:00, 15:15, 15:30",
        "Weekly (23:30 Start)": "23:30, 23:45, 00:00, 00:15, 00:30, 00:45, 01:00, 01:15, 01:30, 01:45, 02:00, 02:15, 02:30",
        "Weekly (04:30 Start)": "04:30, 04:45, 05:00, 05:15, 05:30, 05:45, 06:00, 06:15, 06:30, 06:45, 07:00, 07:15, 07:30, 07:45, 08:00"
    },
    
    "L3": {
        "FFA (10:50 Start)": "10:50, 10:55, 11:00, 11:05, 11:10, 11:15, 11:20, 11:25, 11:30, 11:40, 11:50, 12:00, 12:10, 12:20, 12:30, 12:40, 12:50, 13:00, 13:10, 13:20, 13:30, 13:45, 14:00, 14:15, 14:30, 14:45",
        "FFA (18:50 Start)": "18:50, 18:55, 19:00, 19:05, 19:10, 19:15, 19:20, 19:25, 19:30, 19:40, 19:50, 20:00, 20:10, 20:20, 20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30, 21:45, 22:00, 22:15, 22:30",
        "FFA Intro (19:50 Start)": "19:50, 19:55, 20:00, 20:05, 20:10, 20:15, 20:20, 20:25, 20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30",
        "L3PU (20:30 Start)": "20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00, 22:30",
        "L3PU (19:25 Start)": "19:25, 19:30, 19:35, 19:40, 19:45, 19:50, 20:00, 20:15, 20:30, 20:45, 21:00, 21:15, 21:30, 21:45, 22:00, 22:15, 22:30, 22:45, 23:00",
        "LWB-GWM (19:50 Start)": "19:50, 19:55, 20:00, 20:05, 20:10, 20:15, 20:20, 20:25, 20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30, 21:40, 21:50, 22:00, 22:10, 22:20, 22:30, 22:45",
        "LWB-GWM (18:50 Start)": "18:50, 19:00, 19:10, 19:20, 19:30, 19:40, 19:50, 20:00, 20:10, 20:20, 20:30, 20:40, 20:50, 21:00, 21:10, 21:20, 21:30, 21:40"
    }
}

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("1. Actions")
    
    # 2x2 GRID FOR CONTROLS
    c1, c2 = st.columns(2)
    with c1:
        btn_run = st.button("🚀 Run")
        btn_history = st.button("📜 History")
    with c2:
        btn_rerun = st.button("🔄 Rerun")
        btn_clear = st.button("❌ Clear") 

    st.write("---")
    
    # HISTORY SELECTOR
    selected_index = 0
    if st.session_state.history:
        report_names = [f"{i+1}. {r['name']}" for i, r in enumerate(st.session_state.history)]
        
        selected_report_name = st.selectbox(
            "🗂️ Select Report to View", 
            report_names, 
            index=0,
            on_change=show_report_view 
        )
        selected_index = int(selected_report_name.split('.')[0]) - 1
        st.write("---")

    st.header("2. Input")
    uploaded_file = st.file_uploader("Upload Zoom CSV", type=["csv"])
    
    st.write("---")
    st.header("3. Settings")
    
    # --- LEVEL 1 DROPDOWN: CATEGORY ---
    category_options = ["Custom / Manual"] + list(TIMESTAMP_LIBRARY.keys())
    selected_category = st.selectbox("Category", options=category_options, index=1)
    
    # --- LEVEL 2 DROPDOWN: SET ---
    initial_value = ""
    if selected_category != "Custom / Manual":
        set_options = list(TIMESTAMP_LIBRARY[selected_category].keys())
        selected_set = st.selectbox("Select Timestamp Set", options=set_options)
        initial_value = TIMESTAMP_LIBRARY[selected_category][selected_set]
    
    time_input = st.text_area(
        "Timestamps (HH:MM)", 
        value=initial_value, 
        height=150,
        placeholder="Select a set or type custom times (e.g., 19:00, 19:15)..."
    )
    
    if time_input.strip():
        checkpoints = [t.strip() for t in time_input.split(',') if t.strip()]
    else:
        checkpoints = []

    search_window = st.slider(
        "Peak Search Window (Min)", 
        min_value=0, max_value=5, value=2,
        help="Checks a 2-minute window (e.g., 7:00-7:02)."
    )

# --- BUTTON LOGIC ---

# 1. CLEAR
if btn_clear:
    st.session_state.active_view = 'input'
    st.rerun()

# 2. HISTORY
if btn_history:
    st.session_state.active_view = 'history_summary'

# --- PROCESSING LOGIC ---
def process_file(file, window, timestamps):
    try:
        if not timestamps: return None, 0, "Please select timestamps."
        
        file.seek(0)
        df_raw = pd.read_csv(file, header=None, names=list(range(50)))
        
        best_header_idx = 0
        max_cols = 0
        for i, row in df_raw.iterrows():
            row_str = row.astype(str).str.cat(sep=' ')
            if "Join Time" in row_str:
                count = row.count()
                if count > max_cols:
                    max_cols = count
                    best_header_idx = i
        
        file.seek(0)
        df = pd.read_csv(file, header=best_header_idx, index_col=False)
        df.columns = [str(c).strip() for c in df.columns]
        
        if 'Join Time' in df.columns and 'Leave Time' in df.columns:
            df['Join Time'] = pd.to_datetime(df['Join Time'], errors='coerce')
            df['Leave Time'] = pd.to_datetime(df['Leave Time'], errors='coerce')
            df.dropna(subset=['Join Time', 'Leave Time'], inplace=True)
            
            if df.empty: return None, 0, "No valid dates found."
            
            unique_count = len(df)
            results = []
            base_date = df['Join Time'].iloc[0].date()
            
            for i, time_str in enumerate(timestamps):
                try:
                    if ':' not in time_str: continue
                    target_time = datetime.strptime(time_str, "%H:%M").time()
                    start_dt = datetime.combine(base_date, target_time)
                    
                    first_join = df['Join Time'].min()
                    if start_dt < first_join - timedelta(hours=4): 
                        start_dt += timedelta(days=1)
                        
                    end_dt = start_dt + timedelta(minutes=window)
                    
                    max_count = 0
                    current_check = start_dt
                    while current_check <= end_dt:
                        count = df[
                            (df['Join Time'] <= current_check) & 
                            (df['Leave Time'] > current_check)
                        ].shape[0]
                        if count > max_count: max_count = count
                        current_check += timedelta(seconds=15)
                    
                    results.append({'#': i+1, 'Time': time_str, 'Attendees': max_count})
                except: pass
            
            return pd.DataFrame(results), unique_count, None
        else:
            return None, 0, "Columns 'Join Time' not found."
    except Exception as e:
        return None, 0, str(e)

# --- RUN / RERUN HANDLER ---
if (btn_run or btn_rerun) and uploaded_file is not None:
    res_df, unique_students, error = process_file(uploaded_file, search_window, checkpoints)
    
    if error:
        st.error(f"Error: {error}")
    else:
        timestamp = datetime.now().strftime('%H:%M:%S')
        report_name = f"{uploaded_file.name} ({timestamp})"
        
        st.session_state.history.insert(0, {
            'name': report_name, 
            'data': res_df,
            'unique': unique_students
        })
        st.session_state.active_view = 'report' 
        st.rerun()

elif (btn_run or btn_rerun) and uploaded_file is None:
    st.warning("⚠️ Please upload a CSV file first.")


# ==========================
#     VIEW MANAGER
# ==========================

# 1. HISTORY SUMMARY DASHBOARD
if st.session_state.active_view == 'history_summary':
    
    col_back, col_title = st.columns([1, 5])
    with col_back:
        if st.button("⬅️ Back"):
            st.session_state.active_view = 'input'
            st.rerun()
    with col_title:
        st.subheader("📜 Report History")

    if st.session_state.history:
        if st.button("🗑️ Delete All History", type="primary"):
            st.session_state.history = []
            st.rerun()

        summary_data = []
        for i, item in enumerate(st.session_state.history):
            peak = item['data']['Attendees'].max() if not item['data'].empty else 0
            summary_data.append({
                "Index": i + 1,
                "Report Name": item['name'],
                "Unique Students": item['unique'],
                "Peak Count": peak
            })
        
        st.dataframe(pd.DataFrame(summary_data), use_container_width=True, hide_index=True)
    else:
        st.info("No history yet. Run a report to see it here.")


# 2. REPORT DETAILS
elif st.session_state.active_view == 'report':
    
    if st.session_state.history:
        current_report = st.session_state.history[selected_index]
        data = current_report['data']
        unique_total = current_report['unique']
        name = current_report['name']
        
        st.subheader(f"📌 {name}")
        
        if not data.empty:
            peak = data['Attendees'].max()
        else:
            peak = 0
            
        col_m1, col_m2, col_m3 = st.columns(3)
        col_m1.metric("Total Unique Students", f"{unique_total:,}")
        col_m2.metric("Peak Attendance", f"{peak:,}")
        col_m3.metric("Timestamps Checked", f"{len(data)}")
        
        st.divider()
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.subheader("📈 Attendance Trend")
            if not data.empty:
                st.bar_chart(data.set_index('Time')['Attendees'], color="#4CAF50")
        
        with col2:
            st.subheader("📋 Data Table")
            st.dataframe(data, use_container_width=True, height=400, hide_index=True)
            
            csv = data.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"zoom_report_{selected_index+1}.csv",
                mime="text/csv",
                use_container_width=True
            )
    else:
        st.session_state.active_view = 'input'
        st.rerun()

# 3. INPUT
else:
    st.info("👈 Upload your Zoom file and click **'🚀 Run'** to start.")