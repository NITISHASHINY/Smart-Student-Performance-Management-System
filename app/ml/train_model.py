"""
Model Training for Student Performance Prediction
Trains multiple models and selects the best one
"""

import pandas as pd
import numpy as np
import joblib
import os
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.svm import SVR, SVC
from sklearn.metrics import mean_squared_error, r2_score, accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import cross_val_score
import json

# Create directories
os.makedirs('app/ml/models', exist_ok=True)
os.makedirs('ml_figures/models', exist_ok=True)

def load_processed_data():
    """Load the processed feature matrices"""
    X_train = pd.read_csv('data/processed/X_train.csv')
    X_test = pd.read_csv('data/processed/X_test.csv')
    y_train = pd.read_csv('data/processed/y_train.csv').values.ravel()
    y_test = pd.read_csv('data/processed/y_test.csv').values.ravel()
    y_binary_train = pd.read_csv('data/processed/y_binary_train.csv').values.ravel()
    y_binary_test = pd.read_csv('data/processed/y_binary_test.csv').values.ravel()
    
    # Convert binary targets to integers (0 or 1)
    y_binary_train = np.round(y_binary_train).astype(int)
    y_binary_test = np.round(y_binary_test).astype(int)
    
    print("="*50)
    print("LOADED PROCESSED DATA")
    print("="*50)
    print(f"✅ X_train shape: {X_train.shape}")
    print(f"✅ X_test shape: {X_test.shape}")
    print(f"✅ y_train shape: {y_train.shape}")
    print(f"✅ y_test shape: {y_test.shape}")
    print(f"✅ y_binary_train unique values: {np.unique(y_binary_train)}")
    print(f"✅ y_binary_test unique values: {np.unique(y_binary_test)}")
    print(f"✅ X_train columns: {X_train.columns.tolist()}")
    
    return X_train, X_test, y_train, y_test, y_binary_train, y_binary_test

def train_regression_models(X_train, y_train):
    """Train multiple regression models"""
    print("\n" + "="*50)
    print("TRAINING REGRESSION MODELS")
    print("="*50)
    
    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest': RandomForestRegressor(n_estimators=100, random_state=42),
        'Gradient Boosting': GradientBoostingRegressor(n_estimators=100, random_state=42),
        'SVR': SVR(kernel='rbf')
    }
    
    trained_models = {}
    results = {}
    
    for name, model in models.items():
        print(f"\n📊 Training {name}...")
        
        # Train model
        model.fit(X_train, y_train)
        trained_models[name] = model
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
        
        results[name] = {
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
        
        print(f"   CV R² Score: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
    
    return trained_models, results

def train_classification_models(X_train, y_binary_train):
    """Train multiple classification models"""
    print("\n" + "="*50)
    print("TRAINING CLASSIFICATION MODELS")
    print("="*50)
    
    # Ensure y_binary_train is integer type (0 or 1)
    y_binary_train = y_binary_train.astype(int)
    
    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'SVC': SVC(kernel='rbf', probability=True, random_state=42)
    }
    
    trained_models = {}
    results = {}
    
    for name, model in models.items():
        print(f"\n📊 Training {name}...")
        
        # Train model
        model.fit(X_train, y_binary_train)
        trained_models[name] = model
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_binary_train, cv=5, scoring='accuracy')
        
        results[name] = {
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std()
        }
        
        print(f"   CV Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std()*2:.4f})")
    
    return trained_models, results

def evaluate_regression_models(models, X_test, y_test):
    """Evaluate regression models on test set"""
    print("\n" + "="*50)
    print("REGRESSION MODEL EVALUATION")
    print("="*50)
    
    results = {}
    
    for name, model in models.items():
        # Predict
        y_pred = model.predict(X_test)
        
        # Metrics
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        r2 = r2_score(y_test, y_pred)
        
        results[name] = {
            'MSE': mse,
            'RMSE': rmse,
            'R2': r2
        }
        
        print(f"\n📊 {name}:")
        print(f"   MSE: {mse:.4f}")
        print(f"   RMSE: {rmse:.4f}")
        print(f"   R² Score: {r2:.4f}")
    
    return results

