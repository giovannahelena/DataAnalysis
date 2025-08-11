import streamlit as st
import pandas as pd
import plotly.express as px
import pycountry as pyc

st.set_page_config(
	page_title="Data Jobs Salary Dashboard",
	page_icon="📊",
	layout="wide"
)

df = pd.read_csv("https://raw.githubusercontent.com/guilhermeonrails/data-jobs/refs/heads/main/salaries.csv")

# Refactor Column Names

simplified_column_names = {
    'work_year': 'year',
    'experience_level': 'experience',
    'employment_type': 'job_type',
    'job_title': 'job_title',
    'salary': 'salary',
    'salary_currency': 'currency',
    'salary_in_usd': 'usd',
    'employee_residence': 'residence',
    'remote_ratio': 'remote',
    'company_location': 'location',
    'company_size': 'company_size'
}

df = df.rename(columns=simplified_column_names)

# Refactor Experience Values

exp = {
    'SE': 'Senior',
    'MI': 'Mid Level',
    'EN': 'Entry Level',
    'EX': 'Executive'
}

df['experience'] = df['experience'].replace(exp)

# Refactor Job Types

tp = {
    'FT': 'Full Time',
    'CT': 'Temporary Contract',
    'PT': 'Part Time',
    'FL': 'Freelance'
}

df['job_type'] = df['job_type'].replace(tp)


# Refactor Remote

rmt = {
    0: 'In-Office',
    50: 'Hybrid',
    100: 'Remote',
}

df['remote'] = df['remote'].replace(rmt)


# Refactor Company Size

sz = {
    'M': 'Medium',
    'L': 'Large',
    'S': 'Small',
}

df['company_size'] = df['company_size'].replace(sz)


# Refactor Year Type
df = df.dropna()
df = df.assign(year = df['year'].astype('int64'))


def iso2_to_iso3(code):
	try:
		return pyc.countries.get(alpha_2=code).alpha_3
	except:
		return None

df['iso3_residence'] = df['residence'].apply(iso2_to_iso3)

st.sidebar.header("🔎 Filters")

available_years = sorted(df['year'].unique())
selected_years = st.sidebar.multiselect("Year", available_years, default = available_years)

available_experiences = sorted(df['experience'].unique())
selected_experiences = st.sidebar.multiselect("Experience", available_experiences, default = available_experiences)

available_job_types = sorted(df["job_type"].unique())
selected_job_types = st.sidebar.multiselect("Job types", available_job_types, default = available_job_types)

available_company_sizes = sorted(df["company_size"].unique())
selected_company_sizes = st.sidebar.multiselect("Company Size", available_company_sizes, default = available_company_sizes)

applied_filters = df[
	(df['year'].isin(selected_years)) &
	(df['experience'].isin(selected_experiences)) &
	(df['job_type'].isin(selected_job_types)) &
	(df['company_size'].isin(selected_company_sizes))
]

st.title("🎲 Data Jobs Salary")
st.markdown("Explore Salary Data of Data Jobs on the latest years. Use the filters on the left to refine your analysis.")

st.subheader("General Metrics (USD yearly income)")

if not applied_filters.empty:
	average_salary = applied_filters['usd'].mean()
	median_salary = applied_filters['usd'].median()
	max_salary = applied_filters['usd'].max()
	total_registers = applied_filters.shape[0]
	most_frequent_position = applied_filters['job_title'].mode()[0]
else:
	average_salary, median_salary, max_salary, total_registers, most_frequent_position = 0, 0, 0, 0, ""

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Average Salary", f"${average_salary:,.0f}")
col2.metric("Median Salary", f"${median_salary:,.0f}")
col3.metric("Max Salary", f"${max_salary:,.0f}")
col4.metric("Total Registers", f"{total_registers:,.0f}")
col5.metric("Most Frequent Position", most_frequent_position)

graph1, graph2 = st.columns(2)

with graph1:
	if not applied_filters.empty:
		best_positions = applied_filters.groupby('job_title')['usd'].mean().nlargest(10).sort_values(ascending = True).reset_index()
		positions_graph = px.bar(
			best_positions,
			x = 'usd',
			y = 'job_title',
			orientation='h',
			title = "Top 10 positions considering best average salaries",
			labels = {'usd': 'Average USD yearly income', 'job_title': ''}
		)
		positions_graph.update_layout(title_x = 0.1, yaxis = {'categoryorder':'total ascending'})
		st.plotly_chart(positions_graph, use_container_width = True)
	else:
		st.warning("No data to exhibit on positions graph.")

with graph2:
	if not applied_filters.empty:
		histogram = px.histogram(
			applied_filters,
			x = 'usd',
			nbins = 30,
			title = "Yearly Salary Distribution",
			labels={'usd': 'USD Salary Range', 'count': ''}
		)
		histogram.update_layout(title_x = 0.1)
		st.plotly_chart(histogram, use_container_width=True)
	else:
		st.warning("No data to exhibit on distribution graph.")

graph3, graph4 = st.columns(2)

with graph3:
	if not applied_filters.empty:
		remote_count = applied_filters['remote'].value_counts().reset_index()
		remote_count.columns = ['work_type', 'quantity']
		remote_graph = px.pie(
			remote_count,
			names = 'work_type',
			values = 'quantity',
			title = "Remote jobs propotions",
			hole = 0.5
		)
		remote_graph.update_traces(textinfo='percent+label')
		remote_graph.update_layout(title_x = 0.1)
		st.plotly_chart(remote_graph, use_container_width=True)
	else:
		st.warning("No data to exhibit on job types graph.")

with graph4:
    if not applied_filters.empty:
        df_ds = applied_filters[applied_filters['job_title'] == 'Data Scientist']
        average_ds_coutry = df_ds.groupby('iso3_residence')['usd'].mean().reset_index()
        country_graph = px.choropleth(
			average_ds_coutry,
            locations='iso3_residence',
            color='usd',
            color_continuous_scale='rdylgn',
            title='Average Data Scientist salary per country',
            labels={'usd': 'Average Salary (USD)', 'iso3_residence': 'country'})
        country_graph.update_layout(title_x=0.1)
        st.plotly_chart(country_graph, use_container_width=True)
    else:
        st.warning("No data to exhibit on countries graph.")


st.markdown("---")
