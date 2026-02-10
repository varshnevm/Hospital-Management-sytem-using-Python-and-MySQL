import pymysql
from tkinter import ttk, messagebox
import customtkinter
from customtkinter import CTkButton, CTkLabel, CTkFrame, CTkComboBox, CTkTextbox, CTkImage
from PIL import Image
import os
import math
from collections import Counter
class TreeNode:
    def __init__(self, feature=None, value=None, children=None, leaf_value=None):
        self.feature = feature
        self.value = value
        self.children = children or {}
        self.leaf_value = leaf_value
    def is_leaf(self):
        return self.leaf_value is not None
def entropy(data):
    labels = []
    for row in data:
        label = row[-1]
        labels.append(label)
    labelcount = Counter(labels)
    total = len(data)
    return -sum((count / total) * math.log2(count / total) for count in labelcount.values())
def split_data(data, feature_index, value):
    filrows = []
    for row in data:
        if row[feature_index] == value:
            filrows.append(row)
    return filrows
def information_gain(data, feature_index):
    base_entropy = entropy(data)
    total = len(data)
    feature_values = set(row[feature_index] for row in data)
    split_entropy = sum(
        (len(split_data(data, feature_index, value)) / total) * entropy(split_data(data, feature_index, value))
        for value in feature_values)
    return base_entropy - split_entropy
def best_feature(data):
    num_features = len(data[0]) - 1
    gains = [(information_gain(data, i), i) for i in range(num_features)]
    return max(gains)[1]
def view_records(pat_treeview):
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:
        cursor.execute("""
            SELECT PatientID, NAME, AGE, GENDER, CONTACT, ROOM_NO, DOA, DOD, SYMPTOMS, DietPlan FROM patient_details
        """)
        records = cursor.fetchall()
        for row in pat_treeview.get_children():
            pat_treeview.delete(row)
        for record in records:
            pat_treeview.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror('ERROR', f'Error fetching records: {e}')
    finally:
        cursor.close()
        connectio.close()
def build_tree(data, features):
    labels = [row[-1] for row in data]
    if len(set(labels)) == 1:
        return TreeNode(leaf_value=labels[0])
    if not features:
        most_common_label = Counter(labels).most_common(1)[0][0]
        return TreeNode(leaf_value=most_common_label)
    best_feat_index = best_feature(data)
    best_feat_name = features[best_feat_index]
    tree = TreeNode(feature=best_feat_name)
    unique_values = set(row[best_feat_index] for row in data)
    new_features = features[:best_feat_index] + features[best_feat_index + 1:]
    for value in unique_values:
        sub_data = [row[:best_feat_index] + row[best_feat_index + 1:] for row in data if row[best_feat_index] == value]
        subtree = build_tree(sub_data, new_features)
        tree.children[value] = subtree
    return tree
def predict(tree, instance, features):
    if tree.is_leaf():
        return tree.leaf_value
    feature_index = features.index(tree.feature)
    feature_value = instance[feature_index]
    subtree = tree.children.get(feature_value)
    if not subtree:
        return "No specific diet recommendation."
    return predict(subtree, instance, features)
