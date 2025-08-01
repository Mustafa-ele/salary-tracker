import streamlit as st
import json
import os
from datetime import date

DATA_FILE = "data.json"
LOAN_FILE = "loans.json"

# ------------------------ Load/Save Helpers ------------------------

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

def load_loans():
    if not os.path.exists(LOAN_FILE):
        with open(LOAN_FILE, "w") as f:
            json.dump([], f)
    with open(LOAN_FILE, "r") as f:
        return json.load(f)

def save_loans(loans):
    with open(LOAN_FILE, "w") as f:
        json.dump(loans, f, indent=2)

# ------------------------ Load Data ------------------------

data = load_data()
loans = load_loans()

st.title("💸 Salary & Expense Tracker with Loan Manager")

# ------------------------ 1. Add Salary ------------------------

st.header("1. ➕ Add Salary")
salary = st.number_input("Enter Salary Amount", min_value=0, step=100)
if st.button("Add Salary"):
    data["salary"] += salary
    save_data(data)
    st.success(f"₹{salary} added. New Balance: ₹{data['salary']}")

st.divider()

# ------------------------ 2. Expense Master ------------------------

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

# ------------------------ 3. Record Expense ------------------------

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

# ------------------------ 4. Loan Section ------------------------

st.header("4. 🏦 Loan Manager")

# --- Add Loan ---
with st.form("loan_add_form"):
    l1, l2 = st.columns(2)
    with l1:
        loan_name = st.text_input("Loan Name")
    with l2:
        loan_amount = st.number_input("Loan Amount", min_value=0, step=500)
    if st.form_submit_button("📌 Add Loan"):
        loans.append({"name": loan_name, "total": loan_amount, "paid": 0})
        save_loans(loans)
        st.success(f"Loan added: {loan_name} - ₹{loan_amount}")

# --- Pay Loan ---
if loans:
    st.subheader("💸 Pay Loan Installment")
    loan_display = [f"{l['name']} - ₹{l['total'] - l['paid']} left" for l in loans]
    selected_loan = st.selectbox("Select Loan", loan_display)
    selected_index = loan_display.index(selected_loan)
    pay_amt = st.number_input("Pay Amount", min_value=0, step=100)

    if st.button("✔️ Pay Loan"):
        if data["salary"] >= pay_amt:
            loans[selected_index]["paid"] += pay_amt
            data["salary"] -= pay_amt
            data["expenses"].append({
                "name": f"Loan Payment - {loans[selected_index]['name']}",
                "amount": pay_amt,
                "paid": True,
                "date": str(date.today())
            })
            save_loans(loans)
            save_data(data)
            st.success(f"Paid ₹{pay_amt} to {loans[selected_index]['name']}")
        else:
            st.error("Not enough salary to pay.")

# --- Loan Dashboard ---
st.subheader("📊 Loan Dashboard")
if loans:
    for l in loans:
        remaining = l['total'] - l['paid']
        st.markdown(f"**{l['name']}** | Borrowed: ₹{l['total']} | Paid: ₹{l['paid']} | 💸 Remaining: ₹{remaining}")
else:
    st.info("No active loans found.")

st.divider()

# ------------------------ 5. Dashboard Summary ------------------------

st.header("📊 Dashboard Summary")

paid = [e for e in data["expenses"] if e["paid"]]
unpaid = [e for e in data["expenses"] if not e["paid"]]

st.metric("💰 Current Balance", f"₹{data['salary']}")
st.metric("✅ Total Paid", f"{len(paid)}")
st.metric("🕒 Unpaid", f"{len(unpaid)}")

if st.checkbox("📋 Show Expense History"):
    st.subheader("✅ Paid Expenses")
    st.table(paid)
