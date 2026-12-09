from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Load the cleaned dataset used by the dashboard.
project_dir = Path(__file__).resolve().parent
excel_path = project_dir / 'online_retail_II_clean.xlsx'
try:
    retail_df_clean = pd.read_excel(excel_path, engine='calamine')
except (FileNotFoundError, ImportError, ValueError) as error:
    retail_df_clean = None
    data_load_error = error
else:
    data_load_error = None

# Configure the browser tab and overall dashboard layout.
st.set_page_config(
    page_title='Online Retail II BI Dashboard',
    page_icon='🛍️',
    layout='wide',
)

# Introduce the dashboard and its purpose.
st.title('Online Retail II Business Intelligence Dashboard')
st.write(
    'Explore the project’s business insights through four focused sections. '
    'This dashboard is being built in stages; each section currently contains '
    'a simple placeholder.'
)

# Keep the four planned dashboard areas available as tabs.
overview_tab, cohort_tab, rfm_tab, campaign_tab = st.tabs([
    'Executive Overview',
    'Cohort & Retention Explorer',
    'RFM Segment Explorer',
    'Campaign ROI Simulator',
])

# Report a clear message when the cleaned dataset could not be loaded.
if retail_df_clean is None:
    st.error(
        'The cleaned dataset (retail_df_clean) is unavailable. '
        f'Check that {excel_path.name} exists and can be read. '
        f'Details: {data_load_error}'
    )

# Add lightweight placeholder content to each planned section.
with overview_tab:
    st.subheader('Executive Overview')
    if retail_df_clean is not None:
        required_columns = {'InvoiceNo', 'InvoiceDate', 'Quantity', 'UnitPrice', 'CustomerID'}
        missing_columns = required_columns.difference(retail_df_clean.columns)

        if missing_columns:
            st.error(
                'The Executive Overview cannot calculate its metrics because '
                f'these cleaned data columns are missing: {", ".join(sorted(missing_columns))}.'
            )
        else:
            # Match the notebook's completed-purchase rules without changing the source dataframe.
            overview_transactions = retail_df_clean[
                ['InvoiceNo', 'InvoiceDate', 'Quantity', 'UnitPrice', 'CustomerID']
            ].copy()
            invoice_text = overview_transactions['InvoiceNo'].astype('string').str.strip().str.upper()
            valid_purchase_mask = (
                ~invoice_text.str.startswith('C', na=False)
                & overview_transactions['CustomerID'].notna()
                & overview_transactions['Quantity'].gt(0)
                & overview_transactions['UnitPrice'].gt(0)
                & overview_transactions['InvoiceDate'].notna()
            )
            overview_transactions = overview_transactions.loc[valid_purchase_mask].copy()
            overview_transactions['LineRevenue'] = (
                overview_transactions['Quantity'] * overview_transactions['UnitPrice']
            )

            total_revenue = overview_transactions['LineRevenue'].sum()
            active_customers = overview_transactions['CustomerID'].nunique()
            customer_order_counts = overview_transactions.groupby('CustomerID')['InvoiceNo'].nunique()
            repeat_purchase_rate = customer_order_counts.gt(1).mean()

            # Use the exported full-history BG/NBD and Gamma-Gamma predictions when available.
            clv_path = project_dir / 'customer_clv_predictions.xlsx'
            average_90_day_clv = None
            clv_error = None
            try:
                clv_predictions = pd.read_excel(
                    clv_path,
                    sheet_name='Customer_CLV',
                    engine='calamine',
                    usecols=['CLV_90'],
                )
                if clv_predictions['CLV_90'].dropna().empty:
                    clv_error = 'The Customer_CLV sheet has no usable CLV_90 predictions.'
                else:
                    average_90_day_clv = clv_predictions['CLV_90'].mean()
            except FileNotFoundError:
                clv_error = f'The required CLV export was not found: {clv_path.name}.'
            except (ImportError, ValueError, KeyError) as error:
                clv_error = f'The CLV export could not provide Customer_CLV / CLV_90: {error}'

            # Show the four headline measures together in a single row.
            kpi_columns = st.columns(4)
            kpi_columns[0].metric('Total Revenue', f'£{total_revenue:,.2f}')
            kpi_columns[1].metric('Active Customers', f'{active_customers:,}')
            kpi_columns[2].metric('Repeat Purchase Rate', f'{repeat_purchase_rate:.1%}')
            if average_90_day_clv is None:
                kpi_columns[3].metric('Average 90-Day CLV', 'Unavailable')
                st.warning(clv_error or 'Average 90-day CLV predictions are unavailable.')
            else:
                kpi_columns[3].metric('Average 90-Day CLV', f'£{average_90_day_clv:,.2f}')

            st.markdown('### Monthly Revenue Trend')
            monthly_revenue = (
                overview_transactions
                .set_index('InvoiceDate')['LineRevenue']
                .resample('MS')
                .sum()
                .rename('Revenue')
                .reset_index()
            )
            monthly_revenue['Month'] = monthly_revenue['InvoiceDate'].dt.strftime('%b %Y')
            revenue_chart = px.line(
                monthly_revenue,
                x='InvoiceDate',
                y='Revenue',
                markers=True,
                title='Monthly Revenue Over Time',
                labels={'InvoiceDate': 'Month', 'Revenue': 'Revenue (£)'},
                hover_data={'Month': True, 'Revenue': ':,.2f', 'InvoiceDate': False},
                template='plotly_white',
            )
            revenue_chart.update_traces(
                line={'color': '#2563eb', 'width': 3},
                marker={'size': 7},
                hovertemplate='<b>%{customdata[0]}</b><br>Revenue: £%{y:,.2f}<extra></extra>',
            )
            revenue_chart.update_layout(
                xaxis_title='Month',
                yaxis_title='Revenue (£)',
                hovermode='x unified',
                margin={'t': 60, 'r': 20, 'b': 20, 'l': 20},
            )
            revenue_chart.update_yaxes(tickprefix='£', tickformat=',.0f', rangemode='tozero')
            st.plotly_chart(revenue_chart, use_container_width=True)
    else:
        st.info('Load the cleaned dataset to show the Executive Overview metrics and chart.')

