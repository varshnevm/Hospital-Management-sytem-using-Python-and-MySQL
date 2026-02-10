from tkinter import ttk
from pymysql.cursors import Cursor
import customtkinter
from PIL import Image
from customtkinter import *
from customtkinter import CTkImage
import pymysql
from tkinter import messagebox
from tkinter import ttk, Scrollbar
from tkinter import messagebox
def connect_database():
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='varshne@1m',
            db='hospital_management'
        )
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS physical_records (
                PatientID INT PRIMARY KEY,
                NAME VARCHAR(30),
                BP INT,
                HEIGHT INT,
                BODY_TEMPERATURE VARCHAR(10),
                OXYGEN_LEVEL INT,
                ALLERGY VARCHAR(20),
                WEIGHT INT,
                SYMPTOMS VARCHAR(50)
            );
        """)

    except pymysql.MySQLError as e:
        messagebox.showerror('Error', f'Database connectivity issue: {e}')
        return None, None
    return connection, cursor
def add_patient(patient_id, name, bp, height, temperature, oxygen, allergy, weight,symptoms):
    connection, cursor = connect_database()
    if connection is None:
        return
    try:
        insert_query = """
        INSERT INTO physical_records (PatientID, NAME, BP, HEIGHT, BODY_TEMPERATURE, OXYGEN_LEVEL, ALLERGY, WEIGHT,SYMPTOMS)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s,%s);
        """
        cursor.execute(insert_query, (patient_id, name, bp, height, temperature, oxygen, allergy, weight,symptoms))
        connection.commit()
        messagebox.showinfo("Success", "Patient record added successfully.")
    except pymysql.MySQLError as e:
        messagebox.showerror("Error", f"Could not add patient record. Error: {e}")
    finally:
        connection.close()
def update_patient(treeview, patient_id_entry, name_entry, bp_entry, height_entry, temp_entry, oxygen_entry,
                   allergy_entry, weight_entry, symptoms_entry):
    connection, cursor = connect_database()
    if connection is None:
        return
    try:
        patient_id = patient_id_entry.get().strip()
        name = name_entry.get().strip()
        bp = bp_entry.get().strip()
        height = height_entry.get().strip()
        temperature = temp_entry.get().strip()
        oxygen = oxygen_entry.get().strip()
        allergy = allergy_entry.get().strip()
        weight = weight_entry.get().strip()
        symptoms = symptoms_entry.get().strip()
        if not (patient_id and name and bp and height and temperature and oxygen and weight and symptoms):
            messagebox.showerror("Error", "All fields are required for update.")
            return
        try:
            patient_id = int(patient_id)
        except ValueError:
            messagebox.showerror("Error", "Patient ID must be an integer.")
            return
        update_query = """
            UPDATE physical_records
            SET NAME=%s, BP=%s, HEIGHT=%s, BODY_TEMPERATURE=%s, OXYGEN_LEVEL=%s, ALLERGY=%s, WEIGHT=%s, SYMPTOMS=%s
            WHERE PatientID=%s;
        """
        cursor.execute(update_query, (name, bp, height, temperature, oxygen, allergy, weight, symptoms, patient_id))
        connection.commit()
        if cursor.rowcount == 0:
            messagebox.showwarning("Warning", "No record found with the given Patient ID.")
        else:
            messagebox.showinfo("Success", "Patient record updated successfully.")
            view_records(treeview)
    except pymysql.MySQLError as e:
        messagebox.showerror("Error", f"Could not update patient record. Error: {e}")
    finally:
        connection.close()
def delete_patient(treeview, patientidentry):
    selected_item = treeview.selection()
    if not selected_item:
        messagebox.showerror("Error", "Please select a patient to delete")
        return
    if messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete this patient record?"):
        try:
            patient_id = treeview.item(selected_item)["values"][0]
            connectio, cursor = connect_database()
            if not cursor or not connectio:
                return
            cursor.execute("DELETE FROM physical_records WHERE PatientID = %s", (patient_id,))
            connectio.commit()
            treeview.delete(selected_item)
            messagebox.showinfo("Success", "Patient record deleted successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Error deleting record: {e}")
        finally:
            cursor.close()
            connectio.close()
def clear_fields(*entries):
    for entry in entries:
        entry.delete(0, 'end')
def populate_fields(treeview, patient_id_entry, name_entry, bp_entry, height_entry, temp_entry, oxygen_entry,
                    allergy_entry, weight_entry, symptoms_entry):
    selected_item = treeview.selection()
    if not selected_item:
        messagebox.showwarning("Warning", "Please select a patient record to view or edit.")
        return
    item_values = treeview.item(selected_item)['values']
    if not item_values:
        return
    patient_id_entry.delete(0, 'end')
    patient_id_entry.insert(0, item_values[0])
    name_entry.delete(0, 'end')
    name_entry.insert(0, item_values[1])
    bp_entry.delete(0, 'end')
    bp_entry.insert(0, item_values[2])
    height_entry.delete(0, 'end')
    height_entry.insert(0, item_values[3])
    temp_entry.delete(0, 'end')
    temp_entry.insert(0, item_values[4])
    oxygen_entry.delete(0, 'end')
    oxygen_entry.insert(0, item_values[5])
    allergy_entry.delete(0, 'end')
    allergy_entry.insert(0, item_values[6])
    weight_entry.delete(0, 'end')
    weight_entry.insert(0, item_values[7])
    symptoms_entry.delete(0, 'end')
    symptoms_entry.insert(0, item_values[8])
def view_records(treeview):
    connection, cursor = connect_database()
    if connection is None:
        return
    try:

        for row in treeview.get_children():
            treeview.delete(row)
        cursor.execute("SELECT * FROM physical_records;")
        records = cursor.fetchall()
        for record in records:
            treeview.insert('', 'end', values=record)
    except pymysql.MySQLError as e:
        messagebox.showerror("Error", f"Could not retrieve records. Error: {e}")
    finally:
        connection.close()
def physical(root):
    phy_frame = customtkinter.CTkFrame(master=root, width=1250, height=700)
    phy_frame.place(x=299, y=140)
    headlabel = CTkLabel(phy_frame, text="MANAGE PATIENT DETAILS", font=('arial', 20, 'bold'))
    headlabel.place(x=500, y=0)
    arrow = Image.open("arrow.png")
    backbutton = customtkinter.CTkButton(master=phy_frame, text=" ", width=28, image=CTkImage(light_image=arrow),
                                     corner_radius=0.1, command=lambda: phy_frame.place_forget())
    backbutton.place(x=0, y=0)
    topy_frame = customtkinter.CTkFrame(master=phy_frame, height=260, width=1800, corner_radius=0.1)
    topy_frame.place(x=0, y=60)
    pat_scroll = Scrollbar(topy_frame, orient=VERTICAL)
    pat_treeview = ttk.Treeview(master=topy_frame, columns=(
    'PatientID', 'NAME', 'BP', 'HEIGHT', 'BODY TEMPERATURE','OXYGEN LEVEL', 'ALLERGY', 'WEIGHT',
    'SYMPTOMS'), show='headings')
    pat_scroll.place(x=1530, y=60, height= 220)
    pat_scroll.config(command=pat_treeview.yview)
    pat_treeview.pack(fill='both', expand=True)
    pat_treeview.heading("PatientID", text='PatientID')
    pat_treeview.heading("NAME", text='NAME')
    pat_treeview.heading("BP", text='BP')
    pat_treeview.heading("HEIGHT", text='HEIGHT')
    pat_treeview.heading("BODY TEMPERATURE", text='BODY TEMPERATURE')
    pat_treeview.heading("OXYGEN LEVEL", text='OXYGEN LEVEL')
    pat_treeview.heading("ALLERGY", text='ALLERGY')
    pat_treeview.heading("WEIGHT", text="WEIGHT")
    pat_treeview.heading("SYMPTOMS", text="SYMPTOMS")
    pat_treeview.column('PatientID', width=60)
    pat_treeview.column('NAME', width=300)
    pat_treeview.column('BP', width=70)
    pat_treeview.column('HEIGHT', width=200)
    pat_treeview.column('BODY TEMPERATURE', width=300)
    pat_treeview.column('OXYGEN LEVEL', width=100)
    pat_treeview.column('ALLERGY', width=300)
    pat_treeview.column('WEIGHT', width=200)
    pat_treeview.bind("<<TreeviewSelect>>", lambda event: populate_fields(pat_treeview, patientidentry,nameentry,bpentry,hi_entry,bodentry,oxyentry,allrgy_entry,weight_entry,symptoms_combobox))
    details_frame = customtkinter.CTkFrame(master=phy_frame, width=1800, height=350, corner_radius=0.5)
    details_frame.place(x=0, y=320)
    patientidlabel = customtkinter.CTkLabel(master=details_frame, text='PatientID')
    patientidlabel.place(x=240, y=40)
    patientidentry = customtkinter.CTkEntry(master=details_frame, width=150)
    patientidentry.place(x=300, y=40)
    namelabel = customtkinter.CTkLabel(master=details_frame, text='Name')
    namelabel.place(x=240, y=85)
    nameentry = customtkinter.CTkEntry(master=details_frame, width=150)
    nameentry.place(x=300, y=85)
    bplabel = customtkinter.CTkLabel(master=details_frame, text='BP')
    bplabel.place(x=240, y=135)
    bpentry = customtkinter.CTkEntry(master=details_frame, width=150)
    bpentry.place(x=300, y=135)
    hilabel = customtkinter.CTkLabel(master=details_frame, text='HEIGHT')
    hilabel.place(x=240, y=185)
    hi_entry = customtkinter.CTkEntry(master=details_frame, width=200)
    hi_entry.place(x=300, y=185)
    bodlabel = customtkinter.CTkLabel(master=details_frame, text='BODY TEMPERATURE')
    bodlabel.place(x=680, y=40)
    bodentry = customtkinter.CTkEntry(master=details_frame, width=150)
    bodentry.place(x=860, y=40)
    oxylabel = customtkinter.CTkLabel(master=details_frame, text='OXYGEN LEVEL')
    oxylabel.place(x=680, y=85)
    oxyentry = customtkinter.CTkEntry(master=details_frame, width=150)
    oxyentry.place(x=860, y=85)
    allrgy_label = customtkinter.CTkLabel(master=details_frame, text="ALLERGY")
    allrgy_label.place(x=680, y=135)
    allrgy_entry = customtkinter.CTkEntry(master=details_frame, width=150,)
    allrgy_entry.place(x=860, y=135)
    weight_label = customtkinter.CTkLabel(master=details_frame, text=" WEIGHT")
    weight_label.place(x=680, y=175)
    weight_entry = customtkinter.CTkEntry(master=details_frame, width=150,)
    weight_entry.place(x=860, y=175)
    symptom_label = CTkLabel(master=details_frame, text='Symptoms')
    symptom_label.place(x=680,y=210)
    symptom_options = ["vomiting,nausea,diarrhea", "Heart condition,kidney disease,liver disease,high blood pressure",
                       "diabetes, heart disease", "ulcer, typhoid, fever", "thyroid", "jaundice",
                       "lung disease, asthma, tuberculosis", "skin allergy", "anemia", "osteoporosis", "migraine",
                       "Acid Reflux", "Irritable Bowel Syndrome (IBS)", "Gout",
                       "Hypertension (High Blood Pressure)", "High Cholesterol", "Lactose Intolerance",
                       "Celiac Disease (Gluten Sensitivity)", "Peptic Ulcer", "Obesity",
                       "Pregnancy", "Gallstones", "Chronic Kidney Disease", "Fatty Liver Disease", "Constipation",
                       "Arthritis", "Allergies (General)", "PCOS (Polycystic Ovary Syndrome)",
                       "Eczema", "Parkinson's Disease", "Depression", "Eye Health (Macular Degeneration)",
                       "Rheumatoid Arthritis", "Food Poisoning", "Chronic Fatigue Syndrome",
                       "Autism (Specialized Diets)"]
    symptoms_combobox = CTkComboBox(master=details_frame, values=symptom_options, width=200, height=30)
    symptoms_combobox.place( x=860,y=210)
    addbutton = customtkinter.CTkButton(master=details_frame, text='ADD', width=80,
                                        command=lambda: add_patient(patientidentry.get(), nameentry.get(),
                                                                    bpentry.get(), hi_entry.get(),
                                                                    bodentry.get(), oxyentry.get(),
                                                                    allrgy_entry.get(),
                                                                    weight_entry.get(),symptoms_combobox.get()))
    addbutton.place(x=350, y=270)
    updatebutton = customtkinter.CTkButton(master=details_frame, text='UPDATE', width=80,
                                           command=lambda: update_patient(pat_treeview, patientidentry, nameentry,
                                                                        bpentry, hi_entry, bodentry,
                                                                          oxyentry, allrgy_entry,
                                                                          weight_entry,symptoms_combobox))
    updatebutton.place(x=450, y=270)
    deletebutton = customtkinter.CTkButton(master=details_frame, text='DELETE', width=80,
                                           command=lambda: delete_patient(pat_treeview, patientidentry))
    deletebutton.place(x=550, y=270)
    clearbutton = customtkinter.CTkButton(master=details_frame, text='CLEAR', width=80,
                                          command=lambda: clear_fields(patientidentry, nameentry,bpentry,
                                                                       hi_entry, bodentry, oxyentry,
                                                                       allrgy_entry, weight_entry,symptoms_combobox))
    clearbutton.place(x=650, y=270)
    showall_button = customtkinter.CTkButton(master=details_frame, text="SHOW ALL", width=40,
                                            command=lambda: view_records(pat_treeview))
    showall_button.place(x=750, y=270)