def evaluate_classification_models(models, X_test, y_binary_test):
    """Evaluate classification models on test set"""
    print("\n" + "="*50)
    print("CLASSIFICATION MODEL EVALUATION")
    print("="*50)
    
    # Ensure y_binary_test is integer type
    y_binary_test = y_binary_test.astype(int)
    
    results = {}
    
    for name, model in models.items():
        # Predict
        y_pred = model.predict(X_test)
        y_pred = y_pred.astype(int)  # Ensure predictions are integers
        y_prob = model.predict_proba(X_test)[:, 1] if hasattr(model, 'predict_proba') else None
        
        # Metrics
        accuracy = accuracy_score(y_binary_test, y_pred)
        precision = precision_score(y_binary_test, y_pred, zero_division=0)
        recall = recall_score(y_binary_test, y_pred, zero_division=0)
        f1 = f1_score(y_binary_test, y_pred, zero_division=0)
        
        results[name] = {
            'Accuracy': accuracy,
            'Precision': precision,
            'Recall': recall,
            'F1': f1
        }
        
        print(f"\n📊 {name}:")
        print(f"   Accuracy: {accuracy:.4f}")
        print(f"   Precision: {precision:.4f}")
        print(f"   Recall: {recall:.4f}")
        print(f"   F1 Score: {f1:.4f}")
        
        # Confusion Matrix
        cm = confusion_matrix(y_binary_test, y_pred)
        print(f"   Confusion Matrix:")
        print(f"      TN: {cm[0,0]:3d}  FP: {cm[0,1]:3d}")
        print(f"      FN: {cm[1,0]:3d}  TP: {cm[1,1]:3d}")
    
    return results

def select_best_model(regression_results, classification_results, regression_models, classification_models):
    """Select the best performing models"""
    print("\n" + "="*50)
    print("SELECTING BEST MODELS")
    print("="*50)
    
    # Best regression model (highest R²)
    best_reg_name = max(regression_results, key=lambda x: regression_results[x]['R2'])
    best_reg_model = regression_models[best_reg_name]
    best_reg_score = regression_results[best_reg_name]['R2']
    
    print(f"\n✅ Best Regression Model: {best_reg_name}")
    print(f"   R² Score: {best_reg_score:.4f}")
    
    # Best classification model (highest F1)
    best_clf_name = max(classification_results, key=lambda x: classification_results[x]['F1'])
    best_clf_model = classification_models[best_clf_name]
    best_clf_score = classification_results[best_clf_name]['F1']
    
    print(f"\n✅ Best Classification Model: {best_clf_name}")
    print(f"   F1 Score: {best_clf_score:.4f}")
    
    return {
        'regression': {
            'name': best_reg_name,
            'model': best_reg_model,
            'score': best_reg_score
        },
        'classification': {
            'name': best_clf_name,
            'model': best_clf_model,
            'score': best_clf_score
        }
    }

