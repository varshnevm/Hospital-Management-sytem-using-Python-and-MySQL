from collections import Counter
from datetime import datetime
from doctest import master
import customtkinter
from PIL import Image
from customtkinter import *
from customtkinter import CTkImage
from matplotlib.ticker import MaxNLocator
from patients import patient_form, connect_database
from dietry import diet_form
from doctors import doctor_form
from appoinments import appoinment_form
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import Counter
import tkinter as tk
def update_counts():
    connection, cursor = connect_database()
    if not cursor or not connection:
        print("Database connection failed.")
        return
    try:
        cursor.execute("SELECT COUNT(*) FROM doctor_details")
        doctor_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM patient_details")
        patient_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM appointment")
        appointment_count = cursor.fetchone()[0]
        docucount_label.configure(text=str(doctor_count))
        patcount_label.configure(text=str(patient_count))
        appocount_label.configure(text=str(appointment_count))
    except Exception as e:
        print(f"Error updating counts: {e}")
    finally:
        cursor.close()
        connection.close()
root = CTk()
root.geometry('1330x1078')
root.title("Hospital management system")
head = CTkImage(Image.open('header1.jpg'), size=(1800, 140))
headlabel = CTkLabel(root, image=head, text=" ")
headlabel.pack()
symptoms_dist = customtkinter.CTkButton(master=headlabel, width=220, text='SYMPTOMS DISTRIBUTION', corner_radius=0.2,
                                        command=lambda: show_symptom_distribution())
symptoms_dist.place(x=330, y=80)
admission_graph = customtkinter.CTkButton(master=headlabel, width=220, text='ADMISSIONS AND DISCHARGES',
                                          command=lambda: show_admissions_discharges())
admission_graph.place(x=600, y=80)
logout = customtkinter.CTkButton(master=headlabel, width=220, text="Logout", corner_radius=6)
logout.place(x=1200, y=80)
frame1 = customtkinter.CTkFrame(master=root, width=300, height=652, corner_radius=5, fg_color="#69A3C4")
frame1.pack(side="left")
picc = CTkImage(Image.open('medical-symbol (2).png'), size=(250, 200))
picclabel = CTkLabel(frame1, image=picc, text=' ')
picclabel.place(x=20, y=40)
ing = Image.open("health-insurance.png")
patientbutton = customtkinter.CTkButton(master=frame1, width=220, height=60, text="PATIENT DETAILS",
                                        image=CTkImage(light_image=ing), command=lambda: patient_form(root))
patientbutton.place(x=30, y=250)
ing2 = Image.open("doctor.png")
patientbutton = customtkinter.CTkButton(master=frame1, width=220, height=60, text="DOCTOR DETAILS",
                                        image=CTkImage(light_image=ing2), command=lambda: doctor_form(root))
patientbutton.place(x=30, y=350)
ing3 = Image.open("appointment.png")
patientbutton = customtkinter.CTkButton(master=frame1, width=220, height=60, text="APPOINTMENTS",
                                        image=CTkImage(light_image=ing3), command=lambda: appoinment_form(root))
patientbutton.place(x=30, y=450)
ing4 = Image.open("diet.png")
dietrybutton = customtkinter.CTkButton(master=frame1, width=220, height=60, text="DIETARY",
                                       image=CTkImage(light_image=ing4), command=lambda: diet_form(root))
