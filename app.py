"""
app.py - Mini Agent Streamlit UI

This is the main application file that provides a web interface for:
1. Uploading player CSV data
2. Previewing the data
3. Running the recommendation engine
4. Viewing results and explanations
5. Writing audit logs

Run with: streamlit run app.py
"""

import streamlit as st
import pandas as pd
from agent_logic import analyze_dataframe, write_audit_log, get_recommendation_summary


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Mini Agent - Player Recommendations",
    page_icon="🎮",
    layout="wide"
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def validate_csv(df: pd.DataFrame) -> tuple[bool, str]:
    """
    Validate that the uploaded CSV has all required columns.

    Required columns:
    - player_id (string)
    - last_purchase_days_ago (int)
    - total_spend (float)
    - sessions_last_7_days (int)

    Args:
        df: The uploaded DataFrame

    Returns:
        Tuple of (is_valid: bool, error_message: str)
    """
    required_columns = [
        'player_id',
        'last_purchase_days_ago',
        'total_spend',
        'sessions_last_7_days'
    ]

    # Check for missing columns
    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        return False, f"Missing required columns: {', '.join(missing)}"

    # Check for valid data types (basic validation)
    try:
        # Try converting to expected types
        df['last_purchase_days_ago'] = df['last_purchase_days_ago'].astype(int)
        df['total_spend'] = df['total_spend'].astype(float)
        df['sessions_last_7_days'] = df['sessions_last_7_days'].astype(int)
    except ValueError as e:
        return False, f"Data type error: {str(e)}"

    return True, ""


def display_summary_metrics(df: pd.DataFrame):
    """
    Display summary metrics in a nice card layout.

    Args:
        df: DataFrame with recommendations
    """
    summary = get_recommendation_summary(df)

    # Create three columns for metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Players",
            value=len(df)
        )

    with col2:
        st.metric(
            label="Discount Offers",
            value=summary.get("Offer 10% discount", 0),
            help="Players recommended for 10% discount"
        )

    with col3:
        st.metric(
            label="Premium Bundles",
            value=summary.get("Premium bundle, no discount", 0),
            help="Top 5% spenders recommended for premium bundles"
        )

    with col4:
        st.metric(
            label="No Action",
            value=summary.get("No action", 0),
            help="Players that don't need intervention"
        )


# ============================================================
# MAIN APPLICATION
# ============================================================

def main():
    """
    Main application function.
    Handles the entire user flow from upload to results.
    """

    # ---- HEADER ----
    st.title("🎮 Mini Agent")
    st.subheader("Player Monetization Recommendations")
    st.markdown("---")

    # ---- SIDEBAR: Instructions ----
    with st.sidebar:
        st.header("📋 Instructions")
        st.markdown("""
        1. **Upload** a CSV file with player data
        2. **Preview** your data to verify it loaded correctly
        3. **Analyze** to get recommendations
        4. **Review** results and explanations

        **Required CSV columns:**
        - `player_id` (string)
        - `last_purchase_days_ago` (int)
        - `total_spend` (float)
        - `sessions_last_7_days` (int)
        """)

        st.markdown("---")
        st.header("📊 Decision Rules")
        st.markdown("""
        **Rule 1:** Discount Offer
        - Last purchase ≥ 14 days ago
        - AND ≥ 3 sessions in last week

        **Rule 2:** Premium Bundle
        - Top 5% spender

        **Default:** No action
        """)

    # ---- FILE UPLOAD ----
    st.header("1️⃣ Upload Player Data")

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=['csv'],
        help="Upload a CSV file with player data. See sidebar for required columns."
    )

    # ---- PROCESS UPLOAD ----
    if uploaded_file is not None:
        # Read the CSV
        try:
            df = pd.read_csv(uploaded_file)
        except Exception as e:
            st.error(f"Error reading CSV: {str(e)}")
            return

        # Validate the data
        is_valid, error_msg = validate_csv(df)

        if not is_valid:
            st.error(f"❌ Invalid CSV: {error_msg}")
            st.info("Please check the required columns in the sidebar.")
            return

        st.success(f"✅ Loaded {len(df)} players successfully!")

        # ---- DATA PREVIEW ----
        st.header("2️⃣ Data Preview")

        # Show preview options
        preview_rows = st.slider(
            "Number of rows to preview",
            min_value=5,
            max_value=min(50, len(df)),
            value=min(10, len(df))
        )

        st.dataframe(df.head(preview_rows), use_container_width=True)

        # Show basic stats
        with st.expander("📈 Quick Stats"):
            col1, col2 = st.columns(2)
            with col1:
                st.write("**Spend Statistics:**")
                st.write(df['total_spend'].describe())
            with col2:
                st.write("**Session Statistics:**")
                st.write(df['sessions_last_7_days'].describe())

        # ---- ANALYZE BUTTON ----
        st.header("3️⃣ Run Analysis")

        if st.button("🚀 Analyze Players", type="primary", use_container_width=True):
            # Show progress
            with st.spinner("Analyzing player data..."):
                # Run the analysis
                results_df = analyze_dataframe(df)

                # Write audit log
                audit_entry = write_audit_log(uploaded_file.name, results_df)

            # Store results in session state for display
            st.session_state['results'] = results_df
            st.session_state['audit'] = audit_entry

        # ---- DISPLAY RESULTS ----
        if 'results' in st.session_state:
            st.header("4️⃣ Results")

            results_df = st.session_state['results']

            # Summary metrics
            display_summary_metrics(results_df)

            st.markdown("---")

            # Filter options
            st.subheader("Filter Results")
            filter_recommendation = st.multiselect(
                "Filter by recommendation:",
                options=["Offer 10% discount", "Premium bundle, no discount", "No action"],
                default=["Offer 10% discount", "Premium bundle, no discount", "No action"]
            )

            # Filter the dataframe
            filtered_df = results_df[results_df['recommendation'].isin(filter_recommendation)]

            # Display columns to show
            display_cols = [
                'player_id',
                'last_purchase_days_ago',
                'total_spend',
                'sessions_last_7_days',
                'recommendation',
                'confidence',
                'explanation'
            ]

            st.subheader("Recommendations Table")
            st.dataframe(
                filtered_df[display_cols],
                use_container_width=True,
                hide_index=True
            )

            # Download button
            csv_output = filtered_df[display_cols].to_csv(index=False)
            st.download_button(
                label="📥 Download Results as CSV",
                data=csv_output,
                file_name="recommendations.csv",
                mime="text/csv"
            )

            # Audit log info
            st.markdown("---")
            with st.expander("📝 Audit Log Entry"):
                st.json(st.session_state['audit'])
                st.info("Full audit log saved to: ./audit_log.jsonl")

    else:
        # Show sample data hint when no file is uploaded
        st.info("👆 Upload a CSV file to get started. A `sample.csv` is included in this project.")


# ============================================================
# RUN THE APP
# ============================================================

if __name__ == "__main__":
    main()
