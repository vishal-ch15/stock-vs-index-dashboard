import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from cleaning import load_prices,merge_stock_index
from metrics import get_returns, resample_prices,PERIODS,calc_beta,calc_alpha,calc_ann_ret,calc_sharpe,calc_ann_vol, all_computed_table
from plots import plot_cum_ret,plot_sctr_reg,plot_ret_hist,plot_rol_vol,plot_rol_beta,plot_dd
import time
import io

@st.cache_data
def load_and_merge(file_bytes,stock_sheet,index_sheet):
    wb = pd.ExcelFile(io.BytesIO(file_bytes))
    stock_df = load_prices(wb,stock_sheet,"stock_price")
    nifty_df = load_prices(wb,index_sheet,"nifty_price")

    return merge_stock_index(stock_df,nifty_df)   


st.title("Stock Vs Index")
#st.write("Hello, This is my first dashboard")
uploaded = st.file_uploader("Upload an Excel File",type=["xlsx"])

if uploaded is None:
    st.info("Please Upload a file to begin")
else :
    st.success("File received :" + uploaded.name)
    wb = pd.ExcelFile(uploaded)
   # st.write("Sheet found:",wb.sheet_names)
    sheets = wb.sheet_names
    stock_sheet = st.sidebar.selectbox("First Sheet",sheets,index=0)
    index_sheet = st.sidebar.selectbox("Second Sheet",sheets,index=len(sheets)-1)
    if stock_sheet == index_sheet:
            st.warning("Pick two different sheets.")
            st.stop()
    try:
        combined = load_and_merge(uploaded.getvalue(), stock_sheet, index_sheet)
    except Exception as e:
        st.error("Could not read the file. Check the sheets have Date and Price columns.")
        st.caption(str(e))
        st.stop()



    if stock_sheet == index_sheet:
        st.warning("Pick two different sheets.")
        st.stop()
    rf = st.sidebar.number_input("Risk-free rate",value=0.07,step=0.01)
    freq = st.sidebar.selectbox("Frequency",["Daily","Weekly","Monthly"])
    start = st.sidebar.date_input("Start date :",value=combined.index.min().date())
    end = st.sidebar.date_input("End date :",value=combined.index.max().date())
    filtered = combined.loc[str(start):str(end)]

    if len(filtered) < 30 :
        st.warning("Fewer than 30 rows in this range. Results are unreliable.")
        st.stop()
    prices = resample_prices(filtered,freq)
    returns = get_returns (prices)
    n = PERIODS[freq]
    stock_ret = returns["stock_price"]
    nifty_ret = returns["nifty_price"]
    WINDOWS = {"Daily": 60, "Weekly": 26, "Monthly": 12}
    window = WINDOWS[freq]

    c1 , c2 , c3, c4 , c5 = st.columns(5)
    c1.metric("Annual Returns ",f"{calc_ann_ret(stock_ret,n):.1%}")
    c2.metric("Beta",f"{calc_beta(stock_ret,nifty_ret):.2f}")
    c3.metric("Annual Volatility ",f"{calc_ann_vol(stock_ret,n):.1%}")
    c4.metric("Alpha",f"{calc_alpha(stock_ret,nifty_ret,rf,n):.1%}")
    c5.metric("Sharpe ",f"{calc_sharpe(stock_ret,rf,n):.2f}")

    tab1,tab2,tab3, tab4, tab5, tab6, tab7 = st.tabs(["Overview","Risk","Regression","Rolling Beta","Rolling Volatility","Maximum Drawdown","Metrics summary"])

    with tab1 :
        st.subheader("Cummilative Returns")
        cum_ret = plot_cum_ret(stock_ret,nifty_ret)
        st.pyplot(cum_ret)
        plt.close(cum_ret)

    with tab2 :
           
        cum_hist = plot_ret_hist(stock_ret,"Laurus Labs")
        st.pyplot(cum_hist)
        plt.close(cum_hist)
 
    with tab3 :
           
        cum_reg = plot_sctr_reg(stock_ret,nifty_ret)
        st.pyplot(cum_reg)
        plt.close(cum_reg)

    with tab4 :
               
        cum_rol_beta = plot_rol_beta(stock_ret,nifty_ret,window)
        st.pyplot(cum_rol_beta)
        plt.close(cum_rol_beta)

    with tab5 :
                   
        cum_rol_vol = plot_rol_vol(stock_ret,nifty_ret,window)
        st.pyplot(cum_rol_vol)
        plt.close(cum_rol_vol)
    
    with tab6 :
                       
        cum_dd = plot_dd(stock_ret,nifty_ret)
        st.pyplot(cum_dd)
        plt.close(cum_dd)

    with tab7:
        st.subheader("Metrics summary")
        table = all_computed_table(stock_ret, nifty_ret, rf, n)
        st.dataframe(table.round(4))
        st.download_button(
        label="Download metrics as CSV",
        data=table.to_csv(),
        file_name="metrics.csv",
        mime="text/csv"
    )



try:
    combined = load_and_merge(uploaded.getvalue(), stock_sheet, index_sheet)
except Exception as e:
    st.error("Could not read the file. Check the sheets have Date and Price columns.")
    st.caption(str(e))
    st.stop()



if stock_sheet == index_sheet:
    st.warning("Pick two different sheets.")
    st.stop()




