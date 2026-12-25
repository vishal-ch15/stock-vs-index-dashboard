import pandas as pd
from cleaning import load_prices,merge_stock_index
from scipy.stats import linregress

def get_returns(prices):
    returns = prices.pct_change()
    returns = returns.dropna()
    return returns

#Calculate Range
def calc_range(values):
    return values.max()-values.min()

#Calculate mean
def calc_mean(returns):
    return returns.mean()

#Calculate Median
def calc_median(returns):
    return returns.median()

#Calculate standard deviation
def calc_std(returns):
    return returns.std()

#Calculate Variance
def calc_var(returns):
    return returns.var()

# Geometric Mean
def calc_geom(returns):
    geo = (1+ returns).prod() ** (1/len(returns))-1
    return geo

#Calculate CAGR
def calc_cagr(prices):
    start_price = prices.iloc[0]
    end_price = prices.iloc[-1]
    last_price = prices.index[-1]-prices.index[0]
    days = (prices.index[-1] - prices.index[0]).days #Dates is already index here and converting it to dates
    years = days / 365.25
    print("start:", start_price, "end:", end_price)
    print("days:", days, "years:", years)
    cagr = (end_price/start_price) ** (1 / years ) - 1 
    return cagr

# Calculate annualized returns
def calc_ann_ret(returns,periods = 252):
    geo = calc_geom(returns)
    ann_ret = (1 + geo) ** periods - 1
    return ann_ret

# Calculate Beta
def calc_beta(stock_ret,index_ret):
    cov = stock_ret.cov(index_ret)
    var = calc_var(index_ret)
    beta = cov / var
    return beta

# Calculate alpha (Rf = 10Y Gsec)
def calc_alpha(stock_ret,index_ret,rf =0.07,periods = 252):
    stock_ann = calc_ann_ret(stock_ret,periods)
    index_ret_ann = calc_ann_ret(index_ret,periods)
    beta = calc_beta(stock_ret,index_ret)
    excepted = rf + beta * (index_ret_ann - rf)
    alpha = stock_ann - excepted
    return alpha

#Calculate Rsquare
def calc_rsquare(stock_ret,index_ret):
    corr = stock_ret.corr(index_ret)
    r2 =  corr**2
    return r2

#Calculate annual voltality 
def calc_ann_vol(returns,periods = 252):
    annual_vol = calc_std(returns)*periods**0.5
    return annual_vol 

#Calculate Sharpe Ratio
def calc_sharpe(returns,rf = 0.07,periods = 252):
    ann_ret = calc_ann_ret(returns,periods)
    ann_vol = calc_ann_vol(returns,periods)
    sharpe = (ann_ret-rf)/ann_vol
    return sharpe

# Calculate Sortino
def calc_sortino(returns,rf =0.07, periods = 252):
    ann_ret = calc_ann_ret(returns,periods)
    down = returns[returns<0]
    down_dev = down.std()*periods**0.5
    sortino = (ann_ret-rf)/down_dev
    return sortino

# Drawdown series
def calc_dd_series(returns):
    cum = (1 + returns).cumprod()
    peak = cum.cummax()
    dd = cum / peak -1 
    return dd

# Max drawdown
def calc_max_dd(returns):
   dd =  calc_dd_series(returns)
   return dd.min() #Maximum down level

# Tracking Error
def calc_tracking_error(stock_ret,index_ret,periods=252):
    active = stock_ret - index_ret
    te = active.std() * periods ** 0.5
    return te

#Information Ratio
def calc_information_ratio (stock_ret,index_ret,periods = 252):
    stock_ann = calc_ann_ret(stock_ret,periods)
    index_ann = calc_ann_ret(index_ret,periods)
    te = calc_tracking_error(stock_ret,index_ret,periods)
    ir = (stock_ann - index_ann)/ te
    return ir

# Skewwness
def calc_skew(returns):
    return returns.skew()

# Kurtosis
def calc_kurt(returns):
    return returns.kurt()

#Value at Risk
def calc_var_95(returns):
    return returns.quantile(0.05)

#Rolling Voltality
def calc_rolling_vol(returns,window = 60, periods = 252):
    rolling_std = returns.rolling(window).std()
    roll_vol = rolling_std * periods** 0.5
    return roll_vol

#Rolling Beta
def calc_rolling_beta(stock_ret,index_ret,window = 60):
    roll_cov = stock_ret.rolling(window).cov(index_ret)
    roll_var = index_ret.rolling(window).var()
    roll_beta = roll_cov / roll_var
    return roll_beta

