import streamlit as st
import json
import os
from datetime import date

DATA_FILE = "data.json"

# --- Load or Init Data ---
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    else:
        return {
            "salary": 0,
            "expenses": [],
            "expense_master": []
        }

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load_data()

st.title("💸 Salary & Expense Tracker")

# --- Add Salary ---
st.header("1. ➕ Add Salary")
salary = st.number_input("Enter Salary Amount", min_value=0, step=100)
if st.button("Add Salary"):
    data["salary"] += salary
    save_data(data)
    st.success(f"₹{salary} added. New Balance: ₹{data['salary']}")

st.divider()

# --- Add Expense to Master List ---
st.header("2. 📝 Define Expense Types (Master List)")
col1, col2 = st.columns(2)
with col1:
    new_expense_name = st.text_input("Expense Name")
with col2:
    new_expense_amount = st.number_input("Default Amount", min_value=0, step=100)

if st.button("➕ Add to Master List"):
    data["expense_master"].append({
        "name": new_expense_name,
        "amount": new_expense_amount
    })
    save_data(data)
    st.success(f"Added '{new_expense_name}' (₹{new_expense_amount}) to master list")

st.divider()

# --- Record Expense ---
st.header("3. 💸 Make an Expense (Select from Master List)")
if data["expense_master"]:
    options = [f"{item['name']} - ₹{item['amount']}" for item in data["expense_master"]]
    selection = st.selectbox("Select Expense", options)
    selected = data["expense_master"][options.index(selection)]

    exp_date = st.date_input("Expense Date", value=date.today())

    if st.button("✅ Mark as Paid"):
        if data["salary"] >= selected["amount"]:
            data["expenses"].append({
                "name": selected["name"],
                "amount": selected["amount"],
                "paid": True,
                "date": str(exp_date)
            })
            data["salary"] -= selected["amount"]
            save_data(data)
            st.success(f"Paid '{selected['name']}' of ₹{selected['amount']} on {exp_date}")
        else:
            st.error("Not enough balance.")
else:
    st.info("Add items to Master List first.")

st.divider()

# --- Summary ---
st.header("📊 Dashboard Summary")

paid = [e for e in data["expenses"] if e["paid"]]
unpaid = [e for e in data["expenses"] if not e["paid"]]

st.metric("💰 Current Balance", f"₹{data['salary']}")
st.metric("✅ Total Paid", f"{len(paid)}")
st.metric("🕒 Unpaid", f"{len(unpaid)}")

if st.checkbox("📋 Show Expense History"):
    st.subheader("✅ Paid Expenses")
    st.table(paid)
