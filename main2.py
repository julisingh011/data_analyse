import streamlit as st
import json
import pandas as pd
import os
st.set_page_config(page_title="Finance Dashboard",layout="wide")
if not "categories" in st.session_state:
    st.session_state.categories ={"Uncategorised":[]}
if os.path.exists("categories.json"):
    with open("categories.json","r") as fp:
        st.session_state.categories = json.load(fp)

def savecat():
    with open("categories.json","r") as fp:
        st.session_state.categories = json.load(fp)

def categorize(df):
    df["Categorize"]="Uncategorized"
    for category,keywords in st.session_state.categories.items():
        if category == "Uncategorised" or not keywords:
            continue
        lowered_keywords=[keyword.lower() for keyword in keywords]
        for idx, row in df.iterrows():
            details=row["Details"].lower().strip()
            if details in lowered_keywords:
                df.at[idx,"category"]=category
    return df

def load_trans(fn):
    try:
        df = pd.read_csv(fn)
        df = df.iloc[:,:-1]
        df["Date"]=pd.to_datetime(df["Date"],format="%d %b  %y")
        df["Amount"]=df["Amount"].str.replace(",","").astype(float)
        return categorize(df)
    except Exception as e:
        st.write("unable to process file",str(e))
        return None

def add_keyword_to_category(category,keyword):
    keyword=keyword.strip()
    if keyword and keyword not in st.session_state.categories[category]:
        st.session_state.categories[category].append(keyword)
        savecat()
        return True
    return False



st.title('Finance Dashboard')
uplfil=st.file_uploader("Browse statement",type=["csv"])
if not uplfil:
    st.error('Please upload a csv file')
else:
    df=load_trans(uplfil)
    tab1,tab2=st.tabs(["Expenses(Debits)","Payments(Credits)"])
    Debitsdf=df[df["Debit/Credit"]=="Debit"]
    Creditsdf=df[df["Credit/Debit"]=="Credit"]
    st.session_state.debitsdf=Debitsdf
    with tab1:
     st.subheader("Categories")
     catnam=st.text_input("Enter Category Name",key="txt1")
     btnadd=st.button("Add New Category",key="btn1")
     if catnam and btnadd:
         st.session_state.categories[catnam]=[]
         savecat()
         st.success("Categories Created")
         st.rerun()
     edited_df=st.data_editor(st.session_state.debitsdf[["Date","Details","Amount","Category"]],
       column_config={
          "Date":st.column_config.DateColumn("Date",format="DD/MM/YYYY"),
          "Amount":st.column_config.NumberColumn("Amount",format="%.2f USD"),
          "Category":st.column_config.SelectboxColumn("Category",
                                                      options=list(st.session_state.categories.keys()))
     }
                              ,hide_index=True)
     btnapp=st.button("Apply Changes")
     if btnapp:
         for idx,row in edited_df.iterrows():
             new_category=  row["Category"]
             if new_category == st.session_state.debitsdf.at[idx,"Category"]:
                 continue
             details= row["Details"]
             st.session_state.debitsdf.at[idx,"Category"]=new_category
             add_keyword_to_category(new_category,details)

    with tab2:
     st.subheader("Credit Category")

