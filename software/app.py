import streamlit as st
import pandas as pd
from datetime import date
import os

st.set_page_config(page_title="Dealer Payment System", layout="wide")

DEALER_FILE = "dealers.xlsx"
INVOICE_FILE = "invoices.xlsx"

# ---------------- LOAD/SAVE ----------------
def load_data(file, columns):
    if os.path.exists(file):
        return pd.read_excel(file)
    else:
        return pd.DataFrame(columns=columns)

def save_data(df, file):
    df.to_excel(file, index=False)

# Dealer & Invoice Data
dealers = load_data(DEALER_FILE, ["Dealer","Phone","Email","Address"])
invoices = load_data(INVOICE_FILE, [
    "Dealer","Phone","Bill No","Bill Date","Bill Amount",
    "Credit Amount","Balance","Due Date","Due Days","Status"
])

# ---------------- CALCULATIONS ----------------
def calculate(bill_amount, credit, due_date):
    today = date.today()
    balance = bill_amount - credit
    due_days = (today - pd.to_datetime(due_date).date()).days

    if balance <= 0:
        status = "Paid"
    elif due_days > 0:
        status = "Overdue"
    else:
        status = "Pending"

    return balance, due_days, status

# ---------------- SIDEBAR ----------------
menu = st.sidebar.selectbox("Menu", [
    "Dashboard",
    "Add Dealer",
    "Add Invoice",
    "View Dealers",
    "View Invoices",
    "Reminders"
])

# ---------------- DASHBOARD ----------------
if menu == "Dashboard":
    st.title("📊 Dashboard")

    if not invoices.empty:
        total_balance = invoices["Balance"].sum()
        overdue = invoices[invoices["Status"]=="Overdue"]["Balance"].sum()
        pending = invoices[invoices["Status"]=="Pending"]["Balance"].sum()

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Balance", f"₹{total_balance:,.0f}")
        c2.metric("Overdue", f"₹{overdue:,.0f}")
        c3.metric("Pending", f"₹{pending:,.0f}")

        st.bar_chart(invoices["Status"].value_counts())

# ---------------- ADD DEALER ----------------
elif menu == "Add Dealer":
    st.title("➕ Add Dealer")

    name = st.text_input("Dealer Name")
    phone = st.text_input("Phone")
    email = st.text_input("Email")
    address = st.text_area("Address")

    if st.button("Save Dealer"):
        new = pd.DataFrame([[name, phone, email, address]],
                           columns=dealers.columns)

        dealers = pd.concat([dealers, new], ignore_index=True)
        save_data(dealers, DEALER_FILE)

        st.success("Dealer Added!")

# ---------------- ADD INVOICE ----------------
elif menu == "Add Invoice":
    st.title("➕ Add Invoice")

    if dealers.empty:
        st.warning("Please add dealer first!")
    else:
        dealer_name = st.selectbox("Select Dealer", dealers["Dealer"])

        dealer_info = dealers[dealers["Dealer"] == dealer_name].iloc[0]

        col1, col2 = st.columns(2)

        with col1:
            bill_no = st.text_input("Bill No")
            bill_date = st.date_input("Bill Date")

        with col2:
            bill_amount = st.number_input("Bill Amount", min_value=0.0)
            credit = st.number_input("Credit Amount", min_value=0.0)
            due_date = st.date_input("Due Date")

        if st.button("Save Invoice"):
            balance, due_days, status = calculate(bill_amount, credit, due_date)

            new_invoice = pd.DataFrame([[
                dealer_name,
                dealer_info["Phone"],
                bill_no,
                bill_date,
                bill_amount,
                credit,
                balance,
                due_date,
                due_days,
                status
            ]], columns=invoices.columns)

            invoices = pd.concat([invoices, new_invoice], ignore_index=True)
            save_data(invoices, INVOICE_FILE)

            st.success("Invoice Added!")

# ---------------- VIEW DEALERS ----------------
elif menu == "View Dealers":
    st.title("📋 Dealer List")

    st.dataframe(dealers, use_container_width=True)

# ---------------- VIEW INVOICES ----------------
elif menu == "View Invoices":
    st.title("📋 Invoice List")

    def highlight(row):
        if row["Status"] == "Overdue":
            return ["background-color:#ffcccc"]*len(row)
        elif row["Status"] == "Pending":
            return ["background-color:#fff3cd"]*len(row)
        else:
            return ["background-color:#ccffcc"]*len(row)

    st.dataframe(invoices.style.apply(highlight, axis=1), use_container_width=True)

# ---------------- REMINDERS ----------------
elif menu == "Reminders":
    st.title("🔔 Send Reminders")

    pending = invoices[invoices["Balance"] > 0]

    if st.button("Generate Messages"):
        for i, row in pending.iterrows():
            msg = f"""
Hi {row['Dealer']},

Your pending amount is ₹{row['Balance']}
Bill No: {row['Bill No']}
Due Date: {row['Due Date']}

Kindly clear your payment.

Thank you.
"""
            st.write(f"📩 {row['Dealer']}")
            st.code(msg)

    st.info("Next step: WhatsApp API integration")