# Total table 
def all_computed_table(stock_ret,index_ret,rf = 0.07, periods = 252):
    results = {
        "Daily Mean": {"stock":calc_mean(stock_ret), "Index":calc_mean(index_ret)},
        "Geometric Mean": {"stock":calc_geom(stock_ret), "Index":calc_geom(index_ret)},
        "Daily Std": {"stock":calc_std(stock_ret), "Index":calc_std(index_ret)},
        "Variance": {"stock":calc_var(stock_ret), "Index":calc_var(index_ret)},
        "Annual Return": {"stock":calc_ann_ret(stock_ret, periods), "Index":calc_ann_ret(index_ret, periods)},
        "Annual Volatility": {"stock":calc_ann_vol(stock_ret, periods), "Index":calc_ann_vol(index_ret, periods)},
        "Sharpe Ratio": {"stock":calc_sharpe(stock_ret, rf, periods), "Index":calc_sharpe(index_ret, rf, periods)},
        "Sortino": {"stock":calc_sortino(stock_ret,rf, periods), "Index":calc_sortino(index_ret,rf, periods)},
        "Max drawdown": {"stock":calc_max_dd(stock_ret), "Index":calc_max_dd(index_ret)},
        "Skewness": {"stock":calc_skew(stock_ret), "Index":calc_skew(index_ret)},
        "Kurtosis": {"stock":calc_kurt(stock_ret), "Index":calc_kurt(index_ret)},
        "VaR at 95%": {"stock":calc_var_95(stock_ret), "Index":calc_var_95(index_ret)},
        "Beta": {"stock":calc_beta(stock_ret,index_ret), "Index":calc_beta(index_ret,index_ret)},
        "Alpha": {"stock":calc_alpha(stock_ret,index_ret,rf, periods), "Index":calc_alpha(index_ret,index_ret,rf, periods)}
    }
    return pd.DataFrame(results).T
# Covert daily returns to weekly and monthly
PERIODS = {"Daily":252,"Weekly":52,"Monthly":12}
def resample_prices(prices, freq= "Daily"):
    if freq == "Daily" : 
        resampled = prices
    elif freq == "Weekly":
        resampled = prices.resample("W").last()
    elif freq == "Monthly":
        resampled = prices.resample("ME").last()
    else:
        resampled = prices
    resampled = resampled.dropna()

    return resampled

def compare_all_stks_met(returns,stocks,rf=0.07,periods = 252):
    results = {}
    for s in stocks + ["Index"]:
        results[s]={
        "Annual Return" : calc_ann_ret(returns[s],periods),
        "Annual Volatility" : calc_ann_vol (returns[s],periods),
        "Beta"              : calc_beta (returns[s],returns["Index"]),
        "Alpha"             : calc_alpha (returns[s],returns["Index"],rf,periods),
        "Sharpe"            : calc_sharpe (returns[s],rf,periods),
        "Max drawdown"      : calc_max_dd(returns[s])
    }
    return pd.DataFrame(results)




