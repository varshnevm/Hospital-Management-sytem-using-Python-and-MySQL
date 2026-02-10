import tkinter
import customtkinter
from PIL import ImageTk, Image
from tkinter import messagebox
from customtkinter import CTkImage
customtkinter.set_appearance_mode("System")
customtkinter.set_default_color_theme("dark-blue")
app = customtkinter.CTk()
app.geometry('930x478')
app.title('Login')
def login():
    if  entry1.get()=='' or  entry2.get()=='':
        messagebox.showerror('ERROR','Fields cannot be empty',)
    elif entry1.get()=='Varshne'and entry2.get()=='1234':
        app.destroy()
        import NEXTPAGE1
    elif entry1.get()=='Shubhakarini' and  entry2.get()=='5678':
        app.destroy()
        import NEXTPAGE2
    else:
        messagebox.showerror('Error','Please enter correct credentials')
img1 =   ImageTk.PhotoImage(Image.open("pattern (1).jpg"))
l1 =  customtkinter.CTkLabel(master=app, image=img1)
l1.pack()
frame = customtkinter.CTkFrame(master=l1, width=320, height=360, corner_radius=15)
frame.place(relx=0.5, rely=0.5, anchor=tkinter.CENTER)
l2 = customtkinter.CTkLabel(master=frame, text=" LOG INTO YOUR ACCOUNT", font=('Century Gothic', 20))
l2.place(x=30, y=45)
entry1 = customtkinter.CTkEntry(master=frame, width=220, placeholder_text='Username')
entry1.place(x=50, y=110)
entry2 = customtkinter.CTkEntry(master=frame, width=220, placeholder_text='Password', show="*")
entry2.place(x=50, y=165)
l3 = customtkinter.CTkLabel(master=frame, text="Forget password?", font=('Century Gothic', 12))
l3.place(x=155, y=195)
button1 = customtkinter.CTkButton(master=frame, width=220, text="Login", corner_radius=6,command=login)
button1.place(x=50, y=240)
app.mainloop()