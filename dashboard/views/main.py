import streamlit as st
import time
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
from dashboard.state import fetch_data_safe, logout_user, ConnectionStatus

def create_trend_chart(df, metric_col, title, threshold_critical, threshold_warning, unit):
    fig = go.Figure()
    # 1. Critical Zone (Red)
    fig.add_hrect(y0=threshold_critical, y1=threshold_critical*1.5, fillcolor="rgba(220, 53, 69, 0.1)", line_width=0, annotation_text="CRITICAL", annotation_position="top right")
    fig.add_hline(y=threshold_critical, line_dash="dash", line_color="#dc3545")
    # 2. Warning Zone (Amber)
    fig.add_hrect(y0=threshold_warning, y1=threshold_critical, fillcolor="rgba(255, 193, 7, 0.1)", line_width=0)
    # 3. Data Line
    fig.add_trace(go.Scatter(x=df['timestamp'], y=df[metric_col], mode='lines', line=dict(color='#0078d4', width=2), name=title))

    fig.update_layout(
        title=dict(text=f"{title} ({unit})", font=dict(size=14, color="#a0a0a0")),
        template="plotly_dark", height=220, margin=dict(l=40, r=20, t=40, b=20),
        xaxis=dict(showgrid=False, title=None), yaxis=dict(showgrid=True, gridcolor='#2d3035', zeroline=False),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', showlegend=False
    )
    return fig

