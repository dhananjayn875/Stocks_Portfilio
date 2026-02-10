import tkinter as tk
from tkinter import *
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import PIL
from PIL import Image, ImageTk, ImageDraw, ImageFont
from datetime import datetime
import csv
import numpy as np
import requests
import atexit
import mysql.connector as c

#databse connected
cnx = c.connect(
    host="localhost",
    user="root",
    password="user",
    database="stocks_db"
)
cursor = cnx.cursor()
def close_resources():
    if cursor:
        cursor.close()
    if cnx:
        cnx.close()
    print("Thank You for using our program. Bye")
#database closed

#main window of the app
def main_window():
    window = tk.Tk()
    window.title("Stock Market Portfolio")
    window.geometry("1200x720")
    global my_tree
    my_tree = ttk.Treeview(window, show='headings', height=5)
    style = ttk.Style()
          
    placeholder = ['', '', '', '', '']

    for i in range(5):
        placeholder[i] = tk.StringVar()

    #API connection to get realtime stock infoemation
    def get_stock_data(stock_symbol):
        api_key = "TLL5BHVZL1XAH37V"
        url = f"https://www.alphavantage.co/query?function=TIME_SERIES_MONTHLY&symbol={stock_symbol}&apikey={api_key}"
        data = requests.get(url).json()
        print(data)
        return data

    #read stocks of the logged-in user
    def read():
        sql = '''
        SELECT stock_id, name, price, quantity, category, date 
        FROM stocks WHERE user_id = %s
        '''
        cursor.execute(sql, (logged_in_user_id,))
        data = cursor.fetchall()
        cnx.commit()
        return data

    #refreshes the table to get realtime data
    def refreshTable():
        for data in my_tree.get_children():
            my_tree.delete(data)
        for Array in read():
            print(Array)
            my_tree.insert(parent="", index="end", iid=Array[0], text="", values=(Array), tag="orow")
        my_tree.tag_configure('orow', background="#EEEEEE")

    #sets the values if stock to a placeholder list
    def setph(word,num):
        for ph in range(0,5):
            if ph==num:
                placeholder[ph].set(word)

    #buys the stock
    def save():
        stockId = str(stockIdEntry.get())
        name = str(nameEntry.get())
        price = str(priceEntry.get())
        qnt = str(qntEntry.get())
        cat = str(categoryCombo.get())
        dt = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        if (not(stockId and stockId.strip()) or not (name and name.strip()) or 
            not(price and price.strip()) or not (qnt and qnt.strip()) or not(cat and cat.strip())):
            messagebox.showwarning("", "Please fill up all entries")
            return
        else:
            try:
                sql = """
                INSERT INTO stocks(stock_id, name, price, quantity, category, date, user_id) 
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (stockId, name, price, qnt, cat, dt, logged_in_user_id))
                cnx.commit()
                for num in range(0,5):
                    setph('',(num))
            except:
                messagebox.showwarning("Duplicate Stocks!!","A stock with the same Stock Id already exists.")
                return
            refreshTable()

    #displayes the selected stock in the text box
    def select():
        try:
            selected_stock = my_tree.selection()[0]
            stockId = str(my_tree.item(selected_stock)['values'][0])
            name = str(my_tree.item(selected_stock)['values'][1])
            price = str(my_tree.item(selected_stock)['values'][2])
            qnt = str(my_tree.item(selected_stock)['values'][3])
            cat = str(my_tree.item(selected_stock)['values'][4])
            setph(stockId,0)
            setph(name,1)
            setph(price,2)
            setph(qnt,3)
            setph(cat,4)
        except:
            messagebox.showwarning("","Please select a data row")
            return
    
    #sells the stocks
    def delete():
        try:
            if(my_tree.selection()[0]):
                selected_stock = my_tree.selection()[0]
                stock_id = str(my_tree.item(selected_stock)['values'][0])
                name = str(my_tree.item(selected_stock)['values'][1])
                price = float(my_tree.item(selected_stock)['values'][2])
                qnt = int(my_tree.item(selected_stock)['values'][3])
                decision = messagebox.askquestion("!!",f"Are you sure you want to sell {name} at {price}$")
                if (decision != 'yes'):
                    return
                else:
                    try:
                        sql = """
                        DELETE FROM stocks  
                        WHERE stock_id = %s AND user_id = %s
                        """
                        cursor.execute(sql,(stock_id, logged_in_user_id))
                        cnx.commit()
                        credited_cash=price*qnt
                        msg=f"Stock has been sold. ${credited_cash}/- Credited to Acount No:1312XXXX1212"
                        messagebox.showinfo("SOLD",msg)
                    except:
                        messagebox.showinfo("","Sorry.Unable to procces request.Err:high traffic.\n Please try again later.")
                    refreshTable()
        except:
            messagebox.showwarning("","Please select a stock to sell")

    #update stocks
    def update():
        selected_stock_id = ''
        try:
            selected_stock = my_tree.selection()[0]
            selected_stock_id= str(my_tree.item(selected_stock)['values'][0])
        except:
            messagebox.showwarning("", "Please select a data row")
        stock_id = str(stockIdEntry.get())
        name = str(nameEntry.get())
        price = str(priceEntry.get())
        qnt = str(qntEntry.get())
        cat = str(categoryCombo.get())
        dt = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        if (not(stock_id and stock_id.strip()) or not (name and name.strip()) 
            or not(price and price.strip()) or not (qnt and qnt.strip()) or not(cat and cat.strip())
            ):
            messagebox.showwarning("", "Please fill up all entries")
            return
        if(selected_stock_id!=stock_id):
            messagebox.showwarning("","You cant change Stock Id")
            return
        try:
            sql = '''
            UPDATE stocks 
            SET name = %s, price = %s, quantity = %s, category = %s, date=%s 
            WHERE stock_id = %s AND user_id = %s
            '''
            cursor.execute(sql,(name, price, qnt, cat, dt, stock_id, logged_in_user_id))
            cnx.commit()
            messagebox.showinfo("", "Stock information updated successfully!")
            for num in range(0,5):
                setph('',(num))
        except Exception as err:
            messagebox.showwarning("","Error occured ref:"+str(err))
            return    
        refreshTable()

    #to search for the given any value of the stock 
    def find():
        stock_id = str(stockIdEntry.get())
        name = str(nameEntry.get())
        price = str(priceEntry.get())
        qnt = str(qntEntry.get())
        cat = str(categoryCombo.get())
        if (stock_id and stock_id.strip()):
            sql = f"SELECT * FROM stocks WHERE stock_id like '%{stock_id}%' and user_id={logged_in_user_id}"

        elif (name and name.strip()):
            sql = f"SELECT * FROM stocks WHERE stock_id like '%{name}%' and user_id={logged_in_user_id}"
        else:
            messagebox.showwarning("Error!","Please enter Stock Id or Name to Search.")
            return
        cursor.execute(sql)

        try:
            result = cursor.fetchall()
            for num in range(0,5):
                setph(result[0][num],(num))
            cnx.commit()

        except:
            messagebox.showwarning("","No data found")

    #pie chart function
    def show_pie_chart():
        data = read()
        labels = [row[1] for row in data]
        sizes = [row[2] * row[3] for row in data]
        colors = plt.cm.Paired(np.linspace(0, 1, len(sizes)))
        
        plt.figure(figsize=(8, 6))
        plt.pie(sizes, autopct='%1.1f%%', colors=colors, labels=labels, shadow=True)
        plt.legend(labels=labels, loc="upper left")
        plt.title("Stock Distribution")
        plt.axis('equal')
        plt.show()

    #show stock analysis through a lina graph
    def show_line_graph():
        stock_symbol = str(stockIdEntry.get())
        stockdata = get_stock_data(stock_symbol)
        if len(stockdata)<2:
            messagebox.showwarning("Error",'''The entered Stock.Id is not a valid stock symbol.
            \nPlease enter a valid Stock symbol (eg.AMZN,MSFT,AAPL,IBM...) and try again.''')
            return 
        dates = list(stockdata['Monthly Time Series'].keys())
        close_prices = [float(stockdata['Monthly Time Series'][date]['4. close']) for date in dates]
        volumes = [int(stockdata['Monthly Time Series'][date]['5. volume']) for date in dates]
        dates = [datetime.strptime(date, '%Y-%m-%d') for date in dates]

        #create a tkinter window
        root = tk.Tk()
        root.title("Stock Prices and Volume")
        root.configure(bg="#A8D5BA")
        fig, ax1 = plt.subplots(figsize=(80, 10), dpi=80)

        #plot the y-axis
        ax1.plot(dates, close_prices, 'b-', label="Close Price", linewidth=1.3)
        ax1.set_xlabel("", fontsize=8)
        ax1.set_ylabel('Close Price ($)',color='Blue',fontsize=11.5)
        ax1.tick_params(axis='y', labelcolor='blue',labelsize=11.5)
        ax1.tick_params(axis='x', labelcolor='blue',labelsize=11.5)

        #plot x axis
        ax2 = ax1.twinx()
        ax2.plot(dates, volumes, 'r-', label="Volume",linewidth=1.3)
        ax2.set_ylabel('Volume',color='Red',fontsize=11.8)
        ax2.tick_params(axis='y', labelcolor='red',labelsize=11.8)

        #label dates in y axis
        from matplotlib.dates import AutoDateLocator, AutoDateFormatter
        locator = AutoDateLocator(interval_multiples=True)
        formatter = AutoDateFormatter(locator)
        ax1.xaxis.set_major_locator(locator)
        ax1.xaxis.set_major_formatter(formatter)
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, fontsize=10)
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, loc: "${:,}".format(int(x))))
        from matplotlib.ticker import MaxNLocator
        ax1.xaxis.set_major_locator(MaxNLocator(nbins=30))  # Limit to 10 bins

        plt.title(f"{stock_symbol} Statistics Data", fontsize=14)
        ax1.grid(True)
        ax1.legend(loc='upper left', fontsize=10)
        ax2.legend(loc='upper right', fontsize=10)

        #background color for the plot
        fig.patch.set_facecolor('#A8D5BA')  
        fig.subplots_adjust(top=0.95,bottom=0.1,right=0.94,left=0.075) 
        
        #canvas to plot in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=root)
        canvas.draw()
        canvas.get_tk_widget().pack()

        root.mainloop()
    
    #downloads a excel file containing the stocks data
    def exportExcel():
        sql="SELECT stock_id,name,price,quantity,category,date FROM stocks where user_id=%s ORDER BY date DESC"
        cursor.execute(sql%(logged_in_user_id,))
        dataraw=cursor.fetchall()
        print(dataraw)
        date=((str(datetime.now()).replace(' ','_')).replace(':','-'))[0:16]
        with open("stocks_"+date+".csv", 'a', newline='') as f:
            w=csv.writer(f, dialect='excel')
            for record in dataraw:
                w.writerow(record)
        print("saved: stocks_"+date+".csv")
        cnx.commit()
        messagebox.showinfo("", "Excel file downloaded. Check the script's folder")
    
    #info about the devs and the how to use the program
    def show_info():
        info_window = Toplevel()
        info_window.attributes("-topmost", 1)#so that the window stay above main_window
        info_window.title("About the Program")
        info_window.geometry("540x405") 
        bg_image = Image.open("C:/Users/dhana/Desktop/comp pro/bg1.gif")

        label= tk.Label(info_window)
        label.pack(fill="both",expand=True)
        
        description = ('''                                      
                                                Welcome to the program!\n
            This tool helps you manage stocks effectively.
            Features include viewing, buying, selling, modifying stock data
            and realtime stock price analytics.\n
            Instructions:
            1. Use the manage menu to select features.
            2. Enter stock details in the respective fields.
            3. Buy your stocks using the 'Buy' button.
            4. To sell your stock, select the stock and push 'Sell Stock'.
            5. To veiw current stock prices, enter a valid Stock symbol of any 
                company and press 'Market Analytics' Button.
            6. To veiw you stock share graphycally, press 'Show Pie Graph' Button.
            7. To export your stock portfolio onto an excel file for better portabilty,
                press 'Export Excel' Button. \n
            Enjoy using the application!"
        ''')

        #integrating realtime graphics to a program
        def update_frame(frame_index):
            if not info_window.winfo_exists():  
                return  
            try:
                bg_image.seek(frame_index)#goes to next frame 

                #makes copy of the current frame
                frame = bg_image.copy()
                frame = frame.resize((540,405), Image.LANCZOS)
                draw = ImageDraw.Draw(frame)
                
                #add text to the frame
                draw.text((-19, 5),description,fill="white",font=ImageFont.truetype("arialbd.ttf",15),
                        stroke_width=0.7,stroke_fill="black")
                
                #convert the frame to PhotoImage
                frame_photo = ImageTk.PhotoImage(frame)
                label.config(image=frame_photo)
                label.image = frame_photo #reference to prevent garbage collection
                
                #time the next frame
                frame_index = (frame_index + 1) % bg_image.n_frames
                info_window.after(bg_image.info['duration'], update_frame, frame_index)
            except EOFError:
                pass  #when there no more frames

        #starts the animation
        update_frame(0)

        info_window.mainloop()
 
 #menu frame ,form frames, button and entries and textboxes
    frame = tk.Frame(window,bg='#02577A')
    frame.pack()

    btncolor = "#0D98BA"

    #creates manage frame
    manageframe = tk.LabelFrame(frame, text='MENU', borderwidth=5)
    manageframe.grid(row=0, column=0, sticky="W", padx=[10, 10], pady=17, ipadx=[180])

    #define buttons
    savebtn = Button(manageframe, text='Buy Stock', width=12, borderwidth=4, bg=btncolor, fg='White', command=save)
    selectbtn=Button(manageframe, text='Select', width=10, borderwidth=4, bg=btncolor, fg='White',command=select)
    deletebtn=Button(manageframe, text='Sell Stock', width=12, borderwidth=4, bg=btncolor, fg='White',command=delete)
    updatebtn = Button(manageframe, text='Update', width=10, borderwidth=4, bg=btncolor, fg='White', command=update)
    findbtn=Button(manageframe, text='Search', width=10, borderwidth=4, bg=btncolor, fg='White',command=find)
    chartbtn = Button(manageframe, text="Show Pie Chart", width=13, borderwidth=4, bg=btncolor, 
                        fg="White",command=show_pie_chart)
    exportExcelbtn = Button(manageframe, text="Export Excel", width=11, borderwidth=4, bg=btncolor,
                         fg="White", command=exportExcel)
    showinfobtn = Button(manageframe, text="Info", width=9, borderwidth=4, bg=btncolor, fg="White",command=show_info)

    #display buttons
    savebtn.grid(row=0, column=0, padx=5, pady=5)
    selectbtn.grid(row=0, column=1, padx=5, pady=5)
    deletebtn.grid(row=0, column=2,padx=5,pady=5)
    updatebtn.grid(row=0, column=3, padx=5, pady=5)
    findbtn.grid(row=0, column=4, padx=5, pady=5)
    chartbtn.grid(row=0, column=6, padx=5, pady=5)
    exportExcelbtn.grid(row=0, column=7, padx=5, pady=5)
    showinfobtn.grid(row=0, column=8, padx=5, pady=5)

    # Form frame
    entriesframe = tk.LabelFrame(frame, text='Form', borderwidth=5)
    entriesframe.grid(row=1, column=0, sticky="W", padx=[40, 200], pady=[2,17], ipadx=[6])

    #text labels
    stockIdLabel = Label(entriesframe, text="Stock.Id", anchor="e", width="10")
    nameLabel = Label(entriesframe, text="Name", anchor="e", width="10")
    priceLabel = Label(entriesframe, text="Price", anchor="e", width="10")
    qntLabel = Label(entriesframe, text="Qnt", anchor="e", width="10")
    categoryLabel = Label(entriesframe, text="Category", anchor="e", width="10")

    #place labels
    stockIdLabel.grid(row=0, column=0, padx=10)
    nameLabel.grid(row=1, column=0, padx=10)
    priceLabel.grid(row=2, column=0, padx=10)
    qntLabel.grid(row=3, column=0, padx=10)
    categoryLabel.grid(row=4, column=0, padx=10)

    category = ['Networking', 'Semiconductors', 'Tech', 'Steel', 'Petroleum', 'Gold', 'Software', 'Automobile']

    #define textboxes and give destination in the placeholder 
    stockIdEntry = Entry(entriesframe, width=50, textvariable=placeholder[0])
    nameEntry = Entry(entriesframe, width=50, textvariable=placeholder[1])
    priceEntry = Entry(entriesframe, width=50, textvariable=placeholder[2])
    qntEntry = Entry(entriesframe, width=50, textvariable=placeholder[3])
    categoryCombo = ttk.Combobox(entriesframe, width=47, textvariable=placeholder[4], values=category)

    #places textboxes
    stockIdEntry.grid(row=0, column=2, padx=5, pady=5)
    nameEntry.grid(row=1, column=2, padx=5, pady=5)
    priceEntry.grid(row=2, column=2, padx=5, pady=5)
    qntEntry.grid(row=3, column=2, padx=5, pady=5)
    categoryCombo.grid(row=4, column=2, padx=5, pady=5)
    
    #creating and placing line graph button in "Form" frame
    linegraphbtn=Button(entriesframe,text="Market Analytics",width=16, borderwidth=4, bg=btncolor,
                         fg='White',command=show_line_graph)
    linegraphbtn.grid(row=0,column=3,padx=5,pady=5)

 #my_tree and its styling
    style.configure(window)
    style = ttk.Style()
    style.theme_use("clam")

    #body styles
    style.configure("Treeview",background="#E8E8E8",foreground="black",rowheight=23,
                    fieldbackground="#E8E8E8",font=("Calibri", 11))
    style.map("Treeview", background=[("selected", "#347083")])

    #headingss
    style.configure("Treeview.Heading",font=("Calibri", 14, "bold"),background="#4CAF50",
                    foreground="white",borderwidth=2)
    style.map("Treeview.Heading", background=[("active", "#5FB878")])

    #scrollbar styles
    style.configure("Vertical.TScrollbar",background="#4CAF50",troughcolor="#D3D3D3",
                    arrowcolor="white",bordercolor="#4CAF50")

    bg_image = PhotoImage(file="C:/Users/dhana/Desktop/comp pro/bg2.png")
    #creates canvas for bg img
    canvas = Canvas(window, width=1200, height=760)
    canvas.pack(fill="both", expand=True)
    canvas.create_image(0, 0, anchor="nw", image=bg_image)
    
    #creates the table to display stock info
    my_tree = ttk.Treeview(window, show='headings', height=20)
    my_tree['column'] = ("Stock Id", "Name", "Price", "Quantity", "Category", "Date")
    my_tree.column("#0", width=0, stretch=NO)
    my_tree.column("Stock Id", anchor=W, width=70)
    my_tree.column("Name", anchor=W, width=125)
    my_tree.column("Price", anchor=W, width=125)
    my_tree.column("Quantity", anchor=W, width=125)
    my_tree.column("Category", anchor=W, width=150)
    my_tree.column("Date", anchor=W, width=150)

    #headings and width of the columns
    my_tree.heading("Stock Id", text="Stock Id", anchor=W)
    my_tree.heading("Name", text="Name", anchor=W)
    my_tree.heading("Price", text="Price", anchor=W)
    my_tree.heading("Quantity", text="Quantity", anchor=W)
    my_tree.heading("Category", text="Category", anchor=W)
    my_tree.heading("Date", text="Date Time", anchor=W)
    my_tree.place(x=20, y=350, width=1000, height=500)
    my_tree.tag_configure('orow', background="#EEEEEE")

    #display my_tree
    my_tree.place(x=40, y=320, width=900, height=380)
    window.lift(my_tree)#tree above the image

    #creates scrollbar
    tree_scroll = ttk.Scrollbar(window, orient="vertical", command=my_tree.yview)
    tree_scroll.place(x=940, y=320, height=380)
    my_tree.configure(yscrollcommand=tree_scroll.set)

    #makes a temp img to prevent it being refreshed(garbage recollection)
    my_tree.bg_image_ref = bg_image 
    refreshTable()
    
    #main_window gets over, restart by dooing the mainloop()
    window.resizable(0, 0)
    window.mainloop()

#function to show the login/sign up window
def login_window():
    global login_window, username_entry, password_entry

    #login function
    def login():
        username = username_entry.get()
        password = password_entry.get()
        cursor.execute("SELECT user_id FROM users WHERE username = %s AND password = %s", (username, password))
        result = cursor.fetchone()
        if result:
            global logged_in_user_id
            logged_in_user_id = result[0]
            login_window.destroy()
            main_window()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    #sign-up function
    def sign_up():
        username = username_entry.get()
        password = password_entry.get()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
            cnx.commit()
            messagebox.showinfo("Success", "Account created successfully! Please log in.")
        except c.errors.IntegrityError:
            messagebox.showerror("Error", "Username already exists")

    #creating the login window element
    login_window = Tk()
    login_window.title("Stock Market Portfolio App")
    login_window.geometry("800x600")

    #oad and display the background image
    bg_image = Image.open("C:/Users/dhana/Desktop/comp pro/bg.png")
    bg_photo = ImageTk.PhotoImage(bg_image.resize((800, 600), Image.LANCZOS))
    bg_label = Label(login_window, image=bg_photo)
    bg_label.image = bg_photo
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)

    #welcome heading
    welcome_label = Label(login_window, text="Welcome to Stock Market Portfolio App",
                        font=("Helvetica", 20, "bold"), bg="#02577A", fg="white")
    welcome_label.pack(pady=30)

    login_frame = Frame(login_window, padx=20, pady=20, relief=RAISED, borderwidth=2,bg="#02577A")
    login_frame.pack(pady=[50,0])

    Label(login_frame, text="Username:", font=("Helvetica", 12, "bold"), 
        bg="#02577A", fg="white").grid(row=0, column=0, pady=5)

    username_entry = Entry(login_frame, width=30, font=("Helvetica", 12))
    username_entry.grid(row=0, column=1, pady=5)

    Label(login_frame, text="Password:", font=("Helvetica", 12, "bold"), 
        bg="#02577A", fg="white").grid(row=1, column=0, pady=5)

    password_entry = Entry(login_frame, width=30, font=("Helvetica", 12), show="*")
    password_entry.grid(row=1, column=1, pady=5)

    #button frame
    button_frame = Frame(login_window, bg="#02577A")
    button_frame.pack(pady=30)

    #login and sign-in buttons
    Button(button_frame, text="Login", command=login, font=("Helvetica", 12, "bold"),
        bg="#0D98BA", fg="white",width=10).grid(row=0, column=0, padx=5)
    Button(button_frame, text="Sign Up", command=sign_up, font=("Helvetica", 12, "bold"),
        bg="#0D98BA", fg="white",width=10).grid(row=0, column=1, padx=5)

    #footer
    footer_label = Label(login_window, text='''Manage your stock portfolio easily and efficiently!
    Computer Project by-Dhananjay N,Chris Sabu,Deveshri''',font=("Helvetica", 10), bg="#02577A", fg="white")
    footer_label.pack(side=BOTTOM, pady=20)

    login_window.resizable(0,0)
    login_window.mainloop()
    
#global variable to hold the user_id
logged_in_user_id = None

#starts the application by showing the login window
login_window()
#closes recources at exit so that connection leak doesnt happen in the database
atexit.register(close_resources)