with cohort_tab:
    st.subheader('Cohort & Retention Explorer')
    if retail_df_clean is not None:
        cohort_columns = {'InvoiceNo', 'InvoiceDate', 'Quantity', 'UnitPrice', 'CustomerID'}
        missing_cohort_columns = cohort_columns.difference(retail_df_clean.columns)

        if missing_cohort_columns:
            st.error(
                'The cohort view cannot be calculated because these cleaned data columns are missing: '
                f'{", ".join(sorted(missing_cohort_columns))}.'
            )
        else:
            # Apply the notebook's valid-purchase rule to a working copy; keep the source unchanged.
            cohort_purchases = retail_df_clean[
                ['InvoiceNo', 'InvoiceDate', 'Quantity', 'UnitPrice', 'CustomerID']
            ].copy()
            cohort_purchases['InvoiceDate'] = pd.to_datetime(
                cohort_purchases['InvoiceDate'], errors='coerce'
            )
            cohort_invoice_text = (
                cohort_purchases['InvoiceNo'].astype('string').str.strip().str.upper()
            )
            cohort_purchase_mask = (
                ~cohort_invoice_text.str.startswith('C', na=False)
                & cohort_purchases['CustomerID'].notna()
                & cohort_purchases['InvoiceDate'].notna()
                & cohort_purchases['Quantity'].gt(0)
                & cohort_purchases['UnitPrice'].gt(0)
            )
            cohort_purchases = cohort_purchases.loc[cohort_purchase_mask].copy()

            if cohort_purchases.empty:
                st.info('No valid customer purchases are available for the cohort view.')
            else:
                # Assign each customer to the calendar month of their earliest valid purchase.
                cohort_first_purchase = (
                    cohort_purchases.groupby('CustomerID')['InvoiceDate']
                    .min()
                    .rename('FirstPurchaseDate')
                    .reset_index()
                )
                cohort_first_purchase['CohortMonth'] = (
                    cohort_first_purchase['FirstPurchaseDate'].dt.to_period('M')
                )
                cohort_assignments = cohort_first_purchase[['CustomerID', 'CohortMonth']].copy()

                # Count each customer once in each calendar month, matching the notebook.
                cohort_customer_months = cohort_purchases[['CustomerID', 'InvoiceDate']].copy()
                cohort_customer_months['PurchaseMonth'] = (
                    cohort_customer_months['InvoiceDate'].dt.to_period('M')
                )
                cohort_customer_months = cohort_customer_months[
                    ['CustomerID', 'PurchaseMonth']
                ].drop_duplicates()
                cohort_month_activity = cohort_customer_months.merge(
                    cohort_assignments,
                    on='CustomerID',
                    how='left',
                    validate='many_to_one',
                )
                cohort_month_activity['CohortIndex'] = (
                    (cohort_month_activity['PurchaseMonth'].dt.year
                     - cohort_month_activity['CohortMonth'].dt.year) * 12
                    + cohort_month_activity['PurchaseMonth'].dt.month
                    - cohort_month_activity['CohortMonth'].dt.month
                )

                # Retention uses the original cohort size (month zero) as its denominator.
                cohort_activity = (
                    cohort_month_activity.groupby(['CohortMonth', 'CohortIndex'])['CustomerID']
                    .nunique()
                    .unstack('CohortIndex')
                    .sort_index()
                )
                cohort_sizes = cohort_activity[0]
                cohort_retention = cohort_activity.div(cohort_sizes, axis='index') * 100
                max_cohort_age = int(cohort_month_activity['CohortIndex'].max())
                cohort_retention = cohort_retention.reindex(
                    columns=range(max_cohort_age + 1)
                )

                # Let users focus on selected cohort months without changing the calculations.
                cohort_labels = [str(period) for period in cohort_retention.index]
                selected_cohorts = st.multiselect(
                    'Cohort months to display',
                    options=cohort_labels,
                    default=cohort_labels,
                    help='Choose one or more first-purchase months. Retention percentages keep the same cohort-size denominator.',
                )
                selected_periods = [
                    period for period in cohort_retention.index
                    if str(period) in selected_cohorts
                ]
                selected_retention = cohort_retention.loc[selected_periods]
                selected_sizes = cohort_sizes.loc[selected_periods]

                # Provide row and column hover data while preserving NaN as a visual gap.
                retention_values = selected_retention.to_numpy(dtype=float)
                count_values = cohort_activity.reindex(
                    index=selected_periods,
                    columns=cohort_retention.columns,
                ).to_numpy(dtype=float)
                hover_data = np.empty(retention_values.shape, dtype=object)
                for row_index in range(retention_values.shape[0]):
                    for column_index in range(retention_values.shape[1]):
                        retention_value = retention_values[row_index, column_index]
                        customer_count = count_values[row_index, column_index]
                        if pd.isna(retention_value):
                            hover_data[row_index, column_index] = 'Not observed'
                        else:
                            count_text = f'{int(customer_count):,}' if pd.notna(customer_count) else 'Unavailable'
                            hover_data[row_index, column_index] = (
                                f'{retention_value:.1f}%<br>Customers: {count_text}'
                            )

                st.markdown('### Cohort Retention Heatmap')
                if selected_retention.empty:
                    st.info('Select at least one cohort month to display the heatmap and retention insights.')
                else:
                    heatmap = go.Figure(
                        data=go.Heatmap(
                            z=retention_values,
                            x=list(selected_retention.columns),
                            y=[str(period) for period in selected_retention.index],
                            customdata=hover_data,
                            colorscale='Blues',
                            zmin=0,
                            zmax=100,
                            connectgaps=False,
                            colorbar={'title': 'Retention', 'ticksuffix': '%'},
                            hovertemplate=(
                                'Cohort month: %{y}<br>'
                                'Months since first purchase: %{x}<br>'
                                'Retention: %{customdata}<extra></extra>'
                            ),
                        )
                    )
                    heatmap.update_layout(
                        title='Customer Retention by Acquisition Cohort',
                        xaxis_title='Months Since First Purchase',
                        yaxis_title='Cohort Month',
                        height=max(520, 28 * len(selected_retention.index) + 180),
                        margin={'t': 70, 'r': 30, 'b': 40, 'l': 30},
                    )
                    heatmap.update_xaxes(dtick=1, tickmode='linear')
                    st.plotly_chart(heatmap, use_container_width=True)

                    # Summarize the largest month-to-month drops visible in selected cohorts.
                    st.markdown('### Churn Drop-Off Insights')
                    st.caption(
                        'These summaries describe the observed month-to-month retention changes; '
                        'they do not explain why customers stopped purchasing.'
                    )
                    overall_retention = (
                        cohort_retention.loc[selected_periods]
                        .mean(axis=0, skipna=True)
                        .dropna()
                    )
                    if len(overall_retention) >= 2:
                        retention_drops = overall_retention.diff().dropna()
                        largest_drop_age = retention_drops.idxmin()
                        largest_drop = retention_drops.min()
                        insight_cols = st.columns(2)
                        insight_cols[0].metric(
                            'Largest Average Drop-Off',
                            f'{abs(largest_drop):.1f} percentage points',
                            delta=f'Month {int(largest_drop_age) - 1} to {int(largest_drop_age)}',
                            delta_color='inverse',
                        )
                        insight_cols[1].metric(
                            'Largest Drop by Cohort',
                            f'{abs((cohort_retention.loc[selected_periods].diff(axis=1)).min().min()):.1f} percentage points',
                            help='Largest negative month-to-month change among the selected, observed cohort periods.',
                        )
                        st.markdown('**Average retention by cohort age**')
                        st.write(' · '.join(
                            f'Month {int(age)}: {value:.1f}%'
                            for age, value in overall_retention.items()
                        ))

                        cohort_drops = cohort_retention.loc[selected_periods].diff(axis=1)
                        observed_drops = (
                            cohort_drops.stack()
                            .rename('Change')
                            .reset_index()
                            .sort_values('Change')
                        )
                        observed_drops = observed_drops.loc[observed_drops['Change'] < 0].head(3)
                        if not observed_drops.empty:
                            st.markdown('**Cohort periods with the largest observed declines**')
                            for _, drop_row in observed_drops.iterrows():
                                st.write(
                                    f'- **{drop_row["CohortMonth"]}**: month '
                                    f'{int(drop_row["CohortIndex"]) - 1} to '
                                    f'month {int(drop_row["CohortIndex"])} '
                                    f'({abs(drop_row["Change"]):.1f} percentage points).'
                                )
                    else:
                        st.info('At least two observed cohort ages are needed to compare retention drop-offs.')
    else:
        st.info('Load the cleaned dataset to show the cohort retention heatmap.')

