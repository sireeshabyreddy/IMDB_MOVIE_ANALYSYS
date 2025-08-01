import matplotlib.pyplot as plt
import seaborn as sns
import re
def visualize_rating_distribution(df):
    plt.figure(figsize=(8, 5))
    sns.histplot(df['rating'].dropna(), bins=20, kde=False, color='skyblue', edgecolor='black')
    plt.xticks(rotation=45)
    plt.title("Ratings Distribution")
    plt.xlabel("Rating")
    plt.ylabel("Frequency")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("ratings_distribution.png")
    plt.show()

def visualize_votes_by_year(df):
    # Clean the year column: extract average if it's a range, or single year if it's a year
    def clean_year(value):
        if isinstance(value, str):
            match = re.findall(r'\d{4}', value)
            if len(match) == 1:
                return int(match[0])
            elif len(match) == 2:
                return (int(match[0]) + int(match[1])) // 2  # average of range
        elif isinstance(value, (int, float)):
            return int(value)
        return None

    df['clean_year'] = df['year'].apply(clean_year)
    df = df.dropna(subset=['clean_year'])

    plt.figure(figsize=(12, 5))
    df.groupby('clean_year')['votes'].mean().sort_index().plot(kind='line', color='orange', marker='o')

    plt.title("Average Votes by Year")
    plt.xlabel("Year")
    plt.ylabel("Average Votes")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("avg_votes_by_year_line.png")
    plt.show()