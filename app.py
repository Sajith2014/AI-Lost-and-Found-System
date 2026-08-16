import streamlit as st
from database import (
    add_user, login_user, add_lost_item, add_found_item,
    get_all_lost_items, get_lost_item_by_id, get_all_found_items, get_all_users,
    reset_password, add_lost_item_with_user, get_notifications_for_user,
    add_found_item_with_user, get_user_by_id
)
from matching import match_lost_item, check_for_notification

st.set_page_config(page_title="Lost & Found AI", page_icon="◈", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700&family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@500;600&display=swap');

:root {
  --ink: #1B2A4A;
  --ink-2: #24325C;
  --beacon: #E8A33D;
  --match: #2F855A;
  --bg: #F7F8FB;
  --surface: #FFFFFF;
  --muted: #5B6178;
  --border: #E3E8F5;
}

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background-color: var(--bg); }

.hero {
  background: linear-gradient(135deg, var(--ink) 0%, var(--ink-2) 100%);
  padding: 2.2rem 2.4rem;
  border-radius: 14px;
  margin-bottom: 1.8rem;
  position: relative;
  overflow: hidden;
}
.hero h1 {
  font-family: 'Fraunces', serif;
  font-weight: 700;
  font-size: 2.1rem;
  color: white;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 14px;
}
.hero p {
  font-family: 'Inter', sans-serif;
  color: #C7D3F0;
  margin: 8px 0 0 34px;
  font-size: 0.95rem;
}
.beacon-dot {
  width: 14px; height: 14px;
  border-radius: 50%;
  background: var(--beacon);
  display: inline-block;
  position: relative;
  flex-shrink: 0;
}
.beacon-dot::after {
  content: '';
  position: absolute;
  top: -6px; left: -6px;
  width: 26px; height: 26px;
  border-radius: 50%;
  border: 2px solid var(--beacon);
  animation: beacon-pulse 2s ease-out infinite;
}
@keyframes beacon-pulse {
  0% { transform: scale(0.6); opacity: 0.8; }
  100% { transform: scale(1.9); opacity: 0; }
}

.score-ring {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  background: var(--ink);
  color: white;
  padding: 7px 18px 7px 12px;
  border-radius: 30px;
  font-family: 'IBM Plex Mono', monospace;
  font-weight: 600;
  font-size: 1rem;
  margin-bottom: 0.8rem;
}
.score-ring .dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--beacon);
  position: relative;
}
.score-ring .dot::after {
  content: '';
  position: absolute; top: -4px; left: -4px;
  width: 16px; height: 16px; border-radius: 50%;
  border: 1.5px solid var(--beacon);
  animation: beacon-pulse 1.6s ease-out infinite;
}

.match-label {
  font-family: 'IBM Plex Mono', monospace;
  font-size: 0.72rem;
  letter-spacing: 1.5px;
  color: var(--muted);
  text-transform: uppercase;
  margin-bottom: 4px;
}
.match-arrow {
  text-align: center;
  color: var(--beacon);
  font-size: 1.6rem;
  margin-top: 55px;
}
.item-title {
  font-family: 'Fraunces', serif;
  font-weight: 600;
  font-size: 1.25rem;
  color: var(--ink);
  margin: 0.3rem 0 0.2rem 0;
}
.item-meta {
  color: var(--muted);
  font-size: 0.9rem;
}
.reason-line {
  font-size: 0.88rem;
  color: var(--ink);
  margin: 3px 0;
}

