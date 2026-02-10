import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import LabelEncoder

# Load the binary dataset and the mapping dataset
binary_dataset_path = "Binary_Dietary_Dataset.xlsx"  # Update with your file path
mapping_path = "Diet_Plan_Mapping.xlsx"  # Update with your mapping file path

# Read the datasets
binary_data = pd.read_excel(binary_dataset_path)
mapping_data = pd.read_excel(mapping_path)

# Ensure that the mapping data is indexed by 'Diet_Plan_Label'
mapping_data.set_index("Diet_Plan_Label", inplace=True)

# Features (symptoms) and target (Diet_Plan_Label)
X = binary_data.drop(columns=["Diet_Plan_Label"])
y = binary_data["Diet_Plan_Label"]

# Encode the target labels into numeric values if they are categorical
label_encoder = LabelEncoder()
y_encoded = label_encoder.fit_transform(y)

# Split into training and testing datasets
X_train, X_test, y_train, y_test = train_test_split(X, y_encoded, test_size=0.2, random_state=42)

# Initialize and train the Decision Tree Classifier
clf = DecisionTreeClassifier(max_depth=5, random_state=42)
clf.fit(X_train, y_train)

# Test the model
y_pred = clf.predict(X_test)

# Calculate accuracy
accuracy = accuracy_score(y_test, y_pred)
print(f"Model Accuracy: {accuracy * 100:.2f}%")

# Display the Decision Tree
tree_rules = export_text(clf, feature_names=list(X.columns))
print("\nDecision Tree Rules:\n")
print(tree_rules)

# Function to map predictions to diet plans
def recommend_diet(prediction):
    """Given a prediction (numeric), return the recommended diet plan."""
    # Convert numeric prediction back to the original label
    diet_plan_label = label_encoder.inverse_transform([prediction])[0]
    diet_plan = mapping_data.loc[diet_plan_label]
    return {
        "Recommended Diet Plan": diet_plan["Recommended_Diet_Plan"],
        "Foods to Avoid": diet_plan["Foods_to_Avoid"]
    }

# Example usage: Predict for a new patient (from the test set)
example_symptoms = X_test.iloc[0].tolist()  # Example: Use a test set row
predicted_label = clf.predict([example_symptoms])[0]
recommendation = recommend_diet(predicted_label)

print("\nRecommended Diet Plan for Example Patient:")
print(recommendation)
