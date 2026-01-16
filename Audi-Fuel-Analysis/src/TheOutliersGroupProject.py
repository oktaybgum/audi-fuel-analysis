import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

pd.set_option('display.max_columns', None) # To see all the columns when printing the dataframe.
pd.set_option('display.max_rows', None) # To see all the rows when printing the dataframe.

df = pd.read_csv("synthetic_audi_car_price_dataset_dirty.csv", sep=';')
#print(df.head())
#print(df.tail())
#print(df.info())

dirty_data = df

dirty_data.columns = ["listing_id", "model", "trim", "body_type", "fuel_type", "transmission", "drivetrain",
              "color", "region", "year", "mileage_km", "engine_size_l", "horsepower", "fuel_consumption_l_per_100km"
              ,"price_euro"]  # Column names are arranged.

#print(dirty_data.duplicated().sum())
dirty_data.drop_duplicates(inplace = True) # Duplicates are deleted.

float_cols = ["mileage_km", "engine_size_l", "fuel_consumption_l_per_100km", "horsepower", "price_euro"]
dirty_data[float_cols] = df[float_cols].astype(float) # Integers in numeric variables are converted to floats.

dirty_data = dirty_data.replace(r'[*#]', '', regex=True) # * and # are deleted from all rows.

str_cols = dirty_data.select_dtypes(include='object')

for col in str_cols:
    dirty_data[col] = dirty_data[col].str.strip() # Unnecessary white spaces are deleted.

for col in str_cols:
    dirty_data[col] = dirty_data[col].str.title() # All values have been converted to title case.


#print(dirty_data["model"].value_counts())
model_fixed = {
    "Tt": "TT",
    "E-Tron Gt": "E-Tron GT"}
dirty_data["model"] = dirty_data["model"].replace(model_fixed) # Defective values of the model column are checked and fixed.
#print(dirty_data["model"].value_counts())

#print(dirty_data["trim"].value_counts())  # Defective values in the trim column are checked (Found none).

#print(dirty_data["body_type"].value_counts())
body_type_fixed = {
    "Hachback": "Hatchback",
    "Sedann": "Sedan",
    "Sportbak" : "Sportback",
    "Suv" : "SUV"}
dirty_data["body_type"] = dirty_data["body_type"].replace(body_type_fixed)  # Defective values of the body_type column are checked and fixed.
#print(dirty_data["body_type"].value_counts())

#print(dirty_data["fuel_type"].value_counts())
fuel_type_fixed = {
    "Hybrd" : "Hybrid",
    "Petorl" : "Petrol",
    "Ev" : "EV"}
dirty_data["fuel_type"] = dirty_data["fuel_type"].replace(fuel_type_fixed)  # Defective values of the fuel_type column are checked and fixed.
#print(dirty_data["fuel_type"].value_counts())

#print(dirty_data["transmission"].value_counts())
transmission_fixed = {
    "Autmatic" : "Automatic",
    "S-Tronıc" : "S-Tronic",
    "S Tronic" : "S-Tronic",
    "Manuel" : "Manual"}
dirty_data["transmission"] = dirty_data["transmission"].replace(transmission_fixed)  # Defective values of the transmission column are checked and fixed.
#print(dirty_data["transmission"].value_counts())

#print(dirty_data["drivetrain"].value_counts())
dirty_data["drivetrain"] = dirty_data["drivetrain"].str.upper()  # Strings in drivetrain column are converted to uppercase.
#print(dirty_data["drivetrain"].value_counts())

#print(dirty_data["color"].value_counts())
color_fixed = {
    "Sliver" : "Silver",
    "Gray" : "Grey"}
dirty_data["color"] = dirty_data["color"].replace(color_fixed)
#print(dirty_data["color"].value_counts())

#print(dirty_data["region"].value_counts())
region_fixed = {
    "Uk" : "UK",
    "Netherlnds" : "Netherlands",
    "Geramny" : "Germany"}
dirty_data["region"] = dirty_data["region"].replace(region_fixed)  # Defective values of the region column are checked and fixed.
#print(dirty_data["region"].value_counts())

#print(dirty_data.describe())  # Descriptive statistics are analyzed to locate outlier values.

#print(dirty_data[dirty_data["engine_size_l"] == 0] )  # Engine size of electrical vehicles disrupt descriptive statistics because their value equals to zero (Creates outliers).

#print(dirty_data["fuel_consumption_l_per_100km"].describe())  # Q3-Q1 = IQR = 2.5 is found, Q3 + 1.5*IQR gives upper limit.
"""Values above this limit are determined as an outlier(upper limit = 12.75)"""

