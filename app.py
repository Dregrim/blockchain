import hashlib
import keys_generator as kg
import json
from blockchain import *
import datetime

class Account():
    def __init__(self, file_name):
        self.file_name = file_name
        self.blockchain = Blockchain()
        try:
            with open(file_name, "r") as file:
                data = json.load(file)
                self.id = data["id"]
                self.wallet = data["wallet"]
                self.balance = data["balance"]
                
        except FileNotFoundError:
            print("File not found")
    def createAccount(self):
        self.private_key, self.public_key = kg.generate_keys()
        self.id = hashlib.sha256(self.public_key.encode()).hexdigest()
        self.balance = int(0)
        self.wallet = {'private': self.private_key,
                        'public':self.public_key}
        self.data = {'id':self.id,
                    'wallet': self.wallet,
                    'balance':self.balance}
        with open(self.file_name, 'w') as file:
            print('id: '+ self.id+'\nprivate: '+self.private_key+'\npublic: '+self.public_key +'\nbalance: '+str(self.balance))
            json.dump(self.data, file)
        self.addAccoutToDb(self.id,self.public_key)

    def addAccoutToDb(self, id, public):
        try:
            with open("accounts.json", "r") as file:
                db_data = json.load(file)
        except FileNotFoundError:
            db_data = {}
        data = {'id': id,
                'public': public,
                'balance': 0}
        db_data.append(data)
        with open("accounts.json", 'w') as file:
                json.dump(db_data, file)
        
                
    def updateBalance(self, user_id, new_balance):
    # Read data from JSON file
        with open("accounts.json", "r") as file:
            db_data = json.load(file)
        with open(self.file_name, "r") as file:
            user_data = json.load(file)
        # Update user's balance
        for item in db_data:
            if item['id'] == user_id:
                item["balance"] = new_balance
        if user_data['id'] == user_id:
                user_data["balance"] = new_balance
                print('Balance has been updated.')

        # Write updated data back to JSON file
        with open("accounts.json", "w") as file:
            json.dump(db_data, file)
        with open(self.file_name, "w") as file:
            json.dump(user_data, file)
    
    def createPaymentOp(self, receiver_id, amount):
        with open("accounts.json", "r") as file:
            db_data = json.load(file)
        with open(self.file_name, "r") as file:
            user_data = json.load(file)
        sender_id = user_data['id']
        sender_private_key = user_data['wallet']['private']
        for item in db_data:
            if item['id'] == sender_id:
                sender_public_key = item['public']
        data = sender_id+receiver_id+str(amount)
        signature = self.signOperation(sender_private_key,data)
        if kg.verify_signature(sender_public_key,data,signature):
            if self.idCheck(sender_id,receiver_id):
                if self.compareBalance():
                    for item in db_data:
                        if item["id"] == sender_id:
                            if item['balance'] >= amount:
                                print(str(amount)+' coins was sended to ' + receiver_id)
                                sender_new_balance = item['balance']
                                sender_new_balance = sender_new_balance-amount
                                self.updateBalance(sender_id,sender_new_balance)
                                for item in db_data:
                                    if item["id"] == receiver_id:
                                        receiver_new_balance = item['balance']+amount
                                        self.updateBalance(receiver_id,receiver_new_balance)
                                        self.blockchain.getUserFile(self.file_name)
                                        operation = Transaction()
                                        data = operation.operationsList(sender_id,receiver_id,amount)
                                        block = Block()
                                        block.createBlock(data)
                                        self.blockchain.addBlock(block)
                            else:
                                print('Not enought balance.')
    
    def compareBalance(self):
        db_data = ''
        user_data = ''
        with open("accounts.json", "r") as file:
            db_data = json.load(file)
        with open(self.file_name, "r") as file:
            user_data = json.load(file)
        user_id = user_data['id']
        for item in db_data:
            if item["id"] == user_id:
                if item['balance'] == user_data['balance']:
                    print('Your balance: '+ str(item['balance']) + ' coins')
                    return True
                elif item['balance'] > user_data['balance']:
                    new_balance = item['balance']
                    print('You have received '+ str(new_balance - user_data['balance']) + ' coins')
                    self.updateBalance(user_id,new_balance)
                    print('Your balance: '+ str(item['balance']) + ' coins')
                    return True
                else:
                    print("Wrong balance.")
                    return False
            else:
                print('_'*5)
                # return False
    def idCheck(self, sender_id, receiver_id):
        if sender_id == receiver_id:
            print('You can`t send coins to this user.')
            return False
        else:
            return True
        
    def signOperation(self,key,data):
        signature = kg.sign_data(key,data)
        print(signature)
        return signature


