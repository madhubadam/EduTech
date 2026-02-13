"""
ML Model Training Module for Early Student Dropout Risk Prediction.

This module implements a Logistic Regression model to predict dropout probability.

APPROACH:
- Extracts features from student data (attendance, scores, fees)
- Trains on historical data
- Predicts dropout probability for each student

The model works alongside rule-based logic:
- Rule-based: Transparent, accountable, explainable
- ML: Data-driven predictions for pattern detection
- Final decision: Combination of both (ensembling)

This is a simple, interpretable model suitable for educational institutions.
"""

import os
import pickle
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

# Lazy imports for sklearn (only when needed)
# This prevents import errors if sklearn modules have issues
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    np = None


class StudentFeatureExtractor:
    """
    Extracts features from student data for ML model.
    
    Features Used:
    1. Attendance percentage
    2. Average test score
    3. Number of failed assessments
    4. Declining score trend
    5. Fee status (0=paid, 1=pending, 2=overdue)
    6. Days overdue on fees
    7. Number of subjects with low average
    """
    
    @staticmethod
    def extract_features(student):
        """
        Extract feature vector from student profile.
        Returns: numpy array of features
        """
        from dashboard.models import Attendance, Assessment, FeeStatus
        from django.db.models import Avg, Count, FloatField
        from django.db.models.functions import Cast
        
        features = []
        
        # 1. Attendance percentage
        total_classes = Attendance.objects.filter(student=student).count()
        if total_classes > 0:
            attended = Attendance.objects.filter(student=student, is_present=True).count()
            attendance_pct = (attended / total_classes) * 100
        else:
            attendance_pct = 50  # Default if no attendance data
        features.append(attendance_pct / 100)  # Normalize 0-1
        
        # 2. Average test score
        assessments = Assessment.objects.filter(student=student)
        if assessments.exists():
            avg_score = assessments.aggregate(Avg('score'))['score__avg']
        else:
            avg_score = 50  # Default if no assessment data
        features.append(avg_score / 100)  # Normalize 0-1
        
        # 3. Number of failed assessments
        failed_count = Assessment.objects.filter(student=student, score__lt=40).count()
        features.append(min(failed_count / 10, 1.0))  # Normalize
        
        # 4. Declining trend (1 if yes, 0 if no)
        recent = Assessment.objects.filter(student=student).order_by('-date')[:3]
        declining = 0
        if len(recent) >= 3:
            scores = [a.score for a in recent]
            if scores[0] < scores[1] and scores[1] < scores[2]:
                declining = 1
        features.append(float(declining))
        
        # 5. Fee status (numeric: 0=paid, 1=pending, 2=overdue)
        try:
            fee = FeeStatus.objects.get(student=student)
            if fee.status == 'PAID':
                fee_status_code = 0
            elif fee.status == 'PENDING':
                fee_status_code = 1
            else:  # OVERDUE or PARTIAL
                fee_status_code = 2
        except FeeStatus.DoesNotExist:
            fee_status_code = 1  # Default to pending
        features.append(fee_status_code / 2)  # Normalize 0-1
        
        # 6. Days overdue on fees
        try:
            fee = FeeStatus.objects.get(student=student)
            if fee.is_overdue:
                from datetime import date
                days_overdue = (date.today() - fee.due_date).days
                days_overdue = min(days_overdue / 180, 1.0)  # Normalize to 180 days max
            else:
                days_overdue = 0
        except FeeStatus.DoesNotExist:
            days_overdue = 0
        features.append(days_overdue)
        
        # 7. Number of subjects with low average
        subjects_with_low_avg = Attendance.objects.filter(
            student=student
        ).values('subject').annotate(
            avg_score=Avg(Cast('is_present', FloatField()))
        ).filter(avg_score__lt=0.75).count()
        features.append(min(subjects_with_low_avg / 10, 1.0))  # Normalize
        
        return np.array(features)