section[data-testid="stSidebar"] {
  background-color: var(--ink);
}
section[data-testid="stSidebar"] * { color: #E3E8F5 !important; }
section[data-testid="stSidebar"] .stRadio label { font-family: 'Inter', sans-serif; }

div.stButton > button[kind="primary"] {
  background-color: var(--beacon);
  color: var(--ink);
  border: none;
  font-weight: 600;
  border-radius: 8px;
}
div.stButton > button[kind="primary"]:hover {
  background-color: #D6942F;
  color: var(--ink);
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
    <div class="hero">
        <h1><span class="beacon-dot"></span>Lost &amp; Found</h1>
        <p>Explainable Hybrid AI Matching — Hindustan Institute of Technology &amp; Science</p>
    </div>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

ADMIN_PASSWORD = "hits2026admin"

if not st.session_state.logged_in and not st.session_state.admin_logged_in:
    with st.sidebar:
        st.markdown("### Get started")
        choice = st.radio("Select Option", ["Login", "Register", "Forgot Password", "Admin Dashboard"], label_visibility="collapsed")

    if choice == "Register":
        st.subheader("Create Account")
        name = st.text_input("Enter Name")
        college_email = st.text_input("Enter College Email")
        roll_number = st.text_input("Enter Roll Number")
        password = st.text_input("Enter Password", type="password")
        if st.button("Register", type="primary"):
            add_user(name, college_email, roll_number, password)
            st.success("User registered successfully!")

    elif choice == "Login":
        st.subheader("Login")
        college_email = st.text_input("Enter College Email")
        roll_number = st.text_input("Enter Roll Number")
        password = st.text_input("Enter Password", type="password")
        if st.button("Login", type="primary"):
            user = login_user(college_email, roll_number, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Invalid college email, roll number, or password")

    elif choice == "Forgot Password":
        st.subheader("Reset Your Password")
        st.write("Enter your registered college email and roll number to verify your identity.")
        college_email = st.text_input("College Email")
        roll_number = st.text_input("Roll Number")
        new_password = st.text_input("New Password", type="password")
        confirm_password = st.text_input("Confirm New Password", type="password")
        if st.button("Reset Password", type="primary"):
            if not new_password or not confirm_password:
                st.error("Please fill in both password fields.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                success = reset_password(college_email, roll_number, new_password)
                if success:
                    st.success("Password reset successfully! You can now log in.")
                else:
                    st.error("No account found with that college email and roll number.")

    elif choice == "Admin Dashboard":
        st.subheader("Admin Login")
        admin_pass = st.text_input("Enter Admin Password", type="password")
        if st.button("Login as Admin", type="primary"):
            if admin_pass == ADMIN_PASSWORD:
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("Incorrect admin password.")

elif st.session_state.admin_logged_in:
    with st.sidebar:
        st.markdown("### Admin")
        if st.button("Logout"):
            st.session_state.admin_logged_in = False
            st.rerun()

    st.subheader("Admin Dashboard")
    users = get_all_users()
    lost_items = get_all_lost_items()
    found_items = get_all_found_items()

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Users", len(users))
    c2.metric("Lost Reports", len(lost_items))
    c3.metric("Found Reports", len(found_items))

    st.divider()
    st.write("### Registered Users")
    st.dataframe([{"ID": u[0], "Name": u[1], "Email": u[2], "Roll No": u[3]} for u in users], use_container_width=True)
    st.write("### Lost Item Reports")
    st.dataframe([{"ID": i[0], "Item": i[1], "Description": i[2], "Location": i[3], "Image": i[4]} for i in lost_items], use_container_width=True)
    st.write("### Found Item Reports")
    st.dataframe([{"ID": i[0], "Item": i[1], "Description": i[2], "Location": i[3], "Image": i[4]} for i in found_items], use_container_width=True)

else:
    user = st.session_state.user
    notifications = get_notifications_for_user(user[0])
    unread_count = sum(1 for n in notifications if n[2] == 0)
    notif_label = f"Notifications ({unread_count})" if unread_count > 0 else "Notifications"

    with st.sidebar:
        st.markdown(f"### {user[1]}")
        st.caption("Signed in")
        option = st.radio(
            "Navigate",
            ["Report Lost Item", "Report Found Item", "Find Matches", notif_label, "View My Reports"],
            label_visibility="collapsed"
        )
        st.divider()
        if st.button("Logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.rerun()

    if option == "Report Lost Item":
        st.subheader("Report Lost Item")
        item_name = st.text_input("Enter Item Name")
        description = st.text_area("Enter Description")
        location = st.text_input("Enter Lost Location")
        image = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
        if st.button("Submit Lost Item", type="primary"):
            if image is not None:
                image_path = "uploads/" + image.name
                with open(image_path, "wb") as f:
                    f.write(image.getbuffer())
                add_lost_item_with_user(user[0], item_name, description, location, image_path)
                st.success("Lost item reported successfully!")
            else:
                st.error("Please upload an image.")

    elif option == "Report Found Item":
        st.subheader("Report Found Item")
        item_name = st.text_input("Enter Found Item Name")
        description = st.text_area("Enter Description")
        location = st.text_input("Enter Found Location")
        image = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
        if st.button("Submit Found Item", type="primary"):
            if image is not None:
                image_path = "uploads/" + image.name
                with open(image_path, "wb") as f:
                    f.write(image.getbuffer())
                new_found_id = add_found_item_with_user(user[0], item_name, description, location, image_path)
                st.success("Found item reported successfully!")
                with st.spinner("Checking if this matches anyone's lost item..."):
                    check_for_notification(new_found_id, item_name, description, image_path, found_by_user_id=user[0])
            else:
                st.error("Please upload an image.")

    elif option == "Find Matches":
        st.subheader("Find Matches for Your Lost Item")
        lost_items = get_all_lost_items()
        if not lost_items:
            st.info("No lost items reported yet.")
        else:
            item_labels = [f"#{item[0]} - {item[1]}" for item in lost_items]
            selected = st.selectbox("Select your lost item report", item_labels)
            selected_id = int(selected.split(" - ")[0].replace("#", ""))
            lost_item = get_lost_item_by_id(selected_id)
            lost_image_path = lost_item[4] if lost_item else None

            if st.button("Run Matching", type="primary"):
                with st.spinner("Comparing image and description against all found items..."):
                    matches = match_lost_item(selected_id)
                if not matches:
                    st.warning("No found items to compare against yet.")
                else:
                    st.write(f"Found **{len(matches)}** candidate match(es), ranked by confidence:")
                    for m in matches:
                        with st.container(border=True):
                            st.markdown(
                                f"<div class='score-ring'><span class='dot'></span>{m['hybrid_score']*100:.1f}% match</div>",
                                unsafe_allow_html=True
                            )
                            col_lost, col_arrow, col_found = st.columns([2, 0.5, 2])
                            with col_lost:
                                st.markdown("<div class='match-label'>Your Lost Item</div>", unsafe_allow_html=True)
                                if lost_image_path:
                                    st.image(lost_image_path, width=180)
                                else:
                                    st.write("No image")
                            with col_arrow:
                                st.markdown("<div class='match-arrow'>&#8594;</div>", unsafe_allow_html=True)
                            with col_found:
                                st.markdown("<div class='match-label'>Found Item Candidate</div>", unsafe_allow_html=True)
                                st.image(m['image_path'], width=180)

                            st.markdown(f"<div class='item-title'>{m['found_name']}</div>", unsafe_allow_html=True)
                            st.markdown(f"<div class='item-meta'>&#128205; {m['found_loc']} &nbsp;&middot;&nbsp; {m['found_desc']}</div>", unsafe_allow_html=True)
                            for reason in m['explanation']:
                                st.markdown(f"<div class='reason-line'>&#10003; {reason}</div>", unsafe_allow_html=True)

    elif option == notif_label:
        st.subheader("Notifications")
        if not notifications:
            st.info("No notifications yet.")
        else:
            for note_id, message, is_read, related_user_id in notifications:
                with st.container(border=True):
                    if is_read == 0:
                        st.warning(message)
                    else:
                        st.write(message)
                    if related_user_id:
                        with st.expander("View who found your item"):
                            finder = get_user_by_id(related_user_id)
                            if finder:
                                st.write(f"**Name:** {finder[1]}")
                                st.write(f"**Email:** {finder[2]}")
                                st.write(f"**Roll No:** {finder[3]}")
                            else:
                                st.write("Finder details not available.")

    elif option == "View My Reports":
        st.info("Coming soon — this section is planned for a future update.")