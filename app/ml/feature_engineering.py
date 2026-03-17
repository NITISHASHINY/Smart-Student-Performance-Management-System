"""
Feature Engineering for Student Performance Prediction
- Feature selection
- Encoding categorical variables
- Feature scaling
- Train/test split
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from sklearn.model_selection import train_test_split
import joblib
import os

# Create directories for saving models and processed data
os.makedirs('app/ml/models', exist_ok=True)
os.makedirs('data/processed', exist_ok=True)

def load_data():
    """Load the raw dataset"""
    df = pd.read_csv('data/student_performance.csv')
    print(f"✅ Loaded dataset: {df.shape[0]} rows, {df.shape[1]} columns")
    return df

def analyze_features(df):
    """Analyze feature importance and correlations"""
    print("\n" + "="*50)
    print("FEATURE ANALYSIS")
    print("="*50)
    
    # Correlation with target
    target_corr = df.corr(numeric_only=True)['performance_score'].sort_values(ascending=False)
    print("\n📊 Correlation with Performance Score:")
    for feat, corr in target_corr.items():
        if feat != 'performance_score':
            print(f"   {feat}: {corr:.3f}")
    
    # Check for missing values
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print("\n⚠️ Missing values found:")
        for col, val in missing[missing > 0].items():
            print(f"   {col}: {val} missing")
    else:
        print("\n✅ No missing values found")
    
    # Data types
    print("\n📊 Data Types:")
    print(df.dtypes)
    
    return target_corr

def select_features(df, target_corr, threshold=0.1):
    """
    Select features based on correlation threshold
    Also keep categorical features needed for encoding
    """
    # Numerical features with good correlation
    numerical_features = target_corr[abs(target_corr) > threshold].index.tolist()
    if 'performance_score' in numerical_features:
        numerical_features.remove('performance_score')
    
    # IMPORTANT: Remove 'passed' from numerical features
    if 'passed' in numerical_features:
        numerical_features.remove('passed')
        print("⚠️ Removed 'passed' from numerical features (it's a target variable)")
    
    # Always include these categorical features
    categorical_features = ['department', 'gender', 'background', 'study_habit']
    
    # Features to drop (low importance)
    all_features = numerical_features + categorical_features
    features_to_drop = [col for col in df.columns if col not in all_features + ['performance_score', 'passed', 'grade', 'student_id']]
    
    print("\n" + "="*50)
    print("FEATURE SELECTION")
    print("="*50)
    print(f"\n✅ Selected Numerical Features ({len(numerical_features)}):")
    for f in numerical_features:
        print(f"   - {f}")
    
    print(f"\n✅ Selected Categorical Features ({len(categorical_features)}):")
    for f in categorical_features:
        print(f"   - {f}")
    
    if features_to_drop:
        print(f"\n🗑️ Dropped Features ({len(features_to_drop)}):")
        for f in features_to_drop:
            print(f"   - {f}")
    
    return numerical_features, categorical_features

def encode_categorical(df, categorical_features, save_encoders=True):
    """Encode categorical variables using LabelEncoder"""
    df_encoded = df.copy()
    encoders = {}
    
    print("\n" + "="*50)
    print("ENCODING CATEGORICAL VARIABLES")
    print("="*50)
    
    for feature in categorical_features:
        if feature in df.columns:
            le = LabelEncoder()
            df_encoded[feature + '_encoded'] = le.fit_transform(df[feature])
            encoders[feature] = le
            print(f"✅ Encoded {feature}: {len(le.classes_)} categories")
            print(f"   Classes: {list(le.classes_)}")
    
    # Save encoders for later use in the app
    if save_encoders:
        joblib.dump(encoders, 'app/ml/models/categorical_encoders.pkl')
        print(f"\n💾 Saved encoders to app/ml/models/categorical_encoders.pkl")
    
    return df_encoded, encoders

def scale_features(df, numerical_features, save_scaler=True):
    """Scale ONLY numerical features using StandardScaler"""
    df_scaled = df.copy()
    
    # Get ONLY numerical features that were selected
    # These are the original numerical columns, not the encoded ones
    features_to_scale = numerical_features.copy()
    
    print("\n" + "="*50)
    print("SCALING NUMERICAL FEATURES")
    print("="*50)
    print(f"Features to scale: {features_to_scale}")
    
    # Create scaler
    scaler = StandardScaler()
    
    # Fit and transform ONLY on numerical features
    if features_to_scale:
        df_scaled[features_to_scale] = scaler.fit_transform(df[features_to_scale])
        print(f"✅ Scaled {len(features_to_scale)} numerical features:")
        for f in features_to_scale:
            print(f"   - {f}")
    else:
        print("⚠️ No numerical features to scale")
    
    # Save scaler for later use
    if save_scaler and features_to_scale:
        joblib.dump(scaler, 'app/ml/models/feature_scaler.pkl')
        print(f"💾 Saved scaler to app/ml/models/feature_scaler.pkl")
        print(f"   Scaler expects {len(scaler.mean_)} features")
    
    return df_scaled, scaler

def prepare_feature_matrix(df, numerical_features, categorical_features):
    """Create final feature matrix for model training"""
    print("\n" + "="*50)
    print("CREATING FEATURE MATRIX")
    print("="*50)
    
    # Select encoded categorical columns
    encoded_cats = [f + '_encoded' for f in categorical_features if f + '_encoded' in df.columns]
    
    # Combine features
    feature_columns = numerical_features + encoded_cats
    
    # SAFETY: Remove 'passed' if it somehow got in
    if 'passed' in feature_columns:
        feature_columns.remove('passed')
        print("⚠️ Safety filter removed 'passed' from feature_columns")
    
    print(f"\n🔍 DEBUG: numerical_features = {numerical_features}")
    print(f"🔍 DEBUG: encoded_cats = {encoded_cats}")
    print(f"🔍 DEBUG: feature_columns = {feature_columns}")
    
    X = df[feature_columns]
    y = df['performance_score']
    y_binary = df['passed']
    
    print(f"\n✅ Feature Matrix Shape: {X.shape}")
    print(f"   - {len(numerical_features)} numerical features")
    print(f"   - {len(encoded_cats)} encoded categorical features")
    print(f"   - Total: {X.shape[1]} features")
    print(f"\n✅ Target Shape: {y.shape}")
    print(f"   - Regression target: performance_score (0-100)")
    print(f"   - Classification target: passed (0/1)")
    
    return X, y, y_binary, feature_columns

def split_data(X, y, y_binary, test_size=0.2, random_state=42):
    """Split data into training and testing sets"""
    print("\n" + "="*50)
    print("TRAIN/TEST SPLIT")
    print("="*50)
    
    # Split for regression
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    
    # Split for classification (using same indices)
    _, _, y_binary_train, y_binary_test = train_test_split(
        X, y_binary, test_size=test_size, random_state=random_state
    )
    
    print(f"\n✅ Training set: {X_train.shape[0]} samples ({int((1-test_size)*100)}%)")
    print(f"✅ Test set: {X_test.shape[0]} samples ({int(test_size*100)}%)")   
    return X_train, X_test, y_train, y_test, y_binary_train, y_binary_test

def save_processed_data(X_train, X_test, y_train, y_test, y_binary_train, y_binary_test, feature_columns):
    """Save processed datasets for later use"""
    print("\n" + "="*50)
    print("SAVING PROCESSED DATA")
    print("="*50)
    
    # Save as CSV
    pd.DataFrame(X_train, columns=feature_columns).to_csv('data/processed/X_train.csv', index=False)
    pd.DataFrame(X_test, columns=feature_columns).to_csv('data/processed/X_test.csv', index=False)
    pd.DataFrame(y_train, columns=['performance_score']).to_csv('data/processed/y_train.csv', index=False)
    pd.DataFrame(y_test, columns=['performance_score']).to_csv('data/processed/y_test.csv', index=False)
    pd.DataFrame(y_binary_train, columns=['passed']).to_csv('data/processed/y_binary_train.csv', index=False)
    pd.DataFrame(y_binary_test, columns=['passed']).to_csv('data/processed/y_binary_test.csv', index=False)
    
    # Save feature list
    with open('app/ml/models/feature_columns.txt', 'w') as f:
        for col in feature_columns:
            f.write(col + '\n')
    
    print(f"✅ Saved training data to data/processed/")
    print(f"✅ Saved feature list to app/ml/models/feature_columns.txt")
    
    # Print summary
    print(f"\n📊 Data Summary:")
    print(f"   Training features: {X_train.shape}")
    print(f"   Test features: {X_test.shape}")
    print(f"   Features: {feature_columns}")

def main():
    """Main feature engineering pipeline"""
    print("🚀 Starting Feature Engineering Pipeline...")
    
    # 1. Load data
    df = load_data()
    
    # 2. Analyze features
    target_corr = analyze_features(df)
    
    # 3. Select features
    numerical_features, categorical_features = select_features(df, target_corr, threshold=0.1)
    
    # 4. Encode categorical variables FIRST
    df_encoded, encoders = encode_categorical(df, categorical_features)
    
    # 5. Scale numerical features SECOND (using the encoded dataframe)
    df_scaled, scaler = scale_features(df_encoded, numerical_features)
    
    # 6. Create feature matrix
    X, y, y_binary, feature_columns = prepare_feature_matrix(df_scaled, numerical_features, categorical_features)
    
    # ... rest of the function
if __name__ == "__main__":
    main()