data = [ ["vomiting,nausea,diarrhea", "To avoid: high fiber foods"],
         ["Heart condition,kidney disease,liver disease,high blood pressure", "To avoid: salt or low sodium"],
         ["diabetes, heart disease", "To avoid: sugar"], ["ulcer, typhoid, fever", "To avoid: spicy food"],
         ["thyroid", "To avoid: iodine-rich food, caffeine, fatty food"], ["jaundice", "To avoid: non-veg, oily food"],
         ["lung disease, asthma, tuberculosis", "To avoid: processed meat, dairy product, high fiber food, fermentable vegetables"],
         ["skin allergy", "To avoid: dairy products, soy, fish, nightshades (tomato, potato, pepper)"],
         ["anemia", "To avoid: calcium-rich food, egg, gluten"],
         ["osteoporosis", "To avoid: food with oxalates and phytates"],
         ["migraine", "To avoid: citrus fruit, peas, cold foods, caffeine"],
         ["Acid Reflux", "To avoid: Citrus fruits, tomatoes, chocolate, mint, garlic, onions, spicy food, caffeine, alcohol, carbonated beverages"],
         ["Irritable Bowel Syndrome (IBS)", "To avoid: High FODMAP foods (onions, garlic, beans, lentils, broccoli, cauliflower), fatty foods, dairy (if lactose intolerant)"],
         ["Gout", "To avoid: Red meat, organ meat (liver, kidney), seafood (anchovies, sardines, mackerel), alcohol, sugary beverages, high-fructose corn syrup"],
    ["Hypertension (High Blood Pressure)", "To avoid: Salt, canned and processed foods, pickles, frozen meals, cheese, sugary foods, alcohol"],
    ["High Cholesterol", "To avoid: Fried foods, processed meats, fast food, full-fat dairy, pastries, baked goods"],
    ["Lactose Intolerance", "To avoid: Milk, cheese, butter, cream, yogurt, and other dairy products"],
    ["Celiac Disease (Gluten Sensitivity)", "To avoid: Wheat, barley, rye, malt, beer, foods containing gluten"],
    ["Peptic Ulcer", "To avoid: Spicy foods, caffeine, alcohol, citrus fruits, chocolate, fatty foods"],
    ["Obesity", "To avoid: Sugary beverages, fried foods, processed snacks, refined grains, high-calorie junk foods"],
    ["Pregnancy", "To avoid: Greasy or fried foods, spicy foods, caffeine, large meals, overly sweet foods"],
    ["Gallstones", "To avoid: Fatty meats, full-fat dairy, fried foods, refined carbohydrates, sugary foods"],
    ["Chronic Kidney Disease", "To avoid: High-potassium foods (bananas, oranges, potatoes), high-phosphorus foods (dairy, nuts, seeds), salty snacks, processed meats"],
    ["Fatty Liver Disease", "To avoid: Alcohol, sugary drinks, refined carbs, trans fats, high-calorie junk foods"],
    ["Constipation", "To avoid: Low-fiber foods (white bread, white rice, cheese), processed snacks, red meat"],
    ["Arthritis", "To avoid: Sugary foods, refined carbs, alcohol, processed meats, foods high in omega-6 fatty acids (corn oil, sunflower oil)"],
    ["Allergies (General)", "To avoid: Trigger foods like peanuts, shellfish, eggs, wheat (if allergic)"],
    ["PCOS (Polycystic Ovary Syndrome)", "To avoid: High-glycemic foods, sugary drinks, refined carbs, trans fats"],
    ["Eczema", "To avoid: Dairy products, eggs, soy, nuts, gluten (if sensitive), processed foods"],
    ["Parkinson's Disease", "To avoid: High-protein foods (affect medication absorption), processed foods, caffeine (in excess)"],
    ["Depression", "To avoid: High-sugar foods, artificial sweeteners (e.g., aspartame), processed snacks, trans fats, excessive caffeine"],
    ["Eye Health (Macular Degeneration)", "To avoid: Sugary foods, trans fats, processed snacks"],
    ["Rheumatoid Arthritis", "To avoid: Red meat, processed foods, fried foods, sugary drinks, alcohol"],
    ["Food Poisoning", "To avoid: Fatty foods, dairy, spicy foods, caffeine, alcohol"],
    ["Chronic Fatigue Syndrome", "To avoid: Processed foods, sugary snacks, alcohol, caffeine (in excess)"],
    ["Autism (Specialized Diets)", "To avoid: Gluten, casein (dairy), processed foods, sugary snacks (as per specific dietary plans)"] ]
features = ["Symptoms"]
tree = build_tree(data, features)
def connect_database():
    try:
        connectio = pymysql.connect(host='localhost', user='root', password='varshne@1m', db='hospital_management')
        cursor = connectio.cursor()
    except:
        messagebox.showerror('Error', 'Database connectivity issue. Please check your MySQL connection.')
        return None, None
    cursor.execute("DESCRIBE patient_details")
    columns = [column[0] for column in cursor.fetchall()]
    if 'SYMPTOMS' not in columns:
        cursor.execute("ALTER TABLE patient_details ADD COLUMN SYMPTOMS VARCHAR(255)")
    if 'DietPlan' not in columns:
        cursor.execute("ALTER TABLE patient_details ADD COLUMN DietPlan TEXT")
    connectio.commit()
    return connectio, cursor
def update_patient_diet(patient_id, symptoms_list):
    diet_plan = predict(tree, symptoms_list, features)  # Get diet plan from decision tree
    symptoms = ",".join(symptoms_list)
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:
        cursor.execute("""
            UPDATE patient_details
            SET SYMPTOMS = %s, DietPlan = %s
            WHERE PatientID = %s
        """, (symptoms, diet_plan, patient_id))
        connectio.commit()
        messagebox.showinfo('SUCCESS', 'Diet plan updated successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error updating diet plan: {e}')
    finally:
        cursor.close()
        connectio.close()
