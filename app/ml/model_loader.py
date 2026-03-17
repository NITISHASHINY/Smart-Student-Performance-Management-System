"""
Model Loader for Flask Integration
Loads trained models and makes predictions
"""

import joblib
import pandas as pd
import numpy as np
import os

class ModelLoader:
    def __init__(self):
        """Load all models and preprocessors"""
        self.models_dir = os.path.join(os.path.dirname(__file__), 'models')
        
        # Load regression model
        self.reg_model = joblib.load(os.path.join(self.models_dir, 'regression_model.pkl'))
        
        # Load classification model
        self.clf_model = joblib.load(os.path.join(self.models_dir, 'classification_model.pkl'))
        
        # Load encoders and scaler
        self.encoders = joblib.load(os.path.join(self.models_dir, 'categorical_encoders.pkl'))
        self.scaler = joblib.load(os.path.join(self.models_dir, 'feature_scaler.pkl'))
        
        # Get the exact feature order from the model
        self.feature_order = self.reg_model.feature_names_in_.tolist()
        
        # Store feature categories for scaling
        self.numerical_features = ['hours_studied', 'attendance', 'previous_marks', 'sleep_hours']
        self.categorical_features = ['department_encoded', 'gender_encoded', 'background_encoded', 'study_habit_encoded']
        
        print(f"✅ Loaded regression model: {type(self.reg_model).__name__}")
        print(f"✅ Loaded classification model: {type(self.clf_model).__name__}")
        print(f"✅ Loaded {len(self.encoders)} categorical encoders")
        print(f"✅ Loaded scaler for {len(self.scaler.mean_)} numerical features")
        print(f"✅ Feature order: {self.feature_order}")
    
    def preprocess_student(self, student_data):
        """
        Preprocess a single student record for prediction
        
        Args:
            student_data: dict with raw student data
        """
        print("\n🔍 DEBUG - Input student_data:", student_data)
        
        # Create DataFrame
        df = pd.DataFrame([student_data])
        
        # Encode categorical features
        for cat_feature, encoder in self.encoders.items():
            if cat_feature in df.columns:
                col_name = cat_feature + '_encoded'
                try:
                    df[col_name] = encoder.transform(df[cat_feature])
                except Exception as e:
                    print(f"   Encoding error for {cat_feature}: {e}")
                    df[col_name] = 0
        
        # Create dataframe with ALL features in EXACT order the model expects
        X = pd.DataFrame(index=df.index)
        for feature in self.feature_order:
            if feature in df.columns:
                X[feature] = df[feature]
            else:
                X[feature] = 0
        
        print("🔍 DEBUG - Features before scaling:", X.values.tolist())
        print("🔍 DEBUG - Feature columns:", X.columns.tolist())
        
        # Scale ONLY numerical features, leave encoded ones unchanged
        X_scaled = X.copy()
        X_scaled[self.numerical_features] = self.scaler.transform(X[self.numerical_features])
        
        print("🔍 DEBUG - Features after scaling:", X_scaled.values.tolist())
        
        return X_scaled.values
    
    def predict_performance(self, student_data):
        """
        Predict performance score and pass probability
        
        Args:
            student_data: dict with keys: attendance, hours_studied, 
                         previous_marks, sleep_hours, department, 
                         gender, background, study_habit
        """
        X = self.preprocess_student(student_data)
        
        # Regression prediction
        score = self.reg_model.predict(X)[0]
        
        # Classification prediction
        pass_prob = self.clf_model.predict_proba(X)[0][1]
        
        # Determine risk level
        if score < 60:
            risk = 'high'
        elif score < 75:
            risk = 'medium'
        else:
            risk = 'low'
        
        return {
            'predicted_score': round(float(score), 1),
            'pass_probability': round(float(pass_prob) * 100, 1),
            'risk_level': risk,
            'grade': self._score_to_grade(score)
        }
    
    def _score_to_grade(self, score):
        """Convert score to letter grade"""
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
    
    def batch_predict(self, students_df):
        """Predict for multiple students"""
        # Preprocess all students
        X_list = []
        for _, row in students_df.iterrows():
            X_list.append(self.preprocess_student(row.to_dict()))
        X = np.vstack(X_list)
        
        scores = self.reg_model.predict(X)
        probs = self.clf_model.predict_proba(X)[:, 1]
        
        return pd.DataFrame({
            'predicted_score': scores,
            'pass_probability': probs,
            'risk_level': ['high' if s < 60 else 'medium' if s < 75 else 'low' for s in scores]
        })

# Singleton instance
_model_loader = None

def get_model_loader():
    """Get or create the model loader singleton"""
    global _model_loader
    if _model_loader is None:
        _model_loader = ModelLoader()
    return _model_loader

# Test the loader
if __name__ == "__main__":
    loader = get_model_loader()
    
    # Sample student
    sample = {
        'attendance': 85,
        'hours_studied': 5.5,
        'previous_marks': 72,
        'sleep_hours': 7,
        'department': 'Computer Science',
        'gender': 'Male',
        'background': 'Urban',
        'study_habit': 'Good'
    }
    
    result = loader.predict_performance(sample)
    print("\n📊 Sample Prediction:")
    for k, v in result.items():
        print(f"   {k}: {v}")