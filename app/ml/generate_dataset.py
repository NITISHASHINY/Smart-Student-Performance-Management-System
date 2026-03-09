"""
Student Performance Dataset Generator
Generates synthetic student data for ML model training
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_student_data(num_students=1000):
    """
    Generate synthetic student data with features and target performance score
    """
    
    # Define possible values
    departments = ['Computer Science', 'Engineering', 'Mathematics', 'Physics', 
                   'Chemistry', 'Biology', 'Business', 'Economics']
    
    genders = ['Male', 'Female']
    backgrounds = ['Urban', 'Suburban', 'Rural']
    study_habits = ['Poor', 'Average', 'Good', 'Excellent']
    
    data = []
    
    for i in range(1, num_students + 1):
        # Basic info
        student_id = f"STU{str(i).zfill(4)}"
        department = random.choice(departments)
        gender = random.choice(genders)
        background = random.choice(backgrounds)
        
        # Features that affect performance
        hours_studied = np.random.normal(5, 2)  # hours per day (mean 5, std 2)
        hours_studied = max(0, min(12, hours_studied))  # clip to 0-12
        
        attendance = np.random.normal(85, 10)  # percentage (mean 85, std 10)
        attendance = max(50, min(100, attendance))  # clip to 50-100
        
        previous_marks = np.random.normal(70, 15)  # percentage (mean 70, std 15)
        previous_marks = max(30, min(100, previous_marks))
        
        sleep_hours = np.random.normal(7, 1.5)  # hours per day
        sleep_hours = max(4, min(10, sleep_hours))
        
        # Categorical features
        if hours_studied < 3:
            study_habit = 'Poor'
        elif hours_studied < 5:
            study_habit = 'Average'
        elif hours_studied < 8:
            study_habit = 'Good'
        else:
            study_habit = 'Excellent'
        
        # Calculate performance score (target variable)
        # Formula: weighted combination of features with some noise
        performance_score = (
            0.3 * (hours_studied / 12 * 100) +  # 30% weight to hours studied
            0.3 * attendance +                    # 30% weight to attendance
            0.2 * previous_marks +                # 20% weight to previous marks
            0.1 * (sleep_hours / 10 * 100) +      # 10% weight to sleep
            0.1 * random.uniform(0, 100)          # 10% random noise
        )
        
        # Add some departmental bias
        dept_bonus = {
            'Computer Science': 5,
            'Engineering': 3,
            'Mathematics': 2,
            'Physics': 1,
            'Chemistry': 0,
            'Biology': -1,
            'Business': -2,
            'Economics': -3
        }
        performance_score += dept_bonus[department]
        
        # Ensure score is between 0 and 100
        performance_score = max(0, min(100, performance_score))
        
        # Determine pass/fail (threshold 60)
        passed = 1 if performance_score >= 60 else 0
        grade = get_grade(performance_score)
        
        # Create record
        record = {
            'student_id': student_id,
            'department': department,
            'gender': gender,
            'background': background,
            'hours_studied': round(hours_studied, 1),
            'attendance': round(attendance, 1),
            'previous_marks': round(previous_marks, 1),
            'sleep_hours': round(sleep_hours, 1),
            'study_habit': study_habit,
            'performance_score': round(performance_score, 1),
            'grade': grade,
            'passed': passed
        }
        data.append(record)
    
    return pd.DataFrame(data)

def get_grade(score):
    """Convert numeric score to letter grade"""
    if score >= 90:
        return 'A'
    elif score >= 80:
        return 'B'
    elif score >= 70:
        return 'C'
    elif score >= 60:
        return 'D'
    else:
        return 'F'

def add_realistic_correlations(df):
    """
    Add realistic correlations between features
    """
    # Students who study more tend to have better attendance
    df['attendance'] = df.apply(
        lambda row: row['attendance'] + (row['hours_studied'] - 5) * 2, 
        axis=1
    )
    df['attendance'] = df['attendance'].clip(50, 100)
    
    # Students with better attendance have higher previous marks
    df['previous_marks'] = df.apply(
        lambda row: row['previous_marks'] + (row['attendance'] - 85) * 0.5,
        axis=1
    )
    df['previous_marks'] = df['previous_marks'].clip(30, 100)
    
    return df

def save_dataset(df, filename='student_performance.csv'):
    """Save dataset to CSV file"""
    df.to_csv(f'data/{filename}', index=False)
    print(f"✅ Dataset saved to data/{filename}")
    print(f"   Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"   Features: {', '.join(df.columns)}")

def explore_data(df):
    """Print basic statistics about the dataset"""
    print("\n" + "="*50)
    print("DATASET EXPLORATION")
    print("="*50)
    
    print(f"\n📊 First 5 rows:")
    print(df.head())
    
    print(f"\n📊 Dataset Info:")
    print(df.info())
    
    print(f"\n📊 Basic Statistics:")
    print(df.describe())
    
    print(f"\n📊 Pass Rate: {df['passed'].mean()*100:.1f}%")
    
    print(f"\n📊 Grade Distribution:")
    print(df['grade'].value_counts().sort_index())
    
    print(f"\n📊 Department Distribution:")
    print(df['department'].value_counts())

def main():
    """Main function to generate and save dataset"""
    print("🚀 Generating synthetic student dataset...")
    
    # Generate data
    df = generate_student_data(1000)
    
    # Add realistic correlations
    df = add_realistic_correlations(df)
    
    # Explore data
    explore_data(df)
    
    # Save dataset
    save_dataset(df)
    
    print("\n✅ Dataset generation complete!")

if __name__ == "__main__":
    main()