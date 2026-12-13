
import streamlit as st
import random
import hashlib
from supabase import create_client

# CONNECT TO OUR DATABASE
db = create_client(
    st.secrets["supabase"]["url"],
    st.secrets["supabase"]["key"]
)

# FAMILY MEMBERS
members = st.secrets["app"]["members"]
names = [person["name"] for person in members]

# HASH THE PIN
def hash_pin(pin):
    return hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode(),
        st.secrets["app"]["salt"].encode(),
        200000
    ).hex()


st.title("🎅 Family Secret Santa")
st.write("Enter your name and PIN to reveal your receiver!")

# ADMIN SECTION
with st.expander("Admin: Create the Secret Santa draw"):
    admin_pin = st.text_input("Admin PIN", type="password")

    if st.button("Create draw"):
        if admin_pin == st.secrets["app"]["admin_pin"]:

            old_draw = db.table("assignments").select("name").execute()

            if old_draw.data:
                st.warning("The draw has already been created!")

            else:
                receivers = names.copy()

                random.shuffle(receivers)

                while any(
                    names[i] == receivers[i]
                    for i in range(len(names))
                ):
                    random.shuffle(receivers)

                assignments = []

                for i in range(len(names)):
                    assignments.append({
                        "name": names[i],
                        "receiver": receivers[i],
                        "pin_hash": hash_pin(members[i]["pin"])
                    })

                db.table("assignments").insert(assignments).execute()

                st.success("Secret Santa draw created!")

        else:
            st.error("Wrong admin PIN!")


# FAMILY MEMBER SECTION
st.divider()

name = st.selectbox("Choose your name", names)

pin = st.text_input("Enter your personal PIN", type="password")

if st.button("Reveal my receiver"):

    result = (
        db.table("assignments")
        .select("receiver, pin_hash")
        .eq("name", name)
        .execute()
    )

    if not result.data:
        st.error("The Secret Santa draw hasn't been created yet!")

    elif hash_pin(pin) == result.data[0]["pin_hash"]:
        st.success("Your Secret Receiver is:")
        st.header("🎁 " + result.data[0]["receiver"])

    else:
        st.error("Incorrect PIN!")