def diet_form(root):
    phy_frame = CTkFrame(master=root, width=1250, height=700)
    phy_frame.place(x=299, y=140)
    headlabel = CTkLabel(phy_frame, text="DIETARY REQUIREMENTS", font=('arial', 20, 'bold'))
    headlabel.place(x=500, y=0)
    arrow_path = "arrow.png"
    if os.path.exists(arrow_path):
        arrow = Image.open(arrow_path)
        backbutton = CTkButton(master=phy_frame, text=" ", width=28, image=CTkImage(light_image=arrow),
                               corner_radius=0.1, command=lambda: phy_frame.place_forget())
        backbutton.place(x=0, y=0)
    pat_treeview = ttk.Treeview(master=phy_frame, columns=(
        'PatientID', 'NAME', 'AGE', 'GENDER', 'CONTACT', 'ROOM_NO',
        'DOA', 'DOD', 'SYMPTOMS', 'DietPlan'), show='headings', height=10)
    pat_treeview.place(x=0, y=60)
    columns = ['PatientID', 'NAME', 'AGE', 'GENDER', 'CONTACT', 'ROOM_NO', 'DOA', 'DOD', 'SYMPTOMS', 'DietPlan']
    pat_treeview.heading("PatientID", text='PatientID')
    pat_treeview.heading("NAME", text='NAME')
    pat_treeview.heading("AGE", text='AGE')
    pat_treeview.heading("GENDER", text='GENDER')
    pat_treeview.heading("CONTACT", text='CONTACT')
    pat_treeview.heading("ROOM_NO", text='ROOM_NO')
    pat_treeview.heading("DOA", text='DOA')
    pat_treeview.heading("DOD", text='DOD')
    pat_treeview.heading("SYMPTOMS", text='SYMPTOMS')
    pat_treeview.heading("DietPlan", text='DietPlan')
    pat_treeview.column('PatientID', width=50)
    pat_treeview.column('NAME', width=150)
    pat_treeview.column('AGE', width=50)
    pat_treeview.column('GENDER', width=60)
    pat_treeview.column('CONTACT', width=100)
    pat_treeview.column('ROOM_NO', width=80)
    pat_treeview.column('DOA', width=100)
    pat_treeview.column('DOD', width=100)
    pat_treeview.column('SYMPTOMS', width=300)
    pat_treeview.column('DietPlan', width=550)
    style = ttk.Style()
    style.configure('Treeview', rowheight=50)
    view_records(pat_treeview)
    detail_frame = CTkFrame(master=phy_frame, width=1250, height=350, corner_radius=0.5)
    detail_frame.place(x=0, y=370)
    symptom_label = CTkLabel(master=detail_frame, text='Symptoms')
    symptom_label.place(x=50, y=30)
    symptom_options = ["vomiting,nausea,diarrhea","Heart condition,kidney disease,liver disease,high blood pressure",
                        "diabetes, heart disease","ulcer, typhoid, fever","thyroid","jaundice",
                        "lung disease, asthma, tuberculosis","skin allergy","anemia","osteoporosis","migraine","Acid Reflux","Irritable Bowel Syndrome (IBS)","Gout",
                       "Hypertension (High Blood Pressure)","High Cholesterol","Lactose Intolerance","Celiac Disease (Gluten Sensitivity)","Peptic Ulcer","Obesity",
                       "Pregnancy","Gallstones","Chronic Kidney Disease","Fatty Liver Disease","Constipation","Arthritis","Allergies (General)","PCOS (Polycystic Ovary Syndrome)",
                       "Eczema","Parkinson's Disease","Depression","Eye Health (Macular Degeneration)","Rheumatoid Arthritis","Food Poisoning","Chronic Fatigue Syndrome",
                       "Autism (Specialized Diets)"]
    symptoms_combobox = CTkComboBox(master=detail_frame, values=symptom_options, width=200, height=30)
    symptoms_combobox.place(x=150, y=30)
    dietplan_label = CTkLabel(master=detail_frame, text='Generated Diet Plan')
    dietplan_label.place(x=450, y=30)
    dietplan_textbox = CTkTextbox(master=detail_frame, width=500, height=100)
    dietplan_textbox.place(x=600, y=30)
    generate_diet_button = CTkButton(
        master=detail_frame,
        text='Generate Diet Plan',
        command=lambda: dietplan_textbox.delete(1.0, "end") or dietplan_textbox.insert(
            "end", predict(tree, [symptoms_combobox.get()], features)
        )
    )
    generate_diet_button.place(x=400, y=160)
    add_diet_button = CTkButton(
        master=detail_frame,
        text='Add Diet Plan',
        command=lambda: [update_patient_diet(
            pat_treeview.item(pat_treeview.selection())['values'][0],
            [symptoms_combobox.get()]
        ), view_records(pat_treeview)]
    )
    add_diet_button.place(x=600, y=160)
    def populate_fields(treeview, diet_textbox):
        selected_item = treeview.item(treeview.selection())['values']
        if selected_item:
            diet_textbox.delete(1.0, "end")
            diet_textbox.insert("end", selected_item[-1])
    pat_treeview.bind("<<TreeviewSelect>>",
                      lambda event: populate_fields(pat_treeview, dietplan_textbox))
from sklearn.model_selection import train_test_split

# Step 1: Prepare data
symptoms = [d[0] for d in data]
labels = [d[1] for d in data]

# Step 2: Train/test split
X_train, X_test, y_train, y_test = train_test_split(symptoms, labels, test_size=0.3, random_state=42)
train_data = [[x, y] for x, y in zip(X_train, y_train)]
test_data = [[x, y] for x, y in zip(X_test, y_test)]

# Step 3: Train tree
tree = build_tree(train_data, features)

# Step 4: Evaluate accuracy
correct = 0
for test_instance in test_data:
    predicted = predict(tree, [test_instance[0]], features)
    if predicted == test_instance[1]:
        correct += 1

accuracy = correct / len(test_data) * 100
print(f"Model Accuracy: {accuracy:.2f}%")