if __name__ == "__main__" :
    File_path = r"D:\Vishal\Quant Practice\Python\Projects\Stats_Analysis\Data\raw_data.xlsx"
    wb = pd.ExcelFile(File_path)
    
    stock_df = load_prices(wb,"Laurus_labs","stock_price")
    nifty_df = load_prices(wb,"nifty_50","nifty_price")
    combined = merge_stock_index(stock_df,nifty_df)
    #Returns of the Data
    returns = get_returns(combined) 
    
    print("Returns First Rows: ",returns.head())
    print("Shape of the Dataframe : ",returns.shape)
    print("Columns of the Dataframe :",returns.columns.tolist())
    print (calc_range(returns))

    
    stock_ret = returns["stock_price"]
    nifty_ret = returns["nifty_price"]

    print("Laurus labs stock returns mean : ",calc_mean(stock_ret))
    print("Laurus labs stock returns median: ",calc_median(stock_ret))
    print("Laurus labs stock returns Geometric Mean: ",calc_geom(stock_ret))

    print("Laurus labs stock returns standard deviation : ",calc_std(stock_ret))
    print("Laurus labs stock returns Variance : ",calc_var(stock_ret))
    print("Laurus labs stock CAGR :",calc_cagr(combined["stock_price"]))
    print("Laurus labs stock Annualized returns :",calc_ann_ret(stock_ret))
   
    print("------------------------------------------------------------------")
    print("NIFTY 50 Index returns mean : ",calc_mean(nifty_ret))
    print("NIFTY 50 Index returns median: ",calc_median(nifty_ret))
    print("NIFTY 50 Index returns Geometric Mean: ",calc_geom(nifty_ret))
    print("NIFTY 50 Index returns standard deviation : ",calc_std(nifty_ret))
    print("NIFTY 50 Index returns Variance : ",calc_var(nifty_ret))
    print("NIFTY 50 Index returns CAGR : ",calc_cagr(combined["nifty_price"]))
    print("NIFTY 50 Index Annualized returns :",calc_ann_ret(nifty_ret))
    print("------------------------------------------------------------------")

    # Hand Check : sum of the squared gaps from the mean, divided by n-1
    gap_stock = stock_ret - stock_ret.mean()
    gap_nifty = nifty_ret - nifty_ret.mean()
    print("Hand Variance of Laurus Labs:", (gap_stock**2).sum()/ (len(stock_ret)-1))
    print("Hand Variance of Nifty 50 :", (gap_nifty**2).sum()/ (len(nifty_ret)-1))
    print("------------------------------------------------------------------")
    print("Laurus labs stock Beta to Nifty 50 :",calc_beta(stock_ret,nifty_ret))
    print("Laurus labs stock Correlation to Nifty 50 :",stock_ret.corr(nifty_ret))
    result = linregress(nifty_ret,stock_ret)
    print("Linregress Slope:",result.slope)
    print("Linregress Intercept:",result.intercept)
    print("Laurus labs stock Rsquare to Nifty 50 :",calc_rsquare(stock_ret,nifty_ret))
    print("Laurus labs stock Alpha to Nifty 50 :",calc_alpha(stock_ret,nifty_ret,rf=0.07))
    print("Laurus labs stock Sharpe Ratio :",calc_sharpe(stock_ret,rf=0.07))
    print("Nifty 50 Index Sharpe Ratio :",calc_sharpe(nifty_ret,rf=0.07))
    print("Laurus labs stock Sortino Ratio :",calc_sortino(stock_ret,rf=0.07,periods=252))
    print("Nifty 50 Index Sortino Ratio :",calc_sortino(nifty_ret,rf=0.07,periods = 252))
    print("Laurus labs stock Max drawdown :",calc_max_dd(stock_ret))
    print("Nifty 50 Index Max drawdown :",calc_max_dd(nifty_ret))
    print("Laurus labs stock Skewness :",calc_skew(stock_ret))
    print("Nifty 50 Index Skewness :",calc_skew(nifty_ret))
    print("Laurus labs stock Kurtosis :",calc_kurt(stock_ret))
    print("Nifty 50 Index Kurtosis :",calc_kurt(nifty_ret))
    print("Laurus labs stock Variance at 95% confidence level :",calc_var_95(stock_ret))
    print("Nifty 50 Index Variance at 95% confidence level :",calc_var_95(nifty_ret))
    print("Tracking Error :",calc_tracking_error(stock_ret,nifty_ret,periods=252))
    print("Information Ratio:",calc_information_ratio(stock_ret,nifty_ret))
    print("Laurus labs stock Rolling Voltality :",calc_rolling_vol(stock_ret,window=60,periods=252))
    print("Nifty 50 Index Rolling Voltality :",calc_rolling_vol(nifty_ret,window=60,periods=252))
    print("Laurus labs stock Rolling Beta to Nifty 50 :",calc_rolling_beta(stock_ret,nifty_ret,window=60))

    print("------------------------------------------------------------------")
    print("NaN count vol:", calc_rolling_vol(stock_ret,window=60,periods=252).isna().sum())      # expect 59
    print("NaN count beta:", calc_rolling_beta(stock_ret,nifty_ret,window=60).isna().sum())    # expect 59
    print("Vol min/max:", calc_rolling_vol(stock_ret,window=60,periods=252).min(), calc_rolling_vol(stock_ret,window=60,periods=252).max())
    print("Vol max date:", calc_rolling_vol(stock_ret,window=60,periods=252).idxmax())
    print("Beta min/max:", calc_rolling_beta(stock_ret,nifty_ret,window=60).min(), calc_rolling_beta(stock_ret,nifty_ret,window=60).max())
    print("Beta max date:",calc_rolling_beta(stock_ret,nifty_ret,window=60).idxmax())
    print("------------------------------------------------------------------")
    table = all_computed_table(stock_ret,nifty_ret,rf = 0.05)
    print(table.round(4))

    for f in ["Daily","Weekly","Monthly"]:
        p = resample_prices(combined,f)
        r = get_returns(p)
        n = PERIODS[f]
        print(f,"rows:",len(r),
              "beta:", round(calc_beta(r["stock_price"], r["nifty_price"]),5),
             "ann vol:", round(calc_ann_vol(r["stock_price"],n),3)
              )
    m_ret = get_returns(resample_prices(combined, "Monthly"))
    t = all_computed_table(m_ret["stock_price"], m_ret["nifty_price"], 0.07, 12)
    print(t.loc[["Annual Return", "Sharpe Ratio", "Alpha"]])
    
 




    









