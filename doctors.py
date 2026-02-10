import os
import pymysql
from tkinter import ttk, messagebox, Image
import customtkinter
from customtkinter import CTkButton, CTkLabel, CTkFrame, CTkEntry, CTkComboBox, CTkImage
from PIL import Image
from PIL import Image, ImageTk
def connect_database():
    try:
        connection = pymysql.connect(host='localhost', user='root', password='varshne@1m', db='hospital_management')
        cursor = connection.cursor()
    except Exception as e:
        messagebox.showerror('Error', f'Database connectivity issue: {e}')
        return None, None
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctor_details (
            DoctorID INT PRIMARY KEY,
            Name VARCHAR(30),
            Specialization VARCHAR(30),
            Contact VARCHAR(15),
            NO_OF_APPOINTMENTS VARCHAR(50),
            PATIENT_ID VARCHAR(20)
        );
    """)
    return connection, cursor
def add_doctor(doctor_id, name, specialization, contact, appointments, patient_id):
    if not all([doctor_id, name, specialization, contact, appointments, patient_id]):
        messagebox.showerror('ERROR', 'All fields are required')
        return
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("INSERT INTO doctor_details VALUES (%s, %s, %s, %s, %s, %s);",
                       (doctor_id, name, specialization, contact, appointments, patient_id))
        connection.commit()
        messagebox.showinfo('SUCCESS', 'Doctor added successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error inserting data: {e}')
    finally:
        cursor.close()
        connection.close()
def update_doctor(doctor_id, name, specialization, contact, appointments, patient_id):
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("""
            UPDATE doctor_details
            SET Name = %s, Specialization = %s, Contact = %s, NO_OF_APPOINTMENTS = %s, PATIENT_ID = %s
            WHERE DoctorID = %s;
        """, (name, specialization, contact, appointments, patient_id, doctor_id))
        connection.commit()
        messagebox.showinfo('SUCCESS', 'Doctor updated successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error updating data: {e}')
    finally:
        cursor.close()
        connection.close()
def delete_doctor(doctor_id):
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("DELETE FROM doctor_details WHERE DoctorID = %s;", (doctor_id,))
        connection.commit()
        messagebox.showinfo('SUCCESS', 'Doctor deleted successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error deleting data: {e}')
    finally:
        cursor.close()
        connection.close()
def view_doctors(treeview):
    for item in treeview.get_children():
        treeview.delete(item)

    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("SELECT * FROM doctor_details;")
        records = cursor.fetchall()
        for record in records:
            treeview.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("ERROR", f"Error retrieving data: {e}")
    finally:
        cursor.close()
        connection.close()
def clear_entries(entries):
    for entry in entries:
        entry.delete(0, 'end')
def search_doctor(treeview, search_option, value):
    if search_option == 'SEARCH BY':
        messagebox.showerror('ERROR', 'No search option selected')
        return
    if not value:
        messagebox.showerror('ERROR', 'Enter a value to search')
        return
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute(f"SELECT * FROM doctor_details WHERE {search_option} LIKE %s", ('%' + value + '%',))
        records = cursor.fetchall()
        for item in treeview.get_children():
            treeview.delete(item)
        for record in records:
            treeview.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("ERROR", f"Search error: {e}")
    finally:
        cursor.close()
        connection.close()
def populate_doctor_fields(treeview, doctor_id_entry, name_entry, specialization_entry, contact_entry,
                           appointments_entry, patient_id_entry):
    selected_item = treeview.selection()
    if not selected_item:
        return
    doctor_data = treeview.item(selected_item)["values"]
    doctor_id_entry.delete(0, 'end')
    doctor_id_entry.insert(0, doctor_data[0])
    name_entry.delete(0, 'end')
    name_entry.insert(0, doctor_data[1])
    specialization_entry.delete(0, 'end')
    specialization_entry.insert(0, doctor_data[2])
    contact_entry.delete(0, 'end')
    contact_entry.insert(0, doctor_data[3])
    appointments_entry.delete(0, 'end')
    appointments_entry.insert(0, doctor_data[4])
    patient_id_entry.delete(0, 'end')
    patient_id_entry.insert(0, doctor_data[5])
def doctor_form(root):
    doc_frame = CTkFrame(master=root, width=1250, height=700)
    doc_frame.place(x=299, y=140)
    headinglabel = CTkLabel(doc_frame, text="MANAGE DOCTOR DETAILS", font=('arial', 20, 'bold'))
    headinglabel.place(x=500, y=0)
    top_frame = CTkFrame(master=doc_frame, width=1250, height=260)
    top_frame.place(x=0, y=60)
    arrow=Image.open("arrow.png")
    backbutton = customtkinter.CTkButton(master=doc_frame, text=" ", width=28, image=CTkImage(light_image=arrow),
                                         corner_radius=0.1, command=lambda: doc_frame.place_forget())
    backbutton.place(x=0, y=0)
    search_combobox = CTkComboBox(top_frame, values=["DoctorID", "Name", "Specialization"], width=150)
    search_combobox.set("SEARCH BY")
    search_combobox.place(x=250, y=20)
    search_entry = CTkEntry(top_frame, width=200)
    search_entry.place(x=420, y=20)
    search_button = CTkButton(top_frame, text="SEARCH",
                              command=lambda: search_doctor(doctor_treeview, search_combobox.get(), search_entry.get()))
    search_button.place(x=650, y=20)
    showall_button = CTkButton(top_frame, text="SHOW ALL", command=lambda: view_doctors(doctor_treeview))
    showall_button.place(x=800, y=20)
    doctor_treeview = ttk.Treeview(top_frame, columns=(
    'DoctorID', 'Name', 'Specialization', 'Contact', 'NO_OF_APPOINTMENTS', 'PATIENT_ID'), show='headings')
    doctor_treeview.place(x=0, y=60)
    doctor_treeview.heading("DoctorID", text='DoctorID')
    doctor_treeview.heading("Name", text='Name')
    doctor_treeview.heading("Specialization", text='Specialization')
    doctor_treeview.heading("Contact", text='Contact')
    doctor_treeview.heading("NO_OF_APPOINTMENTS", text='NO_OF_APPOINTMENTS')
    doctor_treeview.heading("PATIENT_ID", text='PATIENT_ID')

    doctor_treeview.bind("<<TreeviewSelect>>",
                         lambda event: populate_doctor_fields(doctor_treeview, doctor_id_entry, name_entry,
                                                              specialization_entry,
                                                              contact_entry, appointments_entry,
                                                              patient_id_entry))
    columns = ['DoctorID','Name','Specialization','Contact','NO_OF_APPOINTMENTS','PATIENT_ID']
    for col in columns:
        doctor_treeview.heading(col, text=col)
        doctor_treeview.column(col, width=260)
    detail_frame = customtkinter.CTkFrame(master=doc_frame, width=1800, height=350, corner_radius=0.5)
    detail_frame.place(x=0, y=320)

    doctor_id_label = CTkLabel(detail_frame, text='Doctor ID')
    doctor_id_label.place(x=170, y=40)
    doctor_id_entry = CTkEntry(detail_frame, width=150)
    doctor_id_entry.place(x=300, y=40)
    name_label = CTkLabel(detail_frame, text='Name')
    name_label.place(x=170, y=85)
    name_entry = CTkEntry(detail_frame, width=150)
    name_entry.place(x=300, y=85)
    specialization_label = CTkLabel(detail_frame, text='Specialization')
    specialization_label.place(x=170, y=130)
    specialization_entry = CTkEntry(detail_frame, width=150)
    specialization_entry.place(x=300, y=130)
    contact_label = CTkLabel(detail_frame, text='Contact')
    contact_label.place(x=170, y=175)
    contact_entry = CTkEntry(detail_frame, width=150)
    contact_entry.place(x=300, y=175)
    appointments_label = CTkLabel(detail_frame, text='APPOINTMENTS')
    appointments_label.place(x=170, y=220)
    appointments_entry = CTkEntry(detail_frame, width=150)
    appointments_entry.place(x=300, y=220)
    patient_id_label = CTkLabel(detail_frame, text='PATIENT_ID')
    patient_id_label.place(x=170, y=265)
    patient_id_entry = CTkEntry(detail_frame, width=150)
    patient_id_entry.place(x=300, y=265)
    add_doctor_button = CTkButton(detail_frame, text='ADD DOCTOR', width=80,
                                  command=lambda: add_doctor(doctor_id_entry.get(), name_entry.get(),
                                                             specialization_entry.get(), contact_entry.get(),
                                                             appointments_entry.get(), patient_id_entry.get()))
    add_doctor_button.place(x=500, y=85)
    update_doctor_button = CTkButton(detail_frame, text='UPDATE DOCTOR', width=80,
                                     command=lambda: update_doctor(doctor_id_entry.get(), name_entry.get(),
                                                                   specialization_entry.get(), contact_entry.get(),
                                                                   appointments_entry.get(), patient_id_entry.get()))
    update_doctor_button.place(x=500, y=250)
    delete_doctor_button = CTkButton(detail_frame, text='DELETE DOCTOR', width=80,
                                     command=lambda: delete_doctor(doctor_id_entry.get()))
    delete_doctor_button.place(x=500, y=130)
    clear_button = CTkButton(detail_frame, text='CLEAR', width=80,
                             command=lambda: clear_entries([doctor_id_entry, name_entry, specialization_entry,
                                                            contact_entry, appointments_entry, patient_id_entry]))
    clear_button.place(x=500, y=175)