#_________________________________________________________________
import tkinter as tk
from tkinter import filedialog, messagebox
import os

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Blockchain App")
        self.geometry("400x300")
        
        self.label_file = tk.Label(self, text="Select User File:")
        self.label_file.pack()

        self.entry_file = tk.Entry(self, width=50)
        self.entry_file.pack()
        
        self.button_browse = tk.Button(self, text="Browse", command=self.browse_file)
        self.button_browse.pack()
        
        self.create_file_button = tk.Button(self, text="Create", command=self.create_user_file)
        self.create_file_button.pack()

        self.label_balance = tk.Label(self, text="Balance:")
        self.label_balance.pack()
        
        self.button_compare_balance = tk.Button(self, text="Compare Balance", command=self.compare_balance)
        self.button_compare_balance.pack()
        
        self.label_receiver_id = tk.Label(self, text="Receiver ID:")
        self.label_receiver_id.pack()
        
        self.entry_receiver_id = tk.Entry(self, width=30)
        self.entry_receiver_id.pack()
        
        self.label_amount = tk.Label(self, text="Amount:")
        self.label_amount.pack()
        
        self.entry_amount = tk.Entry(self, width=30)
        self.entry_amount.pack()
        
        self.button_send_transaction = tk.Button(self, text="Send Transaction", command=self.send_transaction)
        self.button_send_transaction.pack()
        
    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        self.entry_file.delete(0, tk.END)
        self.entry_file.insert(tk.END, filename)
        self.compare_balance()
        
    def compare_balance(self):
        filename = self.entry_file.get()
        if not filename:
            messagebox.showerror("Error", "Please select a file first.")
            return
        account = Account(filename)
        with open("accounts.json", "r") as file:
            db_data = json.load(file)
        user_id = account.id
        for item in db_data:
            if item["id"] == user_id:
                if item['balance'] != account.balance:
                    account.balance = item['balance']
                    self.update_balance(account)
                    messagebox.showinfo("Balance Updated", "Balance updated from accounts.json.")
                    # Update balance in the user file
                    account.updateBalance(user_id, item['balance'])
                else:
                    self.update_balance(account)
                    
    def update_balance(self, account):
        self.label_balance.config(text=f"Balance: {account.balance}")
        
    def send_transaction(self):
        filename = self.entry_file.get()
        receiver_id = self.entry_receiver_id.get()
        amount = int(self.entry_amount.get())
        if not filename:
            messagebox.showerror("Error", "Please select a file first.")
            return
        account = Account(filename)
        account.createPaymentOp(receiver_id, amount)

    def create_user_file(self):
        save_dir = os.getcwd()
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"account_{timestamp}.json"
        account = Account(file_name)
        account.createAccount()

        messagebox.showinfo("Success", f"Account created and saved to {file_name}")
        self.entry_file.delete(0, tk.END)
        file_path = os.path.join(save_dir, file_name)
        self.entry_file.insert(0, file_path)

if __name__ == "__main__":
    app = App()
    app.mainloop()

#______________________________________________________________________________________________


# account = Account(file_name)
# blockchain.getUserFile(file_name)
# id = '145a7cd5e289e559f225d51be8bc2544fad82cf90c967d853a2ccd8923bfe6c6' #1
# id = 'd08710afc599b176965471b2185b788dc23637f82ea47273579a8c7e39ecbeb9' #2
#id = 'cc60f6f9a60d3321eeab7bf48602a6cf38f9fd617793295929b7522a6bf66863' #3
# account.createPaymentOp(id,1)
