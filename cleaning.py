import pandas as pd



"""print (df.head()) # Prints first 5 rows
print (df.columns) # Exact column names
print (df.shape)  #  (rows , columns)
print (df.dtypes) # prints data types

print (n50.head()) 
print (n50.columns)
print (n50.shape)  
print (n50.dtypes)
"""



#Load prices and clean function :
def load_prices(File_path,sheet_name,new_name):
    df = pd.read_excel(File_path,sheet_name=sheet_name)
    
    # To set the date type as and drop not avaliable ones
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce",dayfirst="True")
    df.dropna(subset=["Date"])

    """ 
 print("Before")
    print(df)

    print("Rows : ",len(df)) #Checks the length of the row
   
    print("Sorted ? :",df["Date"].is_monotonic_increasing) #Checks dates
    
    print("Duplicates Dates : ", df["Date"].duplicated().sum())  #checks total duplicates
   

"""
    
   


    # Sort and remove duplicate dates
    df = df.sort_values("Date")
 

# Remove the duplicates and keep the last one 
    df = df.drop_duplicates(subset="Date",keep="last")
    

#Reset the rows number
    df = df.reset_index(drop="True")

    """ print("\n After ")
        print(df)
    
        print("Rows : ",len(df)) #Checks the length of the row
    
        print("Sorted ? :",df["Date"].is_monotonic_increasing) #Checks dates
        
        print("Duplicates Dates : ", df["Date"].duplicated().sum())  #checks total duplicates """
   

   
    """
Code Meaning : 
1) .duplicated()	: Gives True for every row whose date already appeared earlier. .sum() counts the Trues.
2) .sort_values("Date")	: Reorders rows by the Date column, ascending by default.
3) drop_duplicates(subset="Date")	: Looks only at the Date column when deciding what counts as a duplicate. Without subset, it 
4) compares the whole row, so two rows with the same date but different prices would both survive.
5) keep="last" : 	When a date repeats, keep the last occurrence. The default is "first". Choose one deliberately.
6) reset_index(drop=True)	: Renumbers rows 0, 1, 2... and throws away the old messy row numbers.
"""

    """
      # Setting data type of price
        print("Before")
        print(df["Price"].dtypes)
        
    """

  

    #Remove spaces and commas and convert to string
    df["Price"] = df["Price"].astype(str).str.replace(",","",regex=False)
   

    #Then Convert to numeric and remove errors or NaN
    df["Price"] = pd.to_numeric(df["Price"],errors="coerce")
   

    """
    print("\n After")
       print(df["Price"])
       print(df["Price"].dtypes)
       
       print("Bad Values NaN :", df["Price"].isna().sum()) #Total Count of Bad Values
     
       print("\n",df["Price"].describe()) # Describes min , max and percentiles
   """
   



    """
1) .astype(str)	Turns every value into text first, so the next step works on every row, even if some were already numbers.
2) .str.replace(",", "", regex=False)	Applies a text replacement to the whole column at once. Here it removes commas. regex=False means "treat the comma as a plain character".
3) pd.to_numeric(..., errors="coerce")	Converts text to numbers. Anything it can't read becomes NaN instead of crashing.
4) .isna().sum()	Counts the NaNs, so you know how many values failed.

"""

    # Bigmoves Check :
    df_daily_change= df["Price"].pct_change()
   

   # print(df_daily_change)
  

    #Bigmoves Check
    df_bigmoves = df_daily_change[df_daily_change.abs()>0.20]

    """print("\n Suspicion Days")
        print("big move days :",df_bigmoves)
        """
    
   
    """
      #Filling the NaN values if present 
        print("Before Filling NaN values")
        print("Bad Values NaN :", df["Price"].isna().sum()) #Total Count of Bad Values
    """

  


# 1. Fill gaps with the last known price (works because data is sorted oldest -> newest)

    df["Price"] = df["Price"].ffill()


# 2. ffill cannot fill a gap at the very start (nothing before it), so drop what remains
    df = df.dropna(subset=["Price"])
   
    """
      print("\n After")
        print(df["Price"])
        print(df["Price"])
        print("Missing  Values NaN :", df["Price"].isna().sum()) #Total Count of Bad Values
    """
  


    """
1) bus[bus["Price"].isna()]	Filters to only the rows where Price is missing, so you can see which dates have gaps.
2) .ffill()	Forward fill: each NaN takes the value above it.
3) .dropna(subset=["Price"])	Removes rows where Price is still NaN. subset limits the check to that column.

"""
    
    #Renaming the columns 
    df = df[["Date","Price"]]
    df = df.rename(columns={"Price" : new_name})
    df = df.set_index ("Date")

    """
    print("df Columns :",df.columns.to_list())
        print("df Index Type :",type(df.index))
        print("df Shape :", df.shape)
        print(df.head())
    """
    

 
    return df 

#Function For Mergeing the sheets
def merge_stock_index(stock_df, nifty_df):
    combined = pd.concat([stock_df, nifty_df], axis=1, join="inner")
    return combined

#Take multiple stock sheet rename it and join into one table
def load_many(wb, stock_sheets, index_sheet):
    box = []                           
    for name in stock_sheets:         
        one_table = load_prices(wb,name,name)             
        box.append(one_table)          
    index_table = load_prices(wb,index_sheet,"Index")                
    box.append(index_table)            
    print('tables in box:', len(box))  
    many = pd.concat(box, axis=1, join='inner')
    return many


if __name__ == "__main__":
    File_path = r"D:\Vishal\Quant Practice\Python\Projects\Stats_Analysis\Data\raw_data.xlsx"
    wb = pd.ExcelFile(File_path)
    df = pd.read_excel (wb, sheet_name= "Laurus_labs")
    n50 = pd.read_excel (wb, sheet_name= "nifty_50")
    wb = pd.ExcelFile(File_path)
    stock_df = load_prices(wb, "Laurus_labs", "stock_price")
    nifty_df = load_prices(wb, "nifty_50", "nifty_price")
    combined = merge_stock_index(stock_df, nifty_df)
   








