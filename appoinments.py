import pymysql
from tkinter import ttk, messagebox
import customtkinter
from customtkinter import CTkButton, CTkLabel, CTkFrame, CTkEntry, CTkImage
from tkcalendar import DateEntry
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
            CREATE TABLE IF NOT EXISTS appointment (
                AppointmentID INT PRIMARY KEY AUTO_INCREMENT,
                DoctorID INT,
                PatientName VARCHAR(30),
                AppointmentDate DATE,
                AppointmentTime TIME,
                Status VARCHAR(15),
                FOREIGN KEY (DoctorID) REFERENCES doctor_details(DoctorID)
            );
        """)
    return connection, cursor
def add_appointment(doctor_id, patient_name, appointment_date, appointment_time):
    if not all([doctor_id, patient_name, appointment_date, appointment_time]):
        messagebox.showerror('ERROR', 'All fields are required')
        return
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute(
            "INSERT INTO appointment (DoctorID, PatientName, AppointmentDate, AppointmentTime, Status) VALUES (%s, %s, %s, %s, 'Scheduled');",
            (doctor_id, patient_name, appointment_date, appointment_time))
        connection.commit()
        messagebox.showinfo('SUCCESS', 'Appointment added successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error inserting data: {e}')
    finally:
        cursor.close()
        connection.close()
def delete_appointment(appointment_id):
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("DELETE FROM appointment WHERE AppointmentID = %s;", (appointment_id,))
        connection.commit()
        messagebox.showinfo('SUCCESS', 'Appointment deleted successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error deleting data: {e}')
    finally:
        cursor.close()
        connection.close()
def update_appointment(appointment_id, doctor_id, patient_name, appointment_date, appointment_time, status):
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("""
            UPDATE appointment
            SET DoctorID = %s, PatientName = %s, AppointmentDate = %s, AppointmentTime = %s, Status = %s
            WHERE AppointmentID = %s;
        """, (doctor_id, patient_name, appointment_date, appointment_time, status, appointment_id))
        connection.commit()
        messagebox.showinfo('SUCCESS', 'Appointment updated successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error updating data: {e}')
    finally:
        cursor.close()
        connection.close()
def clear_entries(entries):
    for entry in entries:
        entry.delete(0, 'end')
def on_tree_select(event, entries):
    selected_item = event.widget.selection()[0]
    item = event.widget.item(selected_item, 'values')

    for entry, value in zip(entries, item):
        entry.delete(0, 'end')
        entry.insert(0, value)
def appoinment_form(root):
    doc_frame = CTkFrame(master=root, width=1250, height=700)
    doc_frame.place(x=299, y=140)
    appointment_label = CTkLabel(doc_frame, text="MANAGE APPOINTMENTS", font=('arial', 20, 'bold'))
    appointment_label.place(x=500, y=0)
    detail_frame = customtkinter.CTkFrame(master=doc_frame, width=1800, height=350, corner_radius=0.5)
    detail_frame.place(x=0, y=320)
    arrow = Image.open("arrow.png")
    backbutton = customtkinter.CTkButton(master=doc_frame, text=" ", width=28, image=CTkImage(light_image=arrow),
                                         corner_radius=0.1, command=lambda: doc_frame.place_forget())
    backbutton.place(x=0, y=0)
    appointment_id_label = CTkLabel(detail_frame, text='Appointment ID')
    appointment_id_label.place(x=200, y=125)
    appointment_id_entry = CTkEntry(detail_frame, width=150)
    appointment_id_entry.place(x=300, y=125)
    appointment_doctor_id_label = CTkLabel(detail_frame, text='Doctor ID')
    appointment_doctor_id_label.place(x=240, y=40)
    appointment_doctor_id_entry = CTkEntry(detail_frame, width=150)
    appointment_doctor_id_entry.place(x=300, y=40)
    patient_name_label = CTkLabel(detail_frame, text='Patient_Name')
    patient_name_label.place(x=200, y=85)
    patient_name_entry = CTkEntry(detail_frame, width=150)
    patient_name_entry.place(x=300, y=85)
    appointment_date_label = CTkLabel(detail_frame, text='Appointment_Date')
    appointment_date_label.place(x=680, y=85)
    appointment_date_entry = DateEntry(detail_frame, width=15, date_pattern='yyyy-mm-dd')
    appointment_date_entry.place(x=1000, y=120)
    appointment_time_label = CTkLabel(detail_frame, text='Appointment Time')
    appointment_time_label.place(x=680, y=135)
    appointment_time_entry = CTkEntry(detail_frame, width=150)
    appointment_time_entry.place(x=800, y=135)
    status_label = CTkLabel(detail_frame, text='Status')
    status_label.place(x=680, y=40)
    status_entry = CTkEntry(detail_frame, width=150)
    status_entry.place(x=750, y=40)
    docto_treeview = ttk.Treeview(doc_frame, columns=('AppointmentID', 'DoctorID', 'PatientName', 'AppointmentDate', 'AppointmentTime', 'Status'),
                                   show='headings')
    docto_treeview.place(x=0, y=60,width=1550)
    for col in docto_treeview['columns']:
        docto_treeview.heading(col, text=col)
        docto_treeview.column(col, width=200)
    style = ttk.Style()
    style.configure('Treeview', rowheight=30)
    docto_treeview.bind("<<TreeviewSelect>>", lambda event: on_tree_select(event, [appointment_id_entry, appointment_doctor_id_entry, patient_name_entry, appointment_date_entry, appointment_time_entry, status_entry]))

    add_appointment_button = CTkButton(detail_frame, text='ADD', width=80,
                                       command=lambda: add_appointment(appointment_doctor_id_entry.get(),
                                                                       patient_name_entry.get(),
                                                                       appointment_date_entry.get(),
                                                                       appointment_time_entry.get()))
    update_appointment_button = CTkButton(detail_frame, text='UPDATE', width=80,
                                          command=lambda: update_appointment(appointment_id_entry.get(),
                                                                             appointment_doctor_id_entry.get(),
                                                                             patient_name_entry.get(),
                                                                             appointment_date_entry.get(),
                                                                             appointment_time_entry.get(),
                                                                             status_entry.get()))
    delete_appointment_button = CTkButton(detail_frame, text='DELETE', width=80,
                                          command=lambda: delete_appointment(appointment_id_entry.get()))
    clear_button = CTkButton(detail_frame, text='CLEAR', width=80,
                             command=lambda: clear_entries([appointment_id_entry, appointment_doctor_id_entry,
                                                            patient_name_entry, appointment_date_entry,
                                                            appointment_time_entry, status_entry]))
    showall_button = CTkButton(detail_frame, text='SHOW ALL', width=80,
                               command=lambda: view_appoinment(docto_treeview))
    add_appointment_button.place(x=350, y=270)
    update_appointment_button.place(x=470, y=270)
    delete_appointment_button.place(x=600, y=270)
    clear_button.place(x=720, y=270)
    showall_button.place(x=840, y=270)
def view_appoinment(treeview):
    for item in treeview.get_children():
        treeview.delete(item)
    connection, cursor = connect_database()
    if not cursor or not connection:
        return
    try:
        cursor.execute("SELECT * FROM appointment;")
        records = cursor.fetchall()
        for record in records:
            treeview.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("ERROR", f"Error retrieving data: {e}")
    finally:
        cursor.close()
        connection.close()