def render_dashboard():
    """Renders the Main Dashboard UI."""
    if not st.session_state.authenticated:
        return
    
    # --- Sidebar (STRICTLY INSIDE DASHBOARD) ---
    st.sidebar.title("Fleet Command")
    st.sidebar.markdown(f"User: **{st.session_state.username}**")
    st.sidebar.markdown(f"Role: **{st.session_state.role}**")
    
    if st.sidebar.button("Logout"):
        logout_user()

    st.sidebar.markdown("---")
    
    # Connection Indicator
    status = st.session_state.connection_status
    if status == ConnectionStatus.CONNECTED:
        st.sidebar.markdown("SYSTEM: **🟢 ONLINE**")
    elif status == ConnectionStatus.CONNECTING:
        st.sidebar.markdown("SYSTEM: **🟡 CONNECTING...**")
    elif status == ConnectionStatus.DISCONNECTED:
        st.sidebar.markdown("SYSTEM: **🔴 OFFLINE**")
        
    st.sidebar.markdown(f"UTC: `{datetime.utcnow().strftime('%H:%M:%S')}`")
    st.sidebar.markdown("---")
    page = st.sidebar.radio("Navigation", ["Fleet Overview", "Asset Monitor", "Incidents", "Reports"])
    st.sidebar.markdown("---")

    # --- Top Bar ---
    col_h1, col_h2, col_h3 = st.columns([6, 2, 2])
    with col_h1:
        st.markdown("## 🚆 Railway Fleet Condition Monitor")
    
    # --- Data Fetch with State Machine ---
    data = fetch_data_safe()
    
    # Handle Connection States for Main View
    if st.session_state.connection_status == ConnectionStatus.CONNECTING:
        st.info("🛰️ Established secure link to Fleet Server... Standby.")
        time.sleep(1) 
        st.rerun()
        return

    if st.session_state.connection_status == ConnectionStatus.DISCONNECTED:
        st.error("⚠️ DATA LINK LOST. Attempting to reconnect...")
        time.sleep(2)
        st.rerun()
        return

    machines = []
    if data:
        machines = list(data.get("latest_readings", {}).keys())

    # --- KPI Summary ---
    st.markdown("#### Fleet KPI Summary")
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown("""<div class="metric-card accent-normal"><span class="metric-label">Total Assets Monitored</span><span class="metric-value">1,420</span><span class="metric-context" style="color:#28a745;">▲ 12 Added</span></div>""", unsafe_allow_html=True)
    k2.markdown("""<div class="metric-card accent-warning"><span class="metric-label">Assets at Risk</span><span class="metric-value" style="color:#ffc107;">3</span><span class="metric-context">Attention Needed</span></div>""", unsafe_allow_html=True)
    k3.markdown("""<div class="metric-card accent-critical"><span class="metric-label">Critical Failures (24h)</span><span class="metric-value" style="color:#dc3545;">1</span><span class="metric-context">Requires Action</span></div>""", unsafe_allow_html=True)
    k4.markdown("""<div class="metric-card"><span class="metric-label">Mean Time To Failure</span><span class="metric-value">468h</span><span class="metric-context" style="color:#28a745;">▲ 2% vs Avg</span></div>""", unsafe_allow_html=True)
    st.markdown("---")

    # --- Asset Detail View ---
    c_list, c_detail = st.columns([1, 4])
    
    with c_list:
        st.markdown("#### Select Asset")
        if machines:
            selected_machine = st.selectbox("Asset ID", machines, label_visibility="collapsed")
            st.markdown(f"**Viewing:** `{selected_machine}`")
        else:
            selected_machine = None
            st.info("No active assets reporting.")

    with c_detail:
        if not selected_machine:
             return
        
        latest = data.get("latest_readings", {})
        alerts = data.get("alerts", [])
        reading = latest.get(selected_machine, {})
        
        severity_class = "" 
        status_text = "NORMAL"
        rec_action = "ROUTINE MONITORING"
        action_color = "#28a745"
        
        # Check active alerts
        machine_alerts = [a for a in alerts if a['machine_id'] == selected_machine]
        if machine_alerts:
            last_alert = machine_alerts[0]
            try:
                t_diff = (datetime.now() - datetime.fromisoformat(last_alert['timestamp'])).total_seconds()
                if t_diff < 15: # Active
                    if last_alert['severity'] == "Critical":
                        severity_class = "critical"
                        status_text = "CRITICAL FAILURE"
                        rec_action = "⛔ STOP TRAIN IMMEDIATELY"
                        action_color = "#dc3545"
                    elif last_alert['severity'] == "Warning":
                        severity_class = "warning"
                        status_text = "WARNING"
                        rec_action = "⚠️ INSPECT AT NEXT HALT"
                        action_color = "#ffc107"
            except Exception:
                pass

        st.markdown(f"""
        <div class="emergency-banner {severity_class}">
            <div>
                <h2 style="margin:0; font-size:1.8rem;">{selected_machine}</h2>
                <span style="color:#a0a0a0; font-size:0.9rem;">Subsystem: Axle-Box Bearing</span>
            </div>
            <div style="text-align:right;">
                <div class="action-header" style="color:{action_color}">{status_text}</div>
                <div class="action-instruction" style="color:{action_color}; margin-top:5px;">
                    {rec_action}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Update History
        temp = reading.get('bearing_temp', 0.0) if reading else 0.0
        vib = reading.get('vibration_g', 0.0) if reading else 0.0
        
        # Guard against duplicate history in same second (simplistic check)
        # or just append. List pop handles size.
        st.session_state.history.append({
            "timestamp": pd.to_datetime(datetime.now()), 
            "machine_id": selected_machine,
            "bearing_temp": temp,
            "vibration_g": vib
        })
        if len(st.session_state.history) > 200:
            st.session_state.history.pop(0)

        df_hist = pd.DataFrame(st.session_state.history)
        df_asset = df_hist[df_hist['machine_id'] == selected_machine]
        
        with st.container():
            cht1, cht2 = st.columns(2)
            with cht1:
                st.markdown(f"**Bearing Temperature**")
                if not df_asset.empty:
                    fig_t = create_trend_chart(df_asset, 'bearing_temp', "Temperature", 90.0, 70.0, "°C")
                    st.plotly_chart(fig_t, use_container_width=True, key=f"t_{time.time()}")
            
            with cht2:
                st.markdown(f"**Vibration Intensity**")
                if not df_asset.empty:
                    fig_v = create_trend_chart(df_asset, 'vibration_g', "Vibration", 2.0, 1.0, "g")
                    st.plotly_chart(fig_v, use_container_width=True, key=f"v_{time.time()}")

        st.markdown("#### Recent Incidents & Alerts")
        if alerts:
            df_alerts = pd.DataFrame(alerts)
            if not df_alerts.empty:
                df_show = df_alerts[['timestamp', 'machine_id', 'severity', 'metric', 'value']].copy()
                df_show['timestamp'] = pd.to_datetime(df_show['timestamp']).dt.strftime('%H:%M:%S')
                st.dataframe(
                    df_show.style.map(lambda x: 'color: #dc3545; font-weight:bold;' if x == 'Critical' else ('color: #ffc107;' if x == 'Warning' else ''), subset=['severity']),
                    use_container_width=True,
                    height=200,
                    hide_index=True
                )
        else:
            st.caption("No active incidents recorded in current session.")
            
    # Auto-refresh mechanism
    time.sleep(1)
    st.rerun()