def save_models(best_models, regression_results, classification_results, feature_columns):
    """Save the trained models and metadata"""
    print("\n" + "="*50)
    print("SAVING MODELS")
    print("="*50)
    
    # Save regression model
    reg_model_path = 'app/ml/models/regression_model.pkl'
    joblib.dump(best_models['regression']['model'], reg_model_path)
    print(f"✅ Saved regression model to {reg_model_path}")
    
    # Save classification model
    clf_model_path = 'app/ml/models/classification_model.pkl'
    joblib.dump(best_models['classification']['model'], clf_model_path)
    print(f"✅ Saved classification model to {clf_model_path}")
    
    # Save feature columns
    with open('app/ml/models/feature_columns.txt', 'w') as f:
        for col in feature_columns:
            f.write(col + '\n')
    print(f"✅ Saved feature columns to app/ml/models/feature_columns.txt")
    
    # Save model metadata
    metadata = {
        'regression': {
            'model_type': best_models['regression']['name'],
            'r2_score': float(best_models['regression']['score']),
            'all_results': {k: {key: float(val) if isinstance(val, (np.float32, np.float64)) else val 
                               for key, val in v.items()} 
                           for k, v in regression_results.items()}
        },
        'classification': {
            'model_type': best_models['classification']['name'],
            'f1_score': float(best_models['classification']['score']),
            'all_results': {k: {key: float(val) if isinstance(val, (np.float32, np.float64)) else val 
                               for key, val in v.items()} 
                           for k, v in classification_results.items()}
        },
        'features': {
            'n_features': len(feature_columns),
            'feature_columns': feature_columns
        }
    }
    
    with open('app/ml/models/model_metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Saved model metadata to app/ml/models/model_metadata.json")

def test_prediction(model, feature_columns):
    """Test the model with sample data"""
    
    # Create sample data with correct feature names in the EXACT order the model expects
    sample_data = pd.DataFrame([{
        'hours_studied': 5.5,
        'attendance': 85.0,
        'previous_marks': 72.0,
        'sleep_hours': 7.0,
        'department_encoded': 2,
        'gender_encoded': 0,
        'background_encoded': 1,
        'study_habit_encoded': 2
    }])
    
    # Ensure columns are in the EXACT order the model expects
    sample_data = sample_data[feature_columns]
    
    print("\n" + "="*50)
    print("SAMPLE PREDICTION TEST")
    print("="*50)
    print(f"📊 Sample student features (in correct order):")
    for i, col in enumerate(sample_data.columns):
        print(f"   {i+1}. {col}: {sample_data[col].values[0]}")
    
    # Make prediction
    prediction = model.predict(sample_data)[0]
    print(f"\n🎯 Predicted performance score: {prediction:.2f}")
    
    return prediction

def plot_model_comparison(regression_results, classification_results):
    """Visualize model performance comparison"""
    try:
        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        
        # Regression comparison
        reg_names = list(regression_results.keys())
        reg_scores = [regression_results[n]['R2'] for n in reg_names]
        
        axes[0].barh(reg_names, reg_scores, color='skyblue')
        axes[0].set_xlabel('R² Score')
        axes[0].set_title('Regression Model Comparison')
        axes[0].axvline(x=0.8, color='red', linestyle='--', alpha=0.5)
        axes[0].set_xlim(0, 1)
        
        # Classification comparison
        clf_names = list(classification_results.keys())
        clf_scores = [classification_results[n]['F1'] for n in clf_names]
        
        axes[1].barh(clf_names, clf_scores, color='lightgreen')
        axes[1].set_xlabel('F1 Score')
        axes[1].set_title('Classification Model Comparison')
        axes[1].axvline(x=0.8, color='red', linestyle='--', alpha=0.5)
        axes[1].set_xlim(0, 1)
        
        plt.tight_layout()
        plt.savefig('ml_figures/models/model_comparison.png', dpi=100)
        print("\n✅ Saved model comparison plot to ml_figures/models/model_comparison.png")
        plt.close()
    except Exception as e:
        print(f"\n⚠️ Could not create plot: {e}")

def main():
    """Main model training pipeline"""
    print("🚀 Starting Model Training Pipeline...")
    
    # 1. Load processed data
    X_train, X_test, y_train, y_test, y_binary_train, y_binary_test = load_processed_data()
    
    # 2. Get feature columns
    feature_columns = X_train.columns.tolist()
    print(f"\n📊 Feature columns for training: {feature_columns}")
    
    # 3. Train regression models
    reg_models, reg_cv_results = train_regression_models(X_train, y_train)
    
    # 4. Train classification models
    clf_models, clf_cv_results = train_classification_models(X_train, y_binary_train)
    
    # 5. Evaluate on test set
    reg_results = evaluate_regression_models(reg_models, X_test, y_test)
    clf_results = evaluate_classification_models(clf_models, X_test, y_binary_test)
    
    # 6. Select best models
    best_models = select_best_model(reg_results, clf_results, reg_models, clf_models)
    
    # 7. Save models with feature columns
    save_models(best_models, reg_results, clf_results, feature_columns)
    
    # 8. Test prediction
    test_prediction(best_models['regression']['model'], feature_columns)
    
    # 9. Plot comparison
    plot_model_comparison(reg_results, clf_results)
    
    print("\n" + "="*50)
    print("✅ MODEL TRAINING COMPLETE!")
    print("="*50)
    print("\n📁 Generated files:")
    print("   - app/ml/models/regression_model.pkl")
    print("   - app/ml/models/classification_model.pkl")
    print("   - app/ml/models/feature_columns.txt")
    print("   - app/ml/models/model_metadata.json")
    print("   - ml_figures/models/model_comparison.png")

if __name__ == "__main__":
    main()