with rfm_tab:
    st.subheader('RFM Segment Explorer')
    if retail_df_clean is not None:
        rfm_required = {'InvoiceNo', 'InvoiceDate', 'Quantity', 'UnitPrice', 'CustomerID'}
        missing_rfm_columns = rfm_required.difference(retail_df_clean.columns)
        if missing_rfm_columns:
            st.error(
                'The RFM view cannot be calculated because these cleaned data columns are missing: '
                f'{", ".join(sorted(missing_rfm_columns))}.'
            )
        else:
            # Reproduce the notebook's valid purchase population on a copy of the source fields.
            rfm_purchases = retail_df_clean[
                ['InvoiceNo', 'InvoiceDate', 'Quantity', 'UnitPrice', 'CustomerID']
            ].copy()
            rfm_purchases['InvoiceDate'] = pd.to_datetime(rfm_purchases['InvoiceDate'], errors='coerce')
            rfm_invoice_text = rfm_purchases['InvoiceNo'].astype('string').str.strip().str.upper()
            rfm_valid = (
                ~rfm_invoice_text.str.startswith('C', na=False)
                & rfm_purchases['CustomerID'].notna()
                & rfm_purchases['InvoiceDate'].notna()
                & rfm_purchases['Quantity'].gt(0)
                & rfm_purchases['UnitPrice'].gt(0)
            )
            rfm_purchases = rfm_purchases.loc[rfm_valid].copy()

            if rfm_purchases.empty:
                st.info('No valid customer purchases are available for RFM scoring.')
            else:
                # Apply the established notebook customer-level RFM calculations and rank quintiles.
                rfm_reference_date = rfm_purchases['InvoiceDate'].max().normalize() + pd.Timedelta(days=1)
                customer_rfm = (
                    rfm_purchases.assign(
                        MonetaryLine=rfm_purchases['Quantity'] * rfm_purchases['UnitPrice']
                    )
                    .groupby('CustomerID')
                    .agg(
                        LastPurchaseDate=('InvoiceDate', 'max'),
                        Frequency=('InvoiceNo', 'nunique'),
                        Monetary=('MonetaryLine', 'sum'),
                    )
                )
                customer_rfm['Recency'] = (
                    rfm_reference_date - customer_rfm['LastPurchaseDate'].dt.normalize()
                ).dt.days
                customer_rfm = customer_rfm.reset_index()
                customer_rfm['R_Score'] = pd.qcut(
                    customer_rfm['Recency'].rank(method='first', ascending=False),
                    5, labels=[1, 2, 3, 4, 5],
                ).astype(int)
                customer_rfm['F_Score'] = pd.qcut(
                    customer_rfm['Frequency'].rank(method='first', ascending=True),
                    5, labels=[1, 2, 3, 4, 5],
                ).astype(int)
                customer_rfm['M_Score'] = pd.qcut(
                    customer_rfm['Monetary'].rank(method='first', ascending=True),
                    5, labels=[1, 2, 3, 4, 5],
                ).astype(int)
                customer_rfm['RFM_Score'] = (
                    customer_rfm['R_Score'].astype(str)
                    + customer_rfm['F_Score'].astype(str)
                    + customer_rfm['M_Score'].astype(str)
                )

                # Keep the notebook's exclusive rules and priority order unchanged.
                champions = customer_rfm['R_Score'].ge(4) & customer_rfm['F_Score'].ge(4) & customer_rfm['M_Score'].ge(4)
                loyal_customers = customer_rfm['F_Score'].ge(4) & customer_rfm['M_Score'].ge(3)
                potential_loyalists = customer_rfm['R_Score'].ge(4) & customer_rfm['F_Score'].between(1, 3)
                at_risk = customer_rfm['R_Score'].le(2) & (
                    customer_rfm['F_Score'].ge(4) | customer_rfm['M_Score'].ge(4)
                )
                segment_names = [
                    'Champions', 'Loyal Customers', 'Potential Loyalists',
                    'At-Risk / Slipping Away', 'Hibernating / Lost',
                ]
                customer_rfm['RFM_Segment'] = np.select(
                    [champions, loyal_customers, potential_loyalists, at_risk],
                    segment_names[:4],
                    default=segment_names[4],
                )

                # Use the notebook's existing monetary total as segment revenue contribution.
                rfm_summary = (
                    customer_rfm.groupby('RFM_Segment')
                    .agg(
                        CustomerCount=('CustomerID', 'nunique'),
                        RevenueContribution=('Monetary', 'sum'),
                    )
                    .reindex(segment_names, fill_value=0)
                )
                rfm_summary['CustomerPercentage'] = (
                    rfm_summary['CustomerCount'] / len(customer_rfm) * 100
                )
                rfm_summary = rfm_summary.reset_index(names='Segment')

                selected_segments = st.multiselect(
                    'Customer segments',
                    options=segment_names,
                    default=segment_names,
                    help='Choose the segments to show in the chart and customer list.',
                )
                selected_customers = customer_rfm.loc[
                    customer_rfm['RFM_Segment'].isin(selected_segments)
                ].copy()

                st.markdown('### Customer Segmentation')
                scatter = px.scatter(
                    selected_customers,
                    x='Recency',
                    y='Frequency',
                    color='RFM_Segment',
                    color_discrete_sequence=px.colors.qualitative.Safe,
                    hover_data={
                        'CustomerID': True,
                        'Recency': ':,',
                        'Frequency': ':,',
                        'Monetary': '£:,.2f',
                        'RFM_Segment': True,
                        'R_Score': True,
                        'F_Score': True,
                        'M_Score': True,
                    },
                    labels={
                        'CustomerID': 'Customer ID',
                        'Recency': 'Recency (days)',
                        'Frequency': 'Frequency (orders)',
                        'Monetary': 'Monetary Value (£)',
                        'RFM_Segment': 'Segment',
                    },
                    title='Customers by Recency, Frequency and RFM Segment',
                    template='plotly_white',
                )
                scatter.update_traces(marker={'size': 8, 'opacity': 0.72})
                scatter.update_layout(
                    xaxis_title='Recency (days; lower means more recent)',
                    yaxis_title='Frequency (distinct invoices)',
                    legend_title='Customer Segment',
                    margin={'t': 65, 'r': 20, 'b': 25, 'l': 20},
                )
                st.plotly_chart(scatter, use_container_width=True)

                st.markdown('### Segment Breakdown')
                display_summary = rfm_summary.copy()
                display_summary['Revenue Contribution'] = display_summary['RevenueContribution'].map(
                    lambda amount: f'£{amount:,.2f}'
                )
                display_summary['Customers'] = display_summary['CustomerCount'].map(lambda n: f'{n:,}')
                display_summary['Customers (%)'] = display_summary['CustomerPercentage'].map(lambda p: f'{p:.2f}%')
                st.dataframe(
                    display_summary[['Segment', 'Customers', 'Customers (%)', 'Revenue Contribution']],
                    hide_index=True,
                    use_container_width=True,
                )

                # Prepare a campaign-ready export for the selected segment rows.
                export_columns = [
                    'CustomerID', 'Recency', 'Frequency', 'Monetary',
                    'R_Score', 'F_Score', 'M_Score', 'RFM_Score', 'RFM_Segment',
                ]
                export_frame = selected_customers[export_columns].rename(columns={
                    'CustomerID': 'Customer ID',
                    'Monetary': 'Monetary Value',
                    'RFM_Segment': 'Segment',
                })
                st.markdown('### Customer List Export')
                download_col, at_risk_col = st.columns(2)
                download_col.download_button(
                    'Download selected customers (CSV)',
                    data=export_frame.to_csv(index=False).encode('utf-8-sig'),
                    file_name='selected_rfm_customers.csv',
                    mime='text/csv',
                    disabled=export_frame.empty,
                    help='Exports the customer rows currently selected by the segment filter.',
                )
                at_risk_customers = customer_rfm.loc[
                    customer_rfm['RFM_Segment'].eq('At-Risk / Slipping Away')
                ].sort_values('Monetary', ascending=False)
                at_risk_export = at_risk_customers[export_columns].rename(columns={
                    'CustomerID': 'Customer ID',
                    'Monetary': 'Monetary Value',
                    'RFM_Segment': 'Segment',
                })
                at_risk_col.download_button(
                    'Download At-Risk High-Value Customers (CSV)',
                    data=at_risk_export.to_csv(index=False).encode('utf-8-sig'),
                    file_name='at_risk_high_value_customers.csv',
                    mime='text/csv',
                    disabled=at_risk_export.empty,
                    help='Exports the existing At-Risk / Slipping Away segment, ordered by Monetary Value from highest to lowest.',
                )

                st.markdown('### Selected Customers')
                st.caption(f'{len(selected_customers):,} customers in the selected segments.')
                st.dataframe(
                    export_frame.rename(columns={
                        'Recency': 'Recency (days)',
                        'Frequency': 'Frequency (orders)',
                    }),
                    hide_index=True,
                    use_container_width=True,
                )
    else:
        st.info('Load the cleaned dataset to show RFM customer segments.')

