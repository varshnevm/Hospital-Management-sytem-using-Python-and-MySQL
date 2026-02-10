from multiprocessing import connection
from tarfile import data_filter
from tkinter import ttk, Scrollbar
from pymysql.cursors import Cursor
from tkcalendar import DataEntry
from tkcalendar import *
import customtkinter
from PIL import Image
from customtkinter import *
from customtkinter import CTkImage
import pymysql
from tkinter import messagebox
from physicalrecords import physical
def connect_database():
    try:
        connectio=pymysql.connect(host='localhost',user='root',password='varshne@1m',db='hospital_management')
        cursor=connectio.cursor()
    except:
        messagebox.showerror('Error','Database connectivity issue try again,please open mysql command line prompt')
        return None,None

    cursor.execute("CREATE TABLE IF NOT EXISTS patient_details(PatientID INT PRIMARY KEY,NAME VARCHAR(30),AGE INT,GENDER CHAR(10),CONTACT VARCHAR(10),ROOM_NO VARCHAR(4),DOA DATE,DOD DATE,SYMPTOMS VARCHAR(255) DEFAULT NULL,DietPlan TEXT DEFAULT NULL);")
    return connectio,cursor
connect_database()
def view_records(treeview):
    for item in treeview.get_children():
        treeview.delete(item)
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:
        cursor.execute("SELECT * FROM patient_details;")
        records = cursor.fetchall()
        for record in records:
            treeview.insert("", "end", values=record)
    except Exception as e:
        messagebox.showerror("ERROR", f"Error retrieving data: {e}")
    finally:
        cursor.close()
        connectio.close()
def add_patient(patid, name, age, gender, phno, roomno, adate, ddate):
    if not (patid and name and age and gender != 'SELECT' and phno and roomno and adate and ddate):
        messagebox.showerror('ERROR', 'All fields are required except Symptoms and Diet Plan')
        return
    try:
        age = int(age)
    except ValueError:
        messagebox.showerror('ERROR', 'Age must be a number')
        return
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:
        cursor.execute("""
             INSERT INTO patient_details 
             (PatientID, NAME, AGE, GENDER, CONTACT, ROOM_NO, DOA, DOD, SYMPTOMS, DietPlan) 
             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NULL, NULL);
         """, (patid, name, age, gender, phno, roomno, adate, ddate))
        connectio.commit()
        messagebox.showinfo('SUCCESS', 'Patient record added successfully')
    except Exception as e:
        messagebox.showerror('ERROR', f'Error inserting data: {e}')
        connectio.rollback()
    finally:
        cursor.close()
        connectio.close()
def clear_fields(patientidentry,nameentry,ageentry,gender_combobox,phnoentry,ronoentry,dateadmitted_entry,datedisccharged_entry):
    patientidentry.delete(0, "end")
    nameentry.delete(0, "end")
    ageentry.delete(0, "end")
    gender_combobox.set("SELECT")
    phnoentry.delete(0, "end")
    ronoentry.delete(0, "end")
    dateadmitted_entry.set_date("")
    datedisccharged_entry.set_date("")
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
            cursor.execute("DELETE FROM patient_details WHERE PatientID = %s", (patient_id,))
            connectio.commit()
            treeview.delete(selected_item)
            messagebox.showinfo("Success", "Patient record deleted successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Error deleting record: {e}")
        finally:
            cursor.close()
            connectio.close()
def populate_fields(treeview, patientidentry, nameentry, ageentry, gender_combobox, phnoentry, ronoentry, dateadmitted_entry, datedisccharged_entry):
    selected_item = treeview.selection()
    if not selected_item:
        return
    patient_data = treeview.item(selected_item)["values"]
    patientidentry.delete(0, "end")
    patientidentry.insert(0, patient_data[0])
    nameentry.delete(0, "end")
    nameentry.insert(0, patient_data[1])
    ageentry.delete(0, "end")
    ageentry.insert(0, patient_data[2])
    gender_combobox.set(patient_data[3])
    phnoentry.delete(0, "end")
    phnoentry.insert(0, patient_data[4])
    ronoentry.delete(0, "end")
    ronoentry.insert(0, patient_data[5])
    dateadmitted_entry.set_date(patient_data[6])
    datedisccharged_entry.set_date(patient_data[7])
