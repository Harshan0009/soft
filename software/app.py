import streamlit as st
import pandas as pd
from datetime import date
import os

st.set_page_config(page_title="Payment Reminder Pro", layout="wide")

FILE_NAME = "data.xlsx"

# ---------------- LOAD / SAVE ----------------
def load_data():
    if os.path.exists(FILE_NAME):
        return pd.read_excel(FILE_NAME)
    else:
        return pd.DataFrame(columns=["Name","Phone","Total","Paid","Due","Due Date","Status"])

def save_data(df):
    df.to_excel(FILE_NAME, index=False)

df = load_data()

# ---------------- STATUS FUNCTION ----------------
def get_status(due, due_date):
    today = date.today()
    if due <= 0:
        return "Paid"
    elif pd.to_datetime(due_date).date() < today:
        return "Overdue"
    else:
        return "Pending"

# ---------------- TITLE ----------------
st.title("💰 Payment Reminder PRO")

# ---------------- ADD CUSTOMER ----------------
st.header("➕ Add Customer")

col1, col2, col3 = st.columns(3)

with col1:
    name = st.text_input("Customer Name")
    phone = st.text_input("Phone Number")

with col2:
    total = st.number_input("Total Amount", min_value=0.0)
    paid = st.number_input("Paid Amount", min_value=0.0)

with col3:
    due_date = st.date_input("Due Date")

if st.button("Add Customer"):
    due = total - paid
    status = get_status(due, due_date)

    new_row = pd.DataFrame([[name, phone, total, paid, due, due_date, status]],
                           columns=df.columns)

    df = pd.concat([df, new_row], ignore_index=True)
    save_data(df)
    st.success("Customer Added!")

# ---------------- DASHBOARD ----------------
st.header("📊 Dashboard")

if not df.empty:
    total_due = df["Due"].sum()
    total_paid = df["Paid"].sum()
    overdue = df[df["Status"]=="Overdue"]["Due"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Due", f"₹{total_due:,.0f}")
    c2.metric("Total Paid", f"₹{total_paid:,.0f}")
    c3.metric("Overdue", f"₹{overdue:,.0f}")

# ---------------- FILTER ----------------
st.header("🔍 Filter")

status_filter = st.selectbox("Select Status", ["All","Paid","Pending","Overdue"])

filtered_df = df.copy()
if status_filter != "All":
    filtered_df = df[df["Status"] == status_filter]

# ---------------- TABLE ----------------
st.header("📋 Records")

def highlight(row):
    if row["Status"] == "Overdue":
        return ["background-color:#ffcccc"]*len(row)
    elif row["Status"] == "Pending":
        return ["background-color:#fff3cd"]*len(row)
    elif row["Status"] == "Paid":
        return ["background-color:#ccffcc"]*len(row)
    return [""]*len(row)

st.dataframe(filtered_df.style.apply(highlight, axis=1), use_container_width=True)

# ---------------- EDIT ----------------
st.header("✏️ Edit Record")

if not df.empty:
    index = st.number_input("Row Index", 0, len(df)-1)

    if st.button("Load Record"):
        row = df.loc[index]

        new_name = st.text_input("Edit Name", row["Name"])
        new_paid = st.number_input("Edit Paid", value=row["Paid"])

        if st.button("Update"):
            df.at[index,"Name"] = new_name
            df.at[index,"Paid"] = new_paid
            df.at[index,"Due"] = df.at[index,"Total"] - new_paid
            df.at[index,"Status"] = get_status(df.at[index,"Due"], df.at[index,"Due Date"])
            save_data(df)
            st.success("Updated!")

# ---------------- DELETE ----------------
st.header("❌ Delete")

if not df.empty:
    del_index = st.number_input("Delete Index", 0, len(df)-1)

    if st.button("Delete Record"):
        df = df.drop(del_index).reset_index(drop=True)
        save_data(df)
        st.success("Deleted!")

# ---------------- CHART ----------------
st.header("📊 Chart")

if not df.empty:
    chart_data = df["Status"].value_counts()
    st.bar_chart(chart_data)

# ---------------- DOWNLOAD ----------------
st.header("⬇️ Download")

st.download_button("Download Excel", df.to_excel(index=False), "data.xlsx")

# ---------------- REMINDER SYSTEM ----------------
st.header("🔔 Reminder System")

today = date.today()

if st.button("Check Due Reminders"):
    due_today = df[pd.to_datetime(df["Due Date"]).dt.date == today]
    overdue = df[df["Status"]=="Overdue"]

    st.subheader("Due Today")
    st.write(due_today)

    st.subheader("Overdue")
    st.write(overdue)

    st.info("👉 Next Step: Connect WhatsApp API to send messages automatically")