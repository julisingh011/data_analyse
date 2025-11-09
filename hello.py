import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st


@st.cache_data
def get_data_from_excel():
    df = pd.read_excel(r"C:\Users\Asus\Documents\data\supermarket_sales.xlsx")
    df['Hour'] = pd.to_datetime(df['Time'], format='%H:%M:%S').dt.hour
    return df


st.set_page_config(page_title="My Dashboard", layout='wide')
# st.title("Sales Dashboard")
df = get_data_from_excel()
# st.write(df)
st.sidebar.header('Filter Options:')
city = st.sidebar.multiselect("Select City:", options=df['City'].unique(), default=df["City"].unique())
cs_type = st.sidebar.multiselect("Customer Type:", options=df['Customer type'].unique(),
                                 default=df["Customer type"].unique())
gnd = st.sidebar.multiselect("Select Gender:", options=df['Gender'].unique(), default=df["Gender"].unique())
df_selection = df.query("`City`==@city & `Customer type`==@cs_type & `Gender`==@gnd")
# st.write(df_selection)
st.title(':bar_chart: Sales Dashboard')
total_sales = (int)(df_selection["Total"].sum())
avg_rating = round(df_selection["Rating"].mean(), 1)
star_rating = ':star:' * (int)(avg_rating)
avg_sale_per_record = (int)(df_selection['Rating'].mean())
# st.write(total_sales)
# st.write(avg_rating)
# st.write(avg_sale_per_record)
left_col, mid_col, right_col = st.columns(3)
with left_col:
    st.write("**Total Sales**")
    st.write(f"USD $: {total_sales}")

with mid_col:
    st.write("**Average Rating**")
    st.write(f"{avg_rating}/10 {star_rating}")

with right_col:
    st.write("**Average Sale Per Transaction**")
    st.write(f'USD $: {avg_sale_per_record}')
st.write("""---""")
col1, col2 = st.columns(2)
with col1:
    sales_by_product_line = df_selection.groupby('Product line')['Total'].sum()
    # st.write(sales_by_product_line)

    fig, axis = plt.subplots()
    plt.pie(sales_by_product_line, labels=sales_by_product_line.index, autopct='%.2f%%')
    axis.set_title('Sales By Product line')
    st.pyplot(fig, width='stretch')
with col2:
    sales_by_hour = df_selection.groupby('Hour')['Total'].sum()
    # st.write(sales_by_product_line)

    fig1, axis1 = plt.subplots()
    sns.barplot(data=sales_by_hour.reset_index(), x='Hour', y='Total', ax=axis1)
    axis1.set_title('Sales By Hour')
    st.pyplot(fig1, width='stretch')
st.write("""---""")

dt = pd.crosstab(index=df_selection['Payment'], columns=df_selection['Product line'],
                          values=df_selection['Total'], aggfunc='sum')
st.write("### Sales by Payment Method and Product Line")
st.write(dt)