def update_patient(treeview, patientidentry, nameentry, ageentry, gender_combobox, phnoentry, ronoentry, dateadmitted_entry, datedisccharged_entry):
    selected_item = treeview.selection()
    if not selected_item:
        messagebox.showerror("Error", "Please select a patient to update")
        return
    patient_id = patientidentry.get()
    name = nameentry.get()
    age = ageentry.get()
    gender = gender_combobox.get()
    phno = phnoentry.get()
    roomno = ronoentry.get()
    adate = dateadmitted_entry.get()
    ddate = datedisccharged_entry.get()
    if not (patient_id and name and age and gender and phno and roomno and adate and ddate):
        messagebox.showerror("Error", "All fields are required")
        return
    try:
        age = int(age)
    except ValueError:
        messagebox.showerror("Error", "Age must be a number")
        return
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:

        cursor.execute("""
            UPDATE patient_details
            SET NAME = %s, AGE = %s, GENDER = %s, CONTACT = %s, ROOM_NO = %s, DOA = %s, DOD = %s
            WHERE PatientID = %s
        """, (name, age, gender, phno, roomno, adate, ddate, patient_id))
        connectio.commit()

        treeview.item(selected_item, values=(patient_id, name, age, gender, phno, roomno, adate, ddate))
        messagebox.showinfo("Success", "Patient record updated successfully")
    except Exception as e:
        messagebox.showerror("Error", f"Error updating record: {e}")
    finally:
        cursor.close()
        connectio.close()
def search_employee(treeview,search_option,value):
    if search_option == 'SEARCH BY':
        messagebox.showerror('ERROR', 'No option is selected')
        return
    if value == '':
        messagebox.showerror('ERROR', 'Enter the value to search')
        return
    connectio, cursor = connect_database()
    if not cursor or not connectio:
        return
    try:
        query = f"SELECT * FROM patient_details WHERE {search_option} LIKE %s"
        cursor.execute(query, (f'%{value}%',))
        records = cursor.fetchall()
        treeview.delete(*treeview.get_children())
        for record in records:
            treeview.insert('', 'end', values=record)
    except Exception as e:
        messagebox.showerror('ERROR', f'Error due to {e}')
    finally:
        cursor.close()
        connectio.close()