dietrybutton.place(x=30, y=550)
doctframe1 = customtkinter.CTkFrame(master=root, width=350, height=200, corner_radius=20, fg_color="#0A5682")
doctframe1.place(x=500, y=200)
docu = CTkImage(Image.open('medical-team.png'), size=(85, 85))
CTkLabel(doctframe1, image=docu, text=' ').place(x=135, y=20)
CTkLabel(doctframe1, text='DOCTORS', font=('bold', 17)).place(x=135, y=100)
docucount_label = CTkLabel(doctframe1, text='0', font=('bold', 30))
docucount_label.place(x=165, y=130)
doctframe2 = customtkinter.CTkFrame(master=root, width=350, height=200, corner_radius=20, fg_color="#0A5682")
doctframe2.place(x=1000, y=200)
pat = CTkImage(Image.open('patient.png'), size=(85, 85))
CTkLabel(doctframe2, image=pat, text=' ').place(x=135, y=20)
CTkLabel(doctframe2, text='PATIENTS', font=('bold', 17)).place(x=135, y=100)
patcount_label = CTkLabel(doctframe2, text='0', font=('bold', 30))
patcount_label.place(x=165, y=130)
doctframe3 = customtkinter.CTkFrame(master=root, width=600, height=200, corner_radius=20, fg_color="#0A5682")
doctframe3.place(x=600, y=500)
appo = CTkImage(Image.open('appointment (1).png'), size=(85, 85))
CTkLabel(doctframe3, image=appo, text=' ').place(x=255, y=20)
CTkLabel(doctframe3, text='APPOINTMENTS', font=('bold', 17)).place(x=225, y=100)
appocount_label = CTkLabel(doctframe3, text='0', font=('bold', 30))
appocount_label.place(x=289, y=130)
update_counts()
def periodic_update():
    update_counts()
    root.after(10000, periodic_update)
periodic_update()
def show_symptom_distribution():
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:
        cursor.execute("SELECT SYMPTOMS FROM patient_details")
        symptoms = cursor.fetchall()
    except Exception as e:
        return
    try:
        symptom_counts = Counter(
            symptom.strip()
            for row in symptoms if row[0]  # Ensure row[0] exists
            for symptom in row[0].split(',')
        )
    except Exception as e:
        print(f"Error processing symptoms: {e}")
        return
    if not symptom_counts:
        return
    labels, counts = zip(*symptom_counts.items())
    stats_frame = tk.Frame(root, bd=2, relief="raised")
    stats_frame.place(x=100, y=200, width=700, height=700)
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.bar(labels, counts, color='skyblue', edgecolor='black')
    ax.set_title("Patient Count by Symptom", fontsize=12, fontweight='bold')
    ax.set_xlabel("Symptoms", fontsize=10)
    ax.set_ylabel("Number of Patients", fontsize=10)
    ax.tick_params(axis='x', rotation=45)
    canvas = FigureCanvasTkAgg(fig, master=stats_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    close_button = tk.Button(stats_frame, text="X", command=stats_frame.destroy, bg="red", fg="white")
    close_button.place(relx=1, rely=0, anchor="ne")
    cursor.close()
    connectio.close()
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from collections import Counter
from datetime import datetime
import matplotlib.dates as mdates
from matplotlib.ticker import MaxNLocator
def show_admissions_discharges():
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    cursor.execute("SELECT DOA, DOD FROM patient_details")
    records = cursor.fetchall()
    admission_dates = [record[0] for record in records if record[0]]  # DOA
    discharge_dates = [record[1] for record in records if record[1]]  # DOD
    admission_months = [date.strftime('%Y-%m') for date in admission_dates]
    discharge_months = [date.strftime('%Y-%m') for date in discharge_dates]
    admission_counts = Counter(admission_months)
    discharge_counts = Counter(discharge_months)
    months = sorted(set(admission_counts.keys()).union(set(discharge_counts.keys())))
    admission_values = [admission_counts.get(month, 0) for month in months]
    discharge_values = [discharge_counts.get(month, 0) for month in months]
    stats_frame = tk.Frame(root, bd=2, relief="raised")
    stats_frame.place(x=100, y=500, width=600, height=400)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(months, admission_values, label="Admissions", marker='o', color='blue', linestyle='-', linewidth=2)
    ax.plot(months, discharge_values, label="Discharges", marker='o', color='green', linestyle='-', linewidth=2)
    ax.set_title("Admissions and Discharges Over Time (Monthly)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of Patients")
    ax.set_xticks(months[::1])
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xticklabels(months, rotation=45)
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend()
    plt.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=stats_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)
    close_button = tk.Button(stats_frame, text="X", command=stats_frame.destroy, bg="red", fg="white")
    close_button.place(x=0,y=0)
    cursor.close()
    connectio.close()
root.mainloop()
