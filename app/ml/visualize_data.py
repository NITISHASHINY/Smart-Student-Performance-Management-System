"""
Data Visualization for Student Performance Dataset
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Create figures directory
os.makedirs('ml_figures', exist_ok=True)

def load_data(filename='student_performance.csv'):
    """Load the generated dataset"""
    df = pd.read_csv(f'data/{filename}')
    print(f"✅ Loaded dataset with {df.shape[0]} rows and {df.shape[1]} columns")
    return df

def plot_distributions(df):
    """Plot distributions of numerical features"""
    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    features = ['hours_studied', 'attendance', 'previous_marks', 
                'sleep_hours', 'performance_score']
    
    for i, feature in enumerate(features):
        row = i // 3
        col = i % 3
        df[feature].hist(ax=axes[row, col], bins=30, edgecolor='black')
        axes[row, col].set_title(f'Distribution of {feature}')
        axes[row, col].set_xlabel(feature)
        axes[row, col].set_ylabel('Frequency')
    
    plt.tight_layout()
    plt.savefig('ml_figures/feature_distributions.png', dpi=100)
    plt.show()

def plot_correlation_matrix(df):
    """Plot correlation matrix of numerical features"""
    numerical_cols = ['hours_studied', 'attendance', 'previous_marks', 
                      'sleep_hours', 'performance_score', 'passed']
    
    corr_matrix = df[numerical_cols].corr()
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                square=True, linewidths=1, cbar_kws={"shrink": 0.8})
    plt.title('Feature Correlation Matrix')
    plt.tight_layout()
    plt.savefig('ml_figures/correlation_matrix.png', dpi=100)
    plt.show()

def plot_performance_by_category(df):
    """Plot performance scores by categorical features"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Performance by Department
    df.boxplot(column='performance_score', by='department', ax=axes[0,0], rot=45)
    axes[0,0].set_title('Performance Score by Department')
    axes[0,0].set_xlabel('')
    
    # Performance by Gender
    df.boxplot(column='performance_score', by='gender', ax=axes[0,1])
    axes[0,1].set_title('Performance Score by Gender')
    
    # Performance by Background
    df.boxplot(column='performance_score', by='background', ax=axes[1,0])
    axes[1,0].set_title('Performance Score by Background')
    
    # Performance by Study Habit
    study_order = ['Poor', 'Average', 'Good', 'Excellent']
    df_study = df.copy()
    df_study['study_habit'] = pd.Categorical(df['study_habit'], categories=study_order, ordered=True)
    df_study.boxplot(column='performance_score', by='study_habit', ax=axes[1,1])
    axes[1,1].set_title('Performance Score by Study Habit')
    
    plt.suptitle('')
    plt.tight_layout()
    plt.savefig('ml_figures/performance_by_category.png', dpi=100)
    plt.show()

def plot_pass_rate_by_feature(df):
    """Plot pass rate by different features"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 10))
    
    # Pass rate by Department
    dept_pass = df.groupby('department')['passed'].mean().sort_values()
    dept_pass.plot(kind='barh', ax=axes[0,0], color='skyblue')
    axes[0,0].set_title('Pass Rate by Department')
    axes[0,0].set_xlabel('Pass Rate')
    
    # Pass rate by Study Habit
    study_pass = df.groupby('study_habit')['passed'].mean()
    study_pass.plot(kind='bar', ax=axes[0,1], color='lightgreen')
    axes[0,1].set_title('Pass Rate by Study Habit')
    axes[0,1].set_ylabel('Pass Rate')
    axes[0,1].set_xticklabels(study_pass.index, rotation=45)
    
    # Pass rate by Attendance Range
    df['attendance_range'] = pd.cut(df['attendance'], bins=[50, 60, 70, 80, 90, 100])
    attend_pass = df.groupby('attendance_range')['passed'].mean()
    attend_pass.plot(kind='line', marker='o', ax=axes[1,0], color='orange')
    axes[1,0].set_title('Pass Rate by Attendance Range')
    axes[1,0].set_xlabel('Attendance Range')
    axes[1,0].set_ylabel('Pass Rate')
    axes[1,0].grid(True)
    
    # Pass rate by Hours Studied Range
    df['hours_range'] = pd.cut(df['hours_studied'], bins=[0, 2, 4, 6, 8, 10, 12])
    hours_pass = df.groupby('hours_range')['passed'].mean()
    hours_pass.plot(kind='line', marker='o', ax=axes[1,1], color='red')
    axes[1,1].set_title('Pass Rate by Hours Studied')
    axes[1,1].set_xlabel('Hours Studied Range')
    axes[1,1].set_ylabel('Pass Rate')
    axes[1,1].grid(True)
    
    plt.tight_layout()
    plt.savefig('ml_figures/pass_rate_by_feature.png', dpi=100)
    plt.show()

def main():
    """Main visualization function"""
    print("📊 Loading dataset...")
    df = load_data()
    
    print("\n📈 Plotting distributions...")
    plot_distributions(df)
    
    print("\n📈 Plotting correlation matrix...")
    plot_correlation_matrix(df)
    
    print("\n📈 Plotting performance by category...")
    plot_performance_by_category(df)
    
    print("\n📈 Plotting pass rate by feature...")
    plot_pass_rate_by_feature(df)
    
    print("\n✅ All visualizations saved to 'ml_figures/' directory")

if __name__ == "__main__":
    main()