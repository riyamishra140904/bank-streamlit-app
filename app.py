import streamlit as st
import json
import random
import string
from pathlib import Path


# Helper Function 
def is_valid_pin(pin):
    return pin.isdigit() and len(pin) == 4


# Bank Class 
class Bank:
    database = "data.json"

    def __init__(self):
        self.data = self.load_data()

    def load_data(self):
        if Path(self.database).exists():
            with open(self.database, "r") as f:
                return json.load(f)
        return []

    def save_data(self):
        with open(self.database, "w") as f:
            json.dump(self.data, f, indent=4)

    def generate_account_no(self):
        return "".join(random.choices(string.ascii_uppercase + string.digits, k=8))

    def create_account(self, name, age, email, pin):
        if age < 18:
            return False, "Age must be 18+"

        account = {
            "name": name,
            "age": age,
            "email": email,
            "pin": pin,
            "accountNo": self.generate_account_no(),
            "balance": 0
        }

        self.data.append(account)
        self.save_data()
        return True, account
  
    def authenticate(self, acc_no, pin):
        for user in self.data:
            
            if user["accountNo"] == acc_no and user["pin"] == pin:
                return user
        return None

    def deposit(self, user, amount):
        if amount <= 0 or amount > 10000:
            return False
        user["balance"] += amount
        self.save_data()
        return True

    def withdraw(self, user, amount):
        if amount <= 0 or amount > user["balance"]:
            return False
        user["balance"] -= amount
        self.save_data()
        return True

    def delete_account(self, user):
        self.data.remove(user)
        self.save_data()


# Streamlit UI 
st.set_page_config(page_title="Bank Management System", layout="centered")
st.title("🏦 Bank Management System")

bank = Bank()

menu = st.sidebar.selectbox(
    "Select Option",
    ["Create Account", "Deposit Money", "Withdraw Money", "View Details", "Delete Account"]
)

# CREATE ACCOUNT  
if menu == "Create Account":
    st.subheader("Create New Account")

    name = st.text_input("Name")
    age = st.number_input("Age", min_value=1)
    email = st.text_input("Email")
    pin = st.text_input("4-digit PIN", type="password")

    if st.button("Create Account"):
        if not is_valid_pin(pin):
            st.error("PIN must be exactly 4 digits")
        else:
            success, result = bank.create_account(name, age, email, int(pin))
            if success:
                st.success("Account Created Successfully 🎉")
                st.write("Account Number:", result["accountNo"])
            else:
                st.error(result)


# DEPOSIT 
elif menu == "Deposit Money":
    st.subheader("Deposit Money")

    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1, step=1)

    if st.button("Deposit"):
        if not is_valid_pin(pin):
            st.error("Invalid PIN")
        else:
            user = bank.authenticate(acc_no, int(pin))
            if user:
                if bank.deposit(user, int(amount)):
                    st.success("Money Deposited Successfully 💰")
                else:
                    st.error("Invalid Amount (Max ₹10,000)")
            else:
                st.error("Invalid Account or PIN")


#  WITHDRAW  
elif menu == "Withdraw Money":
    st.subheader("Withdraw Money")

    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")
    amount = st.number_input("Amount", min_value=1, step=1)

    if st.button("Withdraw"):
        if not is_valid_pin(pin):
            st.error("Invalid PIN")
        else:
            user = bank.authenticate(acc_no, int(pin))
            if user:
                if bank.withdraw(user, int(amount)):
                    st.success("Money Withdrawn Successfully 💸")
                else:
                    st.error("Insufficient Balance")
            else:
                st.error("Invalid Account or PIN")


#  VIEW DETAILS  
elif menu == "View Details":
    st.subheader("Account Details")

    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")

    if st.button("View"):
        if not is_valid_pin(pin):
            st.error("Invalid PIN")
        else:
            user = bank.authenticate(acc_no, int(pin))
            if user:
                st.json(user)
            else:
                st.error("Invalid Account or PIN")


# DELETE ACCOUNT 
elif menu == "Delete Account":
    st.subheader("Delete Account ⚠️")

    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password")

    if st.button("Delete"):
        if not is_valid_pin(pin):
            st.error("Invalid PIN")
        else:
            user = bank.authenticate(acc_no, int(pin))
            if user:
                bank.delete_account(user)
                st.success("Account Deleted Successfully ❌")
            else:
                st.error("Invalid Account or PIN")
