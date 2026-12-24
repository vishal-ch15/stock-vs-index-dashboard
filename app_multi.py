import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import io
from cleaning import load_many
from metrics import resample_prices,get_returns,PERIODS,compare_all_stks_met
from plots import plot_growth_many,corr_heatmap,plot_risk_n_return

@st.cache_data
def load_many_cache(file_bytes,stock_sheets,index_sheet):
    wb = pd.ExcelFile(io.BytesIO(file_bytes))
    return load_many(wb,stock_sheets,index_sheet)

st.title("Compare Stocks Vs Index")
uploaded = st.file_uploader("Upload an Excel File",type=["xlsx"])

if uploaded is None:
    st.info("Please Upload a file to begin")
else :
    st.success("File received :" + uploaded.name)
    wb = pd.ExcelFile(uploaded)
   # st.write("Sheet found:",wb.sheet_names)
    sheets = wb.sheet_names
    index_sheet = st.sidebar.selectbox('Index', sheets, index=len(sheets) - 1)
    stock_options = [s for s in sheets if s != index_sheet]
    stock_sheets = st.sidebar.multiselect('Stocks', stock_options, default=stock_options[:3])
    
    if len(stock_sheets) == 0:
        st.warning('Pick at least one stock sheet.')
        st.stop()
    

    many = load_many_cache(uploaded.getvalue(), stock_sheets, index_sheet)
    
    rf = st.sidebar.number_input("Risk-free rate",value=0.07,step=0.01)
    freq = st.sidebar.selectbox("Frequency",["Daily","Weekly","Monthly"])
    start = st.sidebar.date_input("Start date :",value=many.index.min().date())
    end = st.sidebar.date_input("End date :",value=many.index.max().date())
    filtered = many.loc[str(start):str(end)]
    
    if len(filtered) < 30 :
        st.warning("Fewer than 30 rows in this range. Results are unreliable.")
        st.stop()
    prices = resample_prices(filtered,freq)
    returns = get_returns (prices)
    n = PERIODS[freq]

    table = compare_all_stks_met(returns,stock_sheets,rf = rf, periods = n )
    tab1,tab2,tab3, tab4  = st.tabs(["Table","Growth","Correlation","Risk Vs Return"])    

    with tab1 :
         st.subheader("Metrics Comparision")
         st.dataframe(table.round(4))
         st.download_button("Download CSV",data = table.to_csv(),file_name="Comparision.csv",mime="text/csv")

    with tab2:
        growth_m = plot_growth_many(stock_sheets,returns)
        st.pyplot(growth_m)
        plt.close(growth_m)
    
    with tab3 :
         Corr_hm = corr_heatmap(returns)
         st.pyplot(Corr_hm)
         plt.close(Corr_hm)

    with tab4:
         risk_n_ret = plot_risk_n_return(table)
         st.pyplot(risk_n_ret)
         plt.close(risk_n_ret)


    