#print(dirty_data[dirty_data["fuel_consumption_l_per_100km"] > 12.75].count().sum())  # 521 values are detected as an outlier ( Above the upper limit).
"""Since 521 is almost half the dataset,this is an odd situation. after finding so many outliers gemini is used for consulted. gemini suggested to calculate extreme outlier. which is multiplying with 3 instead of 1.5. IQR is calculated."""

#print(dirty_data["fuel_consumption_l_per_100km"].describe())  # Q3-Q1 = IQR = 2.5 was found. Q3 + 3*IQR gives upper limit
"""Values above the upper limit are determined as an outlier.(upper limit = 25.5)"""

#print(dirty_data[dirty_data["fuel_consumption_l_per_100km"] > 25.5].count().sum())  # Using the extreme outlier method outliers are reduced to 60 values

#print(dirty_data["model"].value_counts())
electrical_cars = (dirty_data["fuel_type"] == "EV")
dirty_data.loc[electrical_cars, "fuel_consumption_l_per_100km"] = dirty_data.loc[electrical_cars, "fuel_consumption_l_per_100km"] / 8.9
#print(dirty_data[dirty_data["fuel_type"] == "EV"])
"""Upon observing a discrepancy in fuel consumption units between electric and internal combustion engine vehicles, Gemini was consulted to determine the appropriate energy conversion rate.                     """
"""It was indicated that 1 liter of petrol is energetically equivalent to approximately 8.9 kWh. Consequently, to standardize the dataset, the fuel consumption values for electric vehicles were divided by 8.9. """
#print(dirty_data["fuel_consumption_l_per_100km"].describe()) # Final mean is calculated as 7.6. Final upper and lower limits will be calculated (U: 12.65, L: 2.65).

#print(dirty_data["fuel_consumption_l_per_100km"].head(30))

#print(dirty_data[dirty_data["fuel_consumption_l_per_100km"] < 2.65]) # All of them are electrical vehicles thus they are not outliers.
#print(dirty_data[dirty_data["fuel_consumption_l_per_100km"] > 12.65]["fuel_consumption_l_per_100km"])

dirty_data.loc[dirty_data["fuel_consumption_l_per_100km"] > 12.65, "fuel_consumption_l_per_100km"] = dirty_data["fuel_consumption_l_per_100km"].mean() # The outliers are set to the mean value.

#print(dirty_data[dirty_data["fuel_consumption_l_per_100km"] > 12.65]["fuel_consumption_l_per_100km"])

year_of_0_mileage = dirty_data[(dirty_data["mileage_km"] == 0)]["year"]
#print(year_of_0_mileage) # Production year of the cars that have 0 as a mileage value are checked , no issues are found.
#print(year_of_0_mileage.value_counts()) # To see how many cars are there which have 0 mileage value for each year.


#print(dirty_data["horsepower"].describe())

is_sport = dirty_data.loc[dirty_data["horsepower"] > 500, ["model", "horsepower"]]
#print(is_sport) # The models of the cars that have high horsepower are checked to see whether they are sports cars or not. no outliers are detected.

is_economic = dirty_data.loc[dirty_data["horsepower"] < 120, ["model", "horsepower"]]
#print(is_economic) # The models of the cars that have low horsepower are checked to see whether they are sport cars or not. no outliers detected

#print(dirty_data["price_euro"].describe())
"""Upper and lower limits are calculated with IQR , lower limit was below zero therefore lower boundary is not checked for outliers. model of the cars which are above the upper boundary are checked."""
#print(dirty_data.loc[dirty_data["price_euro"] > 70000, ["trim"]].value_counts()) # No odd situation is detected since the majority of these data fall into Luxury trim category.

def naPercentage(df, columnName):
    nNulls = df[columnName].isnull().sum()
    print("The column is", columnName)
    print(f" There is {nNulls} missing data.")
    rowNumber = len(df)
    percentage = nNulls / rowNumber
    percentage = percentage
    print("The percentage is:", percentage * 100 , "%")
    print()

for column in dirty_data.columns:
    naPercentage(dirty_data, column) # NA percentage of all columns are checked. all values were low.no columns will be dropped.

def fillNullsWithMeanForFloatData(df, columnName):
    meanOfColumn = df[columnName].mean()
    df[columnName] = df[columnName].fillna(meanOfColumn)

def fillNullsWithModeForStringData(df, columnName):
    modeOfColumn = df[columnName].mode()[0]
    df[columnName] = df[columnName].fillna(modeOfColumn)

string_columns = dirty_data.select_dtypes(include=["object"]).columns
float_columns = dirty_data.select_dtypes(include=["float"]).columns
integer_columns = dirty_data.select_dtypes(include=["int"]).columns
float_columns_without_engine = dirty_data[float_columns].drop(columns = "engine_size_l") # Engine Size column has 0 for EV values, which disrupted the mean. Therefore, we dealt with the Engine Size column differently.
dirty_data.loc[dirty_data["fuel_type"] == "EV", "engine_size_l"] = 0 # Since we know Electrical Vehicles have 0 engine size, we hardcoded them as 0.
mean_of_cars_non_ev = dirty_data.loc[dirty_data["fuel_type"] != "EV", "engine_size_l"].mean()
dirty_data["engine_size_l"] = dirty_data["engine_size_l"].fillna(mean_of_cars_non_ev) # We filled NA values in the engine_size_l column of the non EV cars with the mean value of the non EV cars.