class RiskPredictor:
    """
    ML-based risk prediction using trained model.
    
    This class loads the trained model and makes dropout probability predictions
    for individual students.
    """
    
    def __init__(self):
        """Initialize predictor and load model."""
        self.model = None
        self.scaler = None
        self.model_path = os.path.join(settings.ML_MODEL_PATH, 'dropout_model.pkl')
        self.scaler_path = os.path.join(settings.ML_MODEL_PATH, 'scaler.pkl')
        self.load_model()
    
    def load_model(self):
        """Load trained model from disk if available."""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                with open(self.scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
                logger.info("ML model loaded successfully")
            except Exception as e:
                logger.error(f"Error loading model: {e}")
                self.model = None
                self.scaler = None
        else:
            logger.warning("Model not found. Using default prediction.")
    
    def predict(self, student):
        """
        Predict dropout probability for a student.
        
        Args:
            student: StudentProfile instance
        
        Returns:
            float: Probability between 0 and 1
        """
        try:
            # Extract features
            features = StudentFeatureExtractor.extract_features(student)
            
            # If model not available, use rule-based fallback
            if self.model is None or self.scaler is None:
                return self._fallback_prediction(student, features)
            
            # Scale features
            features_scaled = self.scaler.transform(features.reshape(1, -1))
            
            # Predict probability
            probability = self.model.predict_proba(features_scaled)[0][1]
            
            return float(probability)
        
        except Exception as e:
            logger.error(f"Prediction error for student: {e}")
            return 0.5  # Return neutral prediction on error

    def _fallback_prediction(self, student, features):
        """
        Fallback rule-based prediction when ML model is not available.
        
        Uses simple heuristics based on extracted features.
        """
        attendance, avg_score, failed_ratio, declining, fee_status, days_overdue, low_subjects = features
        
        # Simple rule: combine features with weights
        risk_score = 0
        
        if attendance < 0.75:
            risk_score += 0.3
        
        if avg_score < 0.5:
            risk_score += 0.25
        
        if failed_ratio > 0.2:
            risk_score += 0.2
        
        if declining > 0.5:
            risk_score += 0.15
        
        if fee_status > 0.5:
            risk_score += 0.1
        
        # Clamp to 0-1
        dropout_prob = min(risk_score, 1.0)
        
        return dropout_prob


class ModelTrainer:
    """
    Train ML model on historical student data.
    
    This class creates synthetic training data or uses real historical data
    to train a prediction model.
    
    Can be run once during initial setup using:
        python manage.py shell
        >>> from ml.model_training import ModelTrainer
        >>> trainer = ModelTrainer()
        >>> trainer.train()
    """
    
    def __init__(self):
        """Initialize trainer."""
        self.model = None
        self.scaler = None
        self.model_path = os.path.join(settings.ML_MODEL_PATH, 'dropout_model.pkl')
        self.scaler_path = os.path.join(settings.ML_MODEL_PATH, 'scaler.pkl')
    
    def generate_synthetic_data(self, n_samples=100):
        """
        Generate synthetic training data if real data is insufficient.
        
        This creates 100 sample students with realistic features and labels.
        In production, this would be replaced with real historical data.
        
        Args:
            n_samples: Number of synthetic samples to generate
        
        Returns:
            X: Feature matrix (n_samples, n_features)
            y: Labels (1=dropout, 0=completed)
        """
        np.random.seed(42)
        
        X = np.zeros((n_samples, 7))  # 7 features
        y = np.zeros(n_samples)
        
        for i in range(n_samples):
            # Generate features with realistic correlations
            attendance = np.random.normal(0.75, 0.15)  # Mean 75%, std 15%
            avg_score = np.random.normal(60, 20)  # Mean 60%, std 20%
            failed_ratio = np.random.exponential(0.1)  # Right-skewed
            declining = np.random.choice([0, 1], p=[0.8, 0.2])
            fee_status = np.random.choice([0, 0.5, 1], p=[0.6, 0.2, 0.2])
            days_overdue = np.random.exponential(20) if fee_status > 0 else 0
            low_subjects = np.random.poisson(1) / 10  # Poisson with lambda=1
            
            # Normalize
            attendance = max(0, min(1, attendance / 100))
            avg_score = max(0, min(1, avg_score / 100))
            failed_ratio = min(1, failed_ratio)
            days_overdue = min(1, days_overdue / 180)
            
            features = [attendance, avg_score, failed_ratio, declining, fee_status, days_overdue, low_subjects]
            X[i] = features
            
            # Determine label based on features (inverse risk)
            # High attendance + high scores + no fees = not dropout (0)
            # Low attendance + low scores + overdue fees = dropout (1)
            risk = (1 - attendance) * 0.3 + (1 - avg_score) * 0.35 + fee_status * 0.2 + declining * 0.15
            y[i] = 1 if risk > 0.5 else 0
        
        return X, y
    
    def get_real_data(self):
        """
        Extract features and labels from real student data.
        
        Returns:
            X: Feature matrix
            y: Labels (1 if student is at-risk/dropout, 0 otherwise)
        """
        from dashboard.models import StudentProfile
        
        students = StudentProfile.objects.filter(is_active=True)
        
        if len(students) < 10:
            # Not enough real data, use synthetic
            logger.warning("Insufficient real data. Using synthetic data for training.")
            return self.generate_synthetic_data()
        
        X = []
        y = []
        
        for student in students:
            features = StudentFeatureExtractor.extract_features(student)
            X.append(features)
            
            # Determine label: 1 if student is high risk, 0 otherwise
            from dashboard.models import RiskAssessment
            try:
                risk = RiskAssessment.objects.get(student=student)
                label = 1 if risk.final_risk_level == 'HIGH' else 0
            except RiskAssessment.DoesNotExist:
                label = 0  # Default: not high risk
            
            y.append(label)
        
        return np.array(X), np.array(y)
    
    def train(self, use_real_data=True):
        """
        Train the dropout prediction model.
        
        Args:
            use_real_data: If True, use real student data. If False, use synthetic data.
        
        Returns:
            dict: Training metrics
        """
        # Lazy import sklearn modules
        try:
            from sklearn.model_selection import train_test_split
            from sklearn.linear_model import LogisticRegression
            from sklearn.preprocessing import StandardScaler
            from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
        except ImportError as e:
            logger.error(f"Required ML packages not installed: {e}")
            return {'error': 'sklearn not installed'}
        
        print("Loading training data...")
        
        if use_real_data:
            X, y = self.get_real_data()
        else:
            X, y = self.generate_synthetic_data(n_samples=150)
        
        print(f"Data shape: {X.shape}, Classes: {np.unique(y)}")
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y if len(np.unique(y)) > 1 else None
        )
        
        print(f"Training set: {X_train.shape[0]}, Test set: {X_test.shape[0]}")
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Logistic Regression model
        print("Training Logistic Regression model...")
        self.model = LogisticRegression(
            max_iter=1000,
            random_state=42,
            class_weight='balanced',  # Handle class imbalance
        )
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)
        
        metrics = {
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred, zero_division=0),
            'recall': recall_score(y_test, y_pred, zero_division=0),
            'f1': f1_score(y_test, y_pred, zero_division=0),
        }
        
        print("\nTraining Results:")
        print(f"  Accuracy:  {metrics['accuracy']:.3f}")
        print(f"  Precision: {metrics['precision']:.3f}")
        print(f"  Recall:    {metrics['recall']:.3f}")
        print(f"  F1-Score:  {metrics['f1']:.3f}")
        
        # Save model
        self._save_model()
        
        return metrics
    
    def _save_model(self):
        """Save trained model and scaler to disk."""
        os.makedirs(settings.ML_MODEL_PATH, exist_ok=True)
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        with open(self.scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
        
        print(f"\nModel saved to {self.model_path}")
        print(f"Scaler saved to {self.scaler_path}")
        
        logger.info("Model training complete and saved")
