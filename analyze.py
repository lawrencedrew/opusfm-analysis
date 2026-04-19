import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    df = pd.read_excel("data.xlsx")
    print("Shape:", df.shape)
    print("\nColumns:", df.columns.tolist())
    print("\nFirst few rows:")
    print(df.head())
    print("\nInfo:")
    print(df.info())
    print("\nDescriptive stats:")
    print(df.describe(include='all'))
    # Save summary to file
    df.describe(include='all').to_csv("summary.csv")
    # If there are numeric columns, plot correlations
    numeric = df.select_dtypes(include='number')
    if numeric.shape[1] > 1:
        corr = numeric.corr()
        plt.figure(figsize=(10,8))
        sns.heatmap(corr, annot=True, cmap='coolwarm')
        plt.title("Correlation Heatmap")
        plt.tight_layout()
        plt.savefig("correlation_heatmap.png")
        print("Saved correlation heatmap to correlation_heatmap.png")
    else:
        print("Not enough numeric columns for correlation heatmap.")

if __name__ == "__main__":
    main()