"""Columns are selected according to their data types to fill their NA values."""
dirty_data.dropna(subset=["listing_id"], inplace=True) # 18 rows that did not have unique IDs were dropped to preserve data integrity.
#print(dirty_data["listing_id"].isnull().sum())


for column in string_columns:
    fillNullsWithModeForStringData(dirty_data,column)

for column in float_columns_without_engine:
    fillNullsWithMeanForFloatData(dirty_data, column)


"""NA values are filled with the correct method."""

dirty_data["year"] = dirty_data["year"].round(0).astype(int)
dirty_data.loc[:, float_columns] = dirty_data.loc[:, float_columns].round(1)
"""Values are rounded for clarity and accuracy."""

#print(dirty_data.head(40)) # Checked to see if there were any problems.

dirty_data.to_csv("clean_data.csv", index=False)

clean_data = dirty_data # Since the dirty dataset now had been cleaned, it is renamed.

"""
After constructed the plot below, we decided not to use it because it did not contribute anything to our story.

didNotUseOrder = clean_data.groupby("trim")["price_euro"].mean().sort_values(ascending = False).index
didNotUseGraph = sns.catplot(data=clean_data,    
                          x = "trim",         
                          y = "price_euro",   
                          kind = "bar",       
                          errorbar = None,    
                          order = didNotUseOrder)
"""

sns.set_context("poster")

## FIRST PLOT
bar_order = clean_data.groupby("fuel_type")["fuel_consumption_l_per_100km"].mean().sort_values(ascending = False).index
bar_plot = sns.catplot(data = clean_data,
                           x = "fuel_type",
                           y = "fuel_consumption_l_per_100km",
                           kind = "bar",
                           errorbar = None, # The python gave a "Future Warning", stating "The `ci` parameter is deprecated. Use `errorbar=None` for the same effect". Thus, we replaced ci with errorbar.
                           order = bar_order,
                           aspect = 2)
bar_plot.set_axis_labels("Fuel Type","Fuel Consumption(L/100km)", labelpad = 20)

## SECOND PLOT
scatter_plot = sns.lmplot(data = clean_data, # We used .lmplot instead of .relplot because that was the only way to obtain trend lines.
                          x = "fuel_consumption_l_per_100km",
                          y = "engine_size_l",
                          hue = "fuel_type",
                          ci = None,
                          scatter_kws = { "s" : 10, "alpha" : 1}, # To use scatter plot features with .lmplot we must use _kws method.
                          aspect = 2.5)

scatter_plot.set_axis_labels("Fuel Consumption(L/100km)", "Engine Size(L)", labelpad = 20)
sns.move_legend(scatter_plot,
           "upper left", # The location of the legend.
                title = "Fuel Type", # The title of the legend.
                bbox_to_anchor = (0.14, 0.90), # The specific location of the legend.
                fontsize = 20, # The font sizes of fuel types.
                title_fontsize = 25, # The font size of the title of the legend.
                frameon = True) # To add a frame to legend, which makes for us easier to distinct it.

## THIRD PLOT
box_plot = sns.catplot(data = clean_data,
                       x = "drivetrain",
                       y = "fuel_consumption_l_per_100km",
                       kind = "box",
                       aspect = 2)
box_plot.set_axis_labels("Drivetrain", "Fuel Consumption(L/100km)", labelpad = 20)

## FOURTH PLOT
line_plot = sns.relplot(data = clean_data,
                        x = "year",
                        y = "fuel_consumption_l_per_100km",
                        kind = "line",
                        hue = "transmission",
                        errorbar = None,
                        aspect = 2.5)
line_plot.set(xticks = clean_data["year"].unique()) # Since .relplot behaves to numerical datas continuous, we needed to set it to discrete.
line_plot.set_xticklabels(rotation = 45) # Year names might coincide with each others, so we rotated them.
line_plot.set_axis_labels("Years", "Fuel Consumption(L/100km)", labelpad=10)
sns.move_legend(line_plot,
           "lower right", # The location of the legend.
                title = "Transmission", # The title of the legend.
                bbox_to_anchor = (0.80, 0.33), # The specific location of the legend.
                fontsize = 15, # The font sizes of fuel types.
                title_fontsize = 20, # The font size of the title of the legend.
                frameon = True) # To add a frame to legend, which makes for us easier to distinct it.
plt.show()






















