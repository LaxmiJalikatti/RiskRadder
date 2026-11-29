
from sklearn.svm import LinearSVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import RepeatedStratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline

from modules.classifier import build_pipeline, load_training_data

texts, labels = load_training_data()

# Use the same TF-IDF features as the existing model
features = build_pipeline().named_steps["features"]

models = {
    "Logistic Regression": LogisticRegression(
        max_iter=3000, C=20, class_weight="balanced"
    ),
    "SVM": LinearSVC(class_weight="balanced", C=1.0),
    "Random Forest": RandomForestClassifier(
        n_estimators=200, class_weight="balanced",
        random_state=42, n_jobs=-1
    )
}

cv = RepeatedStratifiedKFold(
    n_splits=5, n_repeats=3, random_state=42
)

print("\nMODEL COMPARISON")
print("-" * 55)

for name, model in models.items():
    pipeline = Pipeline([
        ("features", build_pipeline().named_steps["features"]),
        ("clf", model)
    ])

    scores = cross_validate(
        pipeline,
        texts,
        labels,
        cv=cv,
        scoring=["accuracy", "f1_macro"],
        n_jobs=-1
    )

    print(f"\n{name}")
    print(f"Accuracy : {scores['test_accuracy'].mean():.2%}")
    print(f"Macro F1 : {scores['test_f1_macro'].mean():.3f}")
