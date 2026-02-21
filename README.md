# Retail Analysis Project - DMBI

This project performs comprehensive retail data analysis using machine learning techniques including classification, clustering, and association rule mining on the Online Retail II dataset.

## Project Structure
```
DMBI PROJECT/
├── data/
│   └── online_retail_II.xlsx (dataset - see instructions below)
├── images/
│   ├── monthly_sales.png
│   ├── top_countries.png
│   ├── decision_tree.png
│   ├── confusion_matrix.png
│   └── customer_clusters.png
├── retail_analysis.py (main analysis script)
└── README.md
```

## Dataset Required

This project requires the **Online Retail II** dataset. You need to download and place it in the `data/` folder.

### Where to get the dataset:
1. **UCI Machine Learning Repository**: https://archive.ics.uci.edu/ml/datasets/Online+Retail+II
2. **Kaggle**: Search for "Online Retail II" dataset
3. **Alternative**: Use the original "Online Retail" dataset from UCI if Online Retail II is not available

### Dataset placement:
- Download the Excel file (`online_retail_II.xlsx`)
- Place it in the `data/` folder
- The file path should be: `data/online_retail_II.xlsx`

## Analysis Steps Performed

### 1. Data Loading and Preprocessing
- Loads the Excel dataset
- Removes null customer IDs
- Filters out cancelled orders (Invoice starting with 'C')
- Removes negative quantities and zero prices
- Creates TotalPrice column

### 2. Schema Creation
- Creates dimensional tables (Date, Customer, Product)
- Creates fact table (Sales) following star schema design

### 3. Exploratory Data Analysis (EDA)
- Monthly sales trend visualization
- Top 10 countries by sales analysis
- Saves plots to `images/` folder

### 4. Classification (Customer Churn Prediction)
- Creates RFM (Recency, Frequency, Monetary) features
- Implements Decision Tree and Naïve Bayes classifiers
- Evaluates model performance with accuracy and classification reports
- Visualizes decision tree and confusion matrix

### 5. Clustering (Customer Segmentation)
- Performs K-means clustering on RFM features
- Creates 4 customer segments
- Visualizes customer clusters

### 6. Association Rule Mining
- Uses Apriori algorithm to find frequent itemsets
- Generates association rules for France market
- Identifies product purchase patterns

## Requirements

The following Python packages are required (automatically installed):
- pandas
- matplotlib
- seaborn
- scikit-learn
- mlxtend
- openpyxl

## How to Run

1. **Ensure dataset is in place**: Download `online_retail_II.xlsx` and place it in the `data/` folder
2. **Run the analysis**: Execute the main script:
   ```
   python retail_analysis.py
   ```
3. **View results**: 
   - Console output shows analysis results
   - Generated plots are saved in the `images/` folder

## Expected Output

### Console Output:
- Data loading confirmation
- Schema DataFrame samples
- Classification model accuracies and reports
- Cluster analysis results
- Top association rules

### Generated Visualizations:
- `monthly_sales.png`: Line chart showing sales trends over time
- `top_countries.png`: Bar chart of top 10 countries by sales
- `decision_tree.png`: Decision tree visualization for churn prediction
- `confusion_matrix.png`: Heatmap of classification results
- `customer_clusters.png`: Scatter plot of customer segments

## Dataset Information

The Online Retail II dataset contains:
- **Invoice**: Invoice number
- **StockCode**: Product code
- **Description**: Product description
- **Quantity**: Quantity purchased
- **InvoiceDate**: Date and time of transaction
- **Price**: Unit price
- **Customer ID**: Unique customer identifier
- **Country**: Customer's country

## Troubleshooting

**Dataset not found error**: 
- Ensure `online_retail_II.xlsx` is in the `data/` folder
- Check file name spelling and extension

**Import errors**: 
- Ensure all required packages are installed
- Run: `pip install pandas matplotlib seaborn scikit-learn mlxtend openpyxl`

**Memory issues**: 
- The dataset is large; ensure sufficient RAM
- Consider sampling the data for testing purposes

## Project Features

- **Complete ETL Pipeline**: Data extraction, transformation, and loading
- **Star Schema Design**: Proper data warehouse structure
- **Multiple ML Techniques**: Classification, clustering, and association rules
- **Comprehensive Visualization**: Charts and plots for all analyses
- **Production-Ready Code**: Error handling and proper structure