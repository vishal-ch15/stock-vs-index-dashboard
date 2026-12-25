import pandas as pd 
import matplotlib.pyplot as plt
from cleaning import load_prices,merge_stock_index
from metrics import calc_rolling_beta,calc_rolling_vol,calc_beta,calc_dd_series
from metrics import get_returns
from scipy.stats import linregress


# Plotting Cummlative Returns
def plot_cum_ret(stock_ret, index_ret):
    cum_stk = (1 + stock_ret).cumprod()
    cum_indx = (1 + index_ret).cumprod()
    fig, ax = plt.subplots(figsize = (10,5))
    ax.plot (cum_stk.index,cum_stk.values, label = "Laurus labs")
    ax.plot (cum_indx.index,cum_indx.values, label = "Nifty 50")
    ax.set_title ("Cummlative Returns")
    ax.set_xlabel("Date")
    ax.set_ylabel("Growth of Rupees 1")
    ax.legend ()
    return fig

#Returns Histogram
def plot_ret_hist(returns, name="Laurus Labs"):
      fig, ax = plt.subplots(figsize = (10,5))
      ax.hist (returns,bins= 50,alpha = 0.7)
      ax.axvline(returns.mean(),color = "red",linestyle = "--",label = "Mean")
      ax.axvline(returns.quantile(0.05),color = "blue",linestyle = "--",label = "VaR 95%")
      ax.set_title (name)
      ax.set_xlabel("Daily Returns")
      ax.set_ylabel("Number of Days")
      ax.legend ()
      return fig
# Scatter Plot with regression line
def plot_sctr_reg(stock_ret, index_ret):
     result = linregress(index_ret,stock_ret) # (X = index, Y = stock)
     fig, ax = plt.subplots(figsize=(8,6))
     ax.scatter (index_ret,stock_ret, alpha=0.4)
     line_x = [index_ret.min(),index_ret.max()]
     line_y = [result.intercept + result.slope * v for v in line_x]
     ax.plot(line_x,line_y,color = "red",label = f"Beta= {result.slope:.2f}")
     ax.set_title ("Regression of Daily returns")
     ax.set_xlabel("Nifty 50 Daily returns")
     ax.set_ylabel("Laurus Labs Daily returns")
     ax.legend ()
     return fig

# Chart fo rolling Voltality
def plot_rol_vol(stock_ret,index_ret, window = 60):
     roll_stock = calc_rolling_vol(stock_ret,window)
     roll_index = calc_rolling_vol(index_ret,window)
     fig , ax = plt.subplots(figsize=(10,5))
     ax.plot (roll_stock.index,roll_stock.values, label = "Laurus labs")
     ax.plot (roll_index.index,roll_index.values, label = "Nifty 50")
     ax.axhline(roll_stock.mean(),color="grey",linestyle ="--",label = "Laurus labs Average")
     ax.axhline(roll_index.mean(),color="black",linestyle ="--",label = "Nift 50 Average")
     ax.set_title ("Rolling Volatility")
     ax.set_xlabel("Date")
     ax.set_ylabel("Annualized Volatility")
     ax.legend ()
     return fig     

# Chart for Rolling beta
def plot_rol_beta(stock_ret,index_ret,window = 60):
     roll_beta = calc_rolling_beta(stock_ret,index_ret,window)
     fig, ax = plt.subplots(figsize=(10,5))
     ax.plot(roll_beta.index,roll_beta.values,label = "Rolling Beta")
     ax.axhline(calc_beta(stock_ret,index_ret),color = "red",linestyle="--",label= "Full-period Beta")
     ax.axhline(1,color="grey",linestyle=":",label ="Beta = 1")
     ax.set_title ("Rolling Beta")
     ax.set_xlabel("Date")
     ax.set_ylabel("Annualized Beta")
     ax.legend ()
     return fig
# Drawdown
def plot_dd(stock_ret,index_ret):
     dd_stock = calc_dd_series(stock_ret)
     dd_index = calc_dd_series(index_ret)
     fig, ax = plt.subplots(figsize=(10,5))
     ax.fill_between(dd_stock.index,dd_stock.values,0,alpha = 0.4 , label = "Laurus Labs")
     ax.plot(dd_index.index,dd_index.values,color = "black",label = "Nifty 50")
     ax.set_title("Drawdown")
     ax.set_xlabel("Date")
     ax.set_ylabel("Fall from previous peak")
     ax.legend()
     return fig

def plot_growth_many (stocks,returns):
     growth = (1 + returns).cumprod()
     print('stocks received:', stocks)
     print('columns:', growth.columns.tolist())
     fig , ax = plt.subplots(figsize = (10,5))
     for s in stocks :
          print('drawing:', s)
          ax.plot(growth.index , growth[s],label = s)
     ax.plot(growth.index,growth["Index"],label = ["Index"],color = "black",linestyle = "--")
     ax.set_title ("Cummlative Returns")
     ax.set_xlabel("Date")
     ax.set_ylabel("Growth of Rupees 1")
     ax.legend ()
     return fig
def corr_heatmap(returns):
     corr = returns.corr()
     fig, ax = plt.subplots(figsize=(7, 6))
     img = ax.imshow(corr.values,cmap= "RdYlGn", vmin=-1,vmax=1)
     for i in range(len(corr)):
          for j in range(len(corr.columns)):
               ax.text(j, i, f'{corr.values[i, j]:.2f}', ha='center', va='center')
     ax.set_title("Correlation Heatmap")
     ax.set_xticks(range(len(corr.columns)))
     ax.set_xticklabels(corr.columns,rotation=45, ha='right')
     ax.set_yticks(range(len(corr.index)))
     ax.set_yticklabels(corr.index)
     fig.colorbar(img)
     return fig

def plot_risk_n_return(table):
     fig , ax = plt.subplots(figsize=(8,6))
     for s in table.columns:
          x = table.loc["Annual Volatility",s]
          y = table.loc["Annual Return",s]
          ax.scatter (x,y,s = 80)
          ax.annotate(s, (x, y), textcoords='offset points', xytext=(6, 6))
     ax.set_xlabel('Annual volatility (risk)')
     ax.set_ylabel('Annual return')
     ax.legend ()
     return fig

if __name__ == "__main__":
    File_path = r"D:\Vishal\Quant Practice\Python\Projects\Stats_Analysis\Data\raw_data.xlsx"
    wb = pd.ExcelFile(File_path)
    stock_df = load_prices(wb,"Laurus_labs","stock_price")
    nifty_df = load_prices(wb,"nifty_50","nifty_price")
    combined = merge_stock_index(stock_df,nifty_df)
    #Returns of the Data
    returns = get_returns(combined) 
    stock_ret = returns["stock_price"]
    nifty_ret = returns["nifty_price"]

    fig = plot_cum_ret(stock_ret,nifty_ret)

    laurus_hist = plot_ret_hist(stock_ret,"Laurus Labs")
    nifty50_hist = plot_ret_hist(nifty_ret,"Nifty 50")

    daily_ret_reg  = plot_sctr_reg(stock_ret,nifty_ret)
    roll_vol = plot_rol_vol(stock_ret,nifty_ret)
    roll_beta = plot_rol_beta(stock_ret,nifty_ret)
    dd_plt = plot_dd(stock_ret,nifty_ret)
    plt.show()