with campaign_tab:
    st.subheader('Campaign ROI Simulator')
    st.caption('All values below are hypothetical campaign projections, not observed results.')
    if retail_df_clean is None:
        st.info('Load the cleaned dataset to simulate a campaign for an RFM segment.')
    elif 'customer_rfm' not in locals() or 'segment_names' not in locals():
        st.error('RFM customer data is not available, so the campaign cannot be simulated.')
    else:
        control_columns = st.columns(3)
        selected_campaign_segment = control_columns[0].selectbox(
            'Target Segment', options=segment_names, index=0
        )
        discount_percentage = control_columns[1].slider(
            'Discount Percentage', min_value=0, max_value=50, value=10, step=1
        )
        conversion_lift_percentage = control_columns[2].slider(
            'Expected Conversion Lift', min_value=0, max_value=100, value=10, step=1,
            help='Assumed percent increase in the number of target customers who make a purchase.',
        )

        target_customers = customer_rfm.loc[
            customer_rfm['RFM_Segment'].eq(selected_campaign_segment)
        ].copy()
        target_customer_count = len(target_customers)

        # Use observed average Monetary value as the default spend proxy; allow an explicit business assumption.
        default_revenue_per_conversion = (
            float(target_customers['Monetary'].mean()) if target_customer_count else 0.0
        )
        revenue_per_conversion = st.number_input(
            'Assumed revenue per additional converted customer (£)',
            min_value=0.0,
            value=max(0.0, default_revenue_per_conversion),
            step=10.0,
            help='Defaults to the selected segment’s average historical Monetary value. Adjust this assumption for the campaign forecast.',
        )

        expected_additional_conversions = (
            target_customer_count * (conversion_lift_percentage / 100)
        )
        revenue_before_discount = expected_additional_conversions * revenue_per_conversion
        discount_cost = revenue_before_discount * (discount_percentage / 100)
        revenue_after_discount = revenue_before_discount - discount_cost
        projected_net_revenue = revenue_after_discount - discount_cost
        campaign_cost = discount_cost
        if campaign_cost > 0:
            campaign_roi = (projected_net_revenue - campaign_cost) / campaign_cost * 100
        else:
            campaign_roi = None

        result_columns = st.columns(6)
        result_columns[0].metric('Target Customers', f'{target_customer_count:,}')
        result_columns[1].metric(
            'Expected Additional Customers Converted',
            f'{expected_additional_conversions:,.1f}',
        )
        result_columns[2].metric('Expected Campaign Revenue', f'£{revenue_before_discount:,.2f}')
        result_columns[3].metric('Discount Cost', f'£{discount_cost:,.2f}')
        result_columns[4].metric('Projected Net Revenue', f'£{projected_net_revenue:,.2f}')
        result_columns[5].metric(
            'Campaign ROI', 'Undefined (zero cost)' if campaign_roi is None else f'{campaign_roi:,.1f}%'
        )

        campaign_chart = px.bar(
            pd.DataFrame({
                'Measure': ['Revenue before discount', 'Revenue after discount', 'Campaign cost'],
                'Amount': [revenue_before_discount, revenue_after_discount, campaign_cost],
            }),
            x='Measure', y='Amount', color='Measure',
            color_discrete_sequence=['#2563eb', '#16a34a', '#f59e0b'],
            labels={'Measure': 'Projected measure', 'Amount': 'Amount (£)'},
            title='Hypothetical Campaign Financial Projection',
            template='plotly_white',
        )
        campaign_chart.update_layout(showlegend=False, yaxis_tickprefix='£', yaxis_tickformat=',.0f')
        campaign_chart.update_traces(hovertemplate='%{x}<br>£%{y:,.2f}<extra></extra>')
        st.plotly_chart(campaign_chart, use_container_width=True)

        st.markdown('**Assumptions and calculation**')
        st.write(
            f'- Expected additional conversions = {target_customer_count:,} target customers '
            f'× {conversion_lift_percentage}% assumed conversion lift = '
            f'{expected_additional_conversions:,.1f} customers. This is a customer-count lift, not a revenue lift.'
        )
        st.write(
            f'- Expected campaign revenue = additional conversions × assumed revenue per conversion '
            f'(£{revenue_per_conversion:,.2f}) = £{revenue_before_discount:,.2f} before discount.'
        )
        st.write(
            f'- Discount cost = pre-discount campaign revenue × {discount_percentage}% '
            f'= £{discount_cost:,.2f}. Revenue after discount is £{revenue_after_discount:,.2f}.'
        )
        st.write(
            f'- Projected net revenue subtracts discount cost from revenue after discount '
            f'= £{projected_net_revenue:,.2f}. For this simple model, campaign cost is the discount cost only.'
        )
        if campaign_roi is None:
            st.write(' - ROI is undefined when campaign cost is £0.00, so the app avoids dividing by zero.')
        else:
            st.write(
                f'- ROI = (projected net revenue − campaign cost) ÷ campaign cost '
                f'= {campaign_roi:,.1f}%. This counts only the discount as campaign cost.'
            )
        st.caption(
            'The default revenue per conversion is the selected segment’s historical average Monetary value. '
            'The number input lets you replace that proxy with a campaign-specific assumption. '
            'No separate advertising, delivery, or operating costs are included.'
        )
