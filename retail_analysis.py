# ==============================================================================
# SCRIPT START: RETAIL ANALYSIS PROJECT
# ==============================================================================

# === IMPORT LIBRARIES ===
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from mlxtend.frequent_patterns import apriori, association_rules

# === STEP 1: LOAD AND PREPROCESS DATA ===
print("--- Step 1: Loading and Preprocessing Data ---")
try:
    df = pd.read_excel('data/online_retail_II.xlsx')
    print("Dataset loaded successfully.")
except FileNotFoundError:
    print("Error: 'online_retail_II.xlsx' not found in the 'data' folder.")
    exit()

# Basic Data Preprocessing
df.dropna(subset=['Customer ID'], inplace=True)
df['Customer ID'] = df['Customer ID'].astype(int)
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
df = df[~df['Invoice'].astype(str).str.startswith('C')] # Remove cancellations
df = df[df['Quantity'] > 0] # Remove negative quantities
df = df[df['Price'] > 0] # Remove zero price items
df['TotalPrice'] = df['Quantity'] * df['Price']
print("Initial data cleaning complete.\n")


# === STEP 2: CREATE SCHEMA DATAFRAMES ===
print("--- Step 2: Creating Schema DataFrames ---")
df['InvoiceDateOnly'] = df['InvoiceDate'].dt.date
dim_date = pd.DataFrame(df['InvoiceDateOnly'].unique(), columns=['Date'])
dim_date['DateKey'] = dim_date.index
dim_customer = df[['Customer ID', 'Country']].drop_duplicates().reset_index(drop=True)
dim_customer.rename(columns={'Customer ID': 'CustomerID'}, inplace=True)
dim_product = df[['StockCode', 'Description']].drop_duplicates().reset_index(drop=True)
fact_sales = pd.merge(df, dim_date, left_on='InvoiceDateOnly', right_on='Date')
fact_sales = pd.merge(fact_sales, dim_customer, left_on='Customer ID', right_on='CustomerID')
fact_sales = fact_sales[['Invoice', 'DateKey', 'CustomerID', 'StockCode', 'Quantity', 'Price', 'TotalPrice']]
print("Schema DataFrames created.")
print("Sample of FactSales table:")
print(fact_sales.head())
print("\n")


# === STEP 3: EXPLORATORY DATA ANALYSIS (EDA) ===
print("--- Step 3: Performing Exploratory Data Analysis ---")
sns.set(style="whitegrid")

# Plot 1: Monthly Sales Trend (with warning fix)
monthly_sales = df.set_index('InvoiceDate').resample('ME')['TotalPrice'].sum()
plt.figure(figsize=(12, 6))
monthly_sales.plot(kind='line', marker='o')
plt.title('Monthly Sales Trend')
plt.ylabel('Total Sales')
plt.xlabel('Month')
plt.grid(True)
plt.tight_layout()
plt.savefig('images/monthly_sales.png')

# Plot 2: Top 10 Countries by Sales (with warning fix)
top_countries = df.groupby('Country')['TotalPrice'].sum().nlargest(10)
plt.figure(figsize=(12, 7))
sns.barplot(y=top_countries.index, x=top_countries.values, hue=top_countries.index, palette='viridis', legend=False)
plt.title('Top 10 Countries by Total Sales')
plt.xlabel('Total Sales')
plt.ylabel('Country')
plt.tight_layout()
plt.savefig('images/top_countries.png')
print("EDA plots saved to 'images' folder. Uncomment plt.show() to display them.\n")


# === STEP 4: CLASSIFICATION (CUSTOMER CHURN) ===
print("--- Step 4: Building Classification Models ---")
snapshot_date = df['InvoiceDate'].max() + pd.DateOffset(days=1)
rfm = df.groupby('Customer ID').agg({
    'InvoiceDate': lambda date: (snapshot_date - date.max()).days,
    'Invoice': 'nunique',
    'TotalPrice': 'sum'
}).rename(columns={'InvoiceDate': 'Recency', 'Invoice': 'Frequency', 'TotalPrice': 'Monetary'})
rfm['Churn'] = (rfm['Recency'] > 90).astype(int)
X = rfm[['Recency', 'Frequency', 'Monetary']]
y = rfm['Churn']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42)

# Decision Tree Model
dt_model = DecisionTreeClassifier(max_depth=5, random_state=42)
dt_model.fit(X_train, y_train)
dt_preds = dt_model.predict(X_test)
print("--- Decision Tree Results ---")
print(f"Accuracy: {accuracy_score(y_test, dt_preds):.2f}")
print(classification_report(y_test, dt_preds))

# Naïve Bayes Model
nb_model = GaussianNB()
nb_model.fit(X_train, y_train)
nb_preds = nb_model.predict(X_test)
print("--- Naïve Bayes Results ---")
print(f"Accuracy: {accuracy_score(y_test, nb_preds):.2f}")
print(classification_report(y_test, nb_preds))

# Visualization for Classification
print("--- Step 4 Visualizations ---")
plt.figure(figsize=(20, 10))
plot_tree(dt_model, feature_names=X.columns, class_names=['Not Churn', 'Churn'], filled=True, max_depth=3, fontsize=10)
plt.title("Decision Tree for Customer Churn Prediction")
plt.savefig('images/decision_tree.png')
print("Decision Tree plot saved to 'images' folder.")

cm = confusion_matrix(y_test, dt_preds)
plt.figure(figsize=(7, 5))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=['Not Churn', 'Churn'], yticklabels=['Not Churn', 'Churn'])
plt.title('Confusion Matrix - Decision Tree')
plt.ylabel('Actual')
plt.xlabel('Predicted')
plt.tight_layout()
plt.savefig('images/confusion_matrix.png')
print("Confusion Matrix heatmap saved to 'images' folder.\n")


# === STEP 5: CLUSTERING (CUSTOMER SEGMENTATION) ===
print("--- Step 5: Performing Customer Clustering ---")
X_rfm = rfm[['Recency', 'Frequency', 'Monetary']]
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_rfm)
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
rfm['Cluster'] = kmeans.fit_predict(X_scaled)
cluster_analysis = rfm.groupby('Cluster')[['Recency', 'Frequency', 'Monetary']].mean()
print("Cluster Analysis (Average RFM values per cluster):")
print(cluster_analysis)

# Visualization for Clustering
print("\n--- Step 5 Visualization ---")
plt.figure(figsize=(10, 7))
sns.scatterplot(data=rfm, x='Recency', y='Monetary', hue='Cluster', palette='viridis', s=50)
plt.title('Customer Segments (Clusters)')
plt.xlabel('Recency (Days since last purchase)')
plt.ylabel('Monetary (Total spending)')
plt.legend(title='Cluster')
plt.tight_layout()
plt.savefig('images/customer_clusters.png')
print("Customer cluster plot saved to 'images' folder.\n")


# === STEP 6: ASSOCIATION RULE MINING (APRIORI) ===
print("--- Step 6: Finding Association Rules ---")
basket_fr = (df[df['Country'] == 'France']
          .groupby(['Invoice', 'Description'])['Quantity']
          .sum().unstack().reset_index().fillna(0)
          .set_index('Invoice'))
def encode_units(x): return 1 if x > 0 else 0
basket_sets = basket_fr.applymap(encode_units)
frequent_itemsets = apriori(basket_sets, min_support=0.07, use_colnames=True)
rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
print("Top 10 Association Rules for France:")
print(rules.sort_values('confidence', ascending=False).head(10))


# ==============================================================================
# SCRIPT END
# ==============================================================================