def patient_form(root):
    pat_frame=customtkinter.CTkFrame(master=root,width=1250,height=700)
    pat_frame.place(x=299, y=140)
    headinglabel = CTkLabel(pat_frame, text="MANAGE PATIENT DETAILS",font=('arial',20,'bold'))
    headinglabel.place(x=500,y=0)
    arrow= Image.open("arrow.png")
    backbutton=customtkinter.CTkButton(master=pat_frame,text=" ",width=28,image=CTkImage(light_image=arrow),corner_radius=0.1,command=lambda:pat_frame.place_forget())
    backbutton.place(x=0,y=0)
    top_frame=customtkinter.CTkFrame(master=pat_frame,height=260,width= 1800,corner_radius=0.1)
    top_frame.place(x=0,y=60)
    search_frame=customtkinter.CTkFrame(master=top_frame,height=50,width=1250)
    search_frame.place(x=0,y=0)
    search_combobox=customtkinter.CTkComboBox(master=search_frame,values=["ID","NAME","AGE"],dropdown_fg_color="#0093E9",width=200)
    search_combobox.set("SEARCH BY")
    search_combobox.place(x=340,y=0)
    search_entry=customtkinter.CTkEntry(master=search_frame,width=200)
    search_entry.place(x=550,y=0)
    search_button=customtkinter.CTkButton(master=search_frame,text="SEARCH",width=40,command=lambda: search_employee(pat_treeview,search_combobox.get(),search_entry.get()))
    search_button.place(x=754,y=0)
    showall_button = customtkinter.CTkButton(master=search_frame, text="SHOW ALL", width=40,command=lambda: view_records(pat_treeview))
    showall_button.place(x=825, y=0)
    pat_scroll = Scrollbar(top_frame, orient=VERTICAL)
    pat_treeview = ttk.Treeview(
        master=top_frame,
        yscrollcommand=pat_scroll.set,
        columns=('PatientID', 'NAME', 'AGE', 'GENDER', 'MOBILE NUMBER',
                 'ROOM NUMBER', 'DATE ADMITTED', 'DISCHARGE DATE')
    )
    pat_scroll.place(x=1530, y=60, height= 220)
    pat_scroll.config(command=pat_treeview.yview)
    pat_hscroll = Scrollbar(top_frame, orient=HORIZONTAL, command=pat_treeview.xview)
    pat_hscroll.place(x=0, y=360, width=1400)
    pat_treeview.config(yscrollcommand=pat_scroll.set, xscrollcommand=pat_hscroll.set)
    pat_treeview.place(x=0,y=60)
    pat_treeview.heading('#0', text='')
    pat_treeview.column('#0', width=0, stretch=False)
    pat_treeview.heading("PatientID",text='PatientID')
    pat_treeview.heading("NAME",text='NAME')
    pat_treeview.heading("AGE",text='AGE')
    pat_treeview.heading("GENDER",text='GENDER')
    pat_treeview.heading("MOBILE NUMBER",text='MOBILE NUMBER')
    pat_treeview.heading("ROOM NUMBER",text='ROOM NUMBER')
    pat_treeview.heading("DATE ADMITTED",text='DATE ADMITTED')
    pat_treeview.heading("DISCHARGE DATE",text='DISCHARGE DATE')
    pat_treeview.column('PatientID',width=60)
    pat_treeview.column('NAME',width=300)
    pat_treeview.column('AGE',width=70)
    pat_treeview.column('GENDER',width=200)
    pat_treeview.column('MOBILE NUMBER',width=300)
    pat_treeview.column('ROOM NUMBER',width=100)
    pat_treeview.column('DATE ADMITTED',width=300)
    pat_treeview.column('DISCHARGE DATE',width=200)
    pat_treeview.bind("<<TreeviewSelect>>",lambda event: populate_fields(pat_treeview, patientidentry, nameentry, ageentry, gender_combobox,phnoentry, ronoentry, dateadmitted_entry, datedisccharged_entry))
    detail_frame=customtkinter.CTkFrame(master=pat_frame,width=1800,height=350,corner_radius=0.5)
    detail_frame.place(x=0,y=320)
    patientidlabel= customtkinter.CTkLabel(master=detail_frame,text='PatientID')
    patientidlabel.place(x=240,y=40)
    patientidentry=customtkinter.CTkEntry(master=detail_frame,width=150)
    patientidentry.place(x =300,y=40)
    namelabel = customtkinter.CTkLabel(master=detail_frame, text='Name')
    namelabel.place(x=240, y=85)
    nameentry = customtkinter.CTkEntry(master=detail_frame, width=150)
    nameentry.place(x=300, y=85)
    agelabel = customtkinter.CTkLabel(master=detail_frame, text='AGE')
    agelabel.place(x=240, y=135)
    ageentry = customtkinter.CTkEntry(master=detail_frame, width=150)
    ageentry.place(x=300, y=135)
    genderlabel = customtkinter.CTkLabel(master=detail_frame, text=' GENDER')
    genderlabel.place(x=240, y=185)
    gender_combobox = customtkinter.CTkComboBox(master=detail_frame, values=['FEMALE','MALE','OTHERS'],
                                                dropdown_fg_color="#0093E9", width=200)
    gender_combobox.set("SELECT")
    gender_combobox.place(x=300, y=185)
    phnolabel = customtkinter.CTkLabel(master=detail_frame, text=' PHONE NUMBER')
    phnolabel.place(x=680, y=40)
    phnoentry = customtkinter.CTkEntry(master=detail_frame, width=150)
    phnoentry.place(x=800, y=40)
    ronolabel = customtkinter.CTkLabel(master=detail_frame, text='ROOM NUMBER')
    ronolabel.place(x=680, y=85)
    ronoentry = customtkinter.CTkEntry(master=detail_frame, width=150)
    ronoentry.place(x=800, y=85)
    dateadmitted_label=customtkinter.CTkLabel(master=detail_frame,text="DATE ADMITTED")
    dateadmitted_label.place(x=680,y=135)
    dateadmitted_entry=DateEntry(master=detail_frame,width=30,height=70,state='readonly',date_pattern='yyyy-mm-dd')
    dateadmitted_entry.place(x=1005,y=175)
    datedisccharged_label = customtkinter.CTkLabel(master=detail_frame, text="DATE DISCHARGED")
    datedisccharged_label.place(x=680, y=195)
    datedisccharged_entry = DateEntry(master=detail_frame, width=30, height=70, state='readonly',date_pattern='yyyy-mm-dd')
    datedisccharged_entry.place(x=1005, y=250)
    addbutton=customtkinter.CTkButton(master=detail_frame,text='ADD',width=80,command= lambda: add_patient(patientidentry.get(),nameentry.get(),ageentry.get(),gender_combobox.get(),phnoentry.get(),ronoentry.get(),dateadmitted_entry.get(),datedisccharged_entry.get()))
    addbutton.place(x=350,y=270)
    updatebutton = customtkinter.CTkButton(master=detail_frame, text='UPDATE', width=80,command=lambda: update_patient(pat_treeview, patientidentry, nameentry, ageentry, gender_combobox,phnoentry, ronoentry, dateadmitted_entry, datedisccharged_entry))
    updatebutton.place(x=450, y=270)
    deletebutton = customtkinter.CTkButton(master=detail_frame, text='DELETE', width=80,command=lambda :delete_patient(pat_treeview, patientidentry))
    deletebutton.place(x=550, y=270)
    clearbutton = customtkinter.CTkButton(master=detail_frame, text='CLEAR', width=80,command= lambda :clear_fields(patientidentry,nameentry,ageentry,gender_combobox,phnoentry,ronoentry,dateadmitted_entry,datedisccharged_entry))
    clearbutton.place(x=650, y=270)
    physical_button = customtkinter.CTkButton(master=detail_frame, text="PHYSICAL RECORDS", width=90,
                                              command=lambda: physical(root))
    physical_button.place(x=850, y=270)