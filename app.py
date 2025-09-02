import streamlit as st
import pandas as pd
import utils

# Shortcuts
save_candidate_info = utils.save_candidate_info
generate_single_question = utils.generate_single_question
update_candidate_rating = utils.update_candidate_rating
delete_candidate = utils.delete_candidate
CANDIDATE_FILE = utils.CANDIDATE_FILE

st.set_page_config(page_title="HiringSaarthi", layout="wide")
st.title("🤖 HiringSaarthi – Your AI Hiring Assistant")

# Sidebar navigation
page = st.sidebar.radio("📂 Navigation", ["Candidate Chat", "Recruiter Dashboard"])

# ---------------------------
# 1️⃣ Candidate Chat Section
# ---------------------------
if page == "Candidate Chat":
    st.header("📝 Candidate Interview")

    if "step" not in st.session_state:
        st.session_state["step"] = 0
        st.session_state["candidate_info"] = {}
        st.chat_message("assistant").write("Welcome! What’s your full name?")

    # Define questions in order (basic info)
    questions_flow = [
        ("Name", "What’s your full name?"),
        ("Email", "Great! Please provide your email address."),
        ("Phone", "Got it. What’s your phone number?"),
        ("Experience", "How many years of experience do you have?"),
        ("Position", "Which position(s) are you applying for?"),
        ("Location", "Where are you currently located?"),
        ("TechStack", "List your tech stack (e.g., Python, Django, MySQL).")
    ]

    user_input = st.chat_input("Type here...")

    if user_input:
        # Exit command
        if user_input.lower() in ["exit", "quit", "bye"]:
            st.chat_message("assistant").write("Thank you! 🙏 We’ll reach out with next steps.")
            st.stop()

        step = st.session_state["step"]

        # Handle intermediate candidate info
        if step < len(questions_flow) - 1:
            key, question = questions_flow[step]
            st.session_state["candidate_info"][key] = user_input
            st.session_state["step"] += 1
            _, next_question = questions_flow[st.session_state["step"]]
            st.chat_message("assistant").write(next_question)

        # Handle last candidate info (TechStack → start technical Qs)
        elif step == len(questions_flow) - 1:
            st.session_state["candidate_info"]["TechStack"] = user_input
            save_candidate_info(st.session_state["candidate_info"])

            st.chat_message("assistant").write("✅ Thanks! Let’s start your technical interview...")

            if "qas" not in st.session_state:
                st.session_state["qas"] = []

            st.session_state["current_question"] = generate_single_question(
                st.session_state["candidate_info"]["TechStack"],
                st.session_state["qas"]
            )
            st.chat_message("assistant").write(st.session_state["current_question"])
            st.session_state["step"] += 1

        # Technical Q&A loop
        else:
            if "current_question" in st.session_state:
                st.session_state["qas"].append((st.session_state["current_question"], user_input))
                next_q = generate_single_question(
                    st.session_state["candidate_info"]["TechStack"],
                    st.session_state["qas"]
                )
                st.session_state["current_question"] = next_q
                st.chat_message("assistant").write(next_q)

# ---------------------------
# 2️⃣ Recruiter Dashboard Section
# ---------------------------
elif page == "Recruiter Dashboard":
    st.header("📊 Recruiter Dashboard")

    try:
        df = pd.read_csv(CANDIDATE_FILE)

        if df.empty:
            st.info("No candidate data available yet. Conduct an interview first.")
        else:
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                position_filter = st.selectbox("Filter by Position", ["All"] + sorted(df["Position"].dropna().unique().tolist()))
            with col2:
                exp_filter = st.selectbox("Filter by Experience (years)", ["All"] + sorted(df["Experience"].dropna().unique().tolist()))
            with col3:
                tech_search = st.text_input("🔍 Search Tech Stack (e.g., Python, React)").strip()
            with col4:
                rating_filter = st.selectbox("Filter by Rating", ["All", "1", "2", "3", "4", "5"])

            filtered_df = df.copy()
            if position_filter != "All":
                filtered_df = filtered_df[filtered_df["Position"] == position_filter]
            if exp_filter != "All":
                filtered_df = filtered_df[filtered_df["Experience"] == exp_filter]
            if tech_search:
                filtered_df = filtered_df[filtered_df["TechStack"].str.contains(tech_search, case=False, na=False)]
            if rating_filter != "All":
                filtered_df = filtered_df[filtered_df["Rating"].astype(str) == rating_filter]

            st.subheader("📋 Candidate Profiles")
            for idx, row in filtered_df.iterrows():
                with st.expander(f"👤 {row['Name']} — {row['Position']} ({row['Experience']} yrs exp)"):
                    st.write(f"**📧 Email:** {row['Email']}")
                    st.write(f"**📞 Phone:** {row['Phone']}")
                    st.write(f"**📍 Location:** {row['Location']}")
                    st.write(f"**💻 Tech Stack:** {row['TechStack']}")
                    st.write(f"**⭐ Current Rating:** {row['Rating'] if row['Rating'] else 'Not Rated'}")

                    current_rating = int(row["Rating"]) if str(row["Rating"]).isdigit() else 0
                    rating = st.radio(
                        f"⭐ Rate {row['Name']}",
                        options=[1, 2, 3, 4, 5],
                        index=current_rating - 1 if current_rating else 0,
                        horizontal=True,
                        key=f"rating_{idx}"
                    )

                    colA, colB = st.columns(2)
                    with colA:
                        if st.button(f"💾 Save Rating for {row['Name']}", key=f"btn_{idx}"):
                            update_candidate_rating(row["Email"], rating)
                            st.success(f"✅ Rating {rating} saved for {row['Name']}")
                            st.rerun()
                    with colB:
                        if f"confirm_delete_{idx}" not in st.session_state:
                            st.session_state[f"confirm_delete_{idx}"] = False

                        if not st.session_state[f"confirm_delete_{idx}"]:
                            if st.button(f"🗑️ Delete {row['Name']}", key=f"del_{idx}"):
                                st.session_state[f"confirm_delete_{idx}"] = True
                                st.rerun()
                        else:
                            st.warning(f"⚠️ Are you sure you want to delete {row['Name']}?")
                            colC, colD = st.columns(2)
                            with colC:
                                if st.button(f"✅ Yes, delete {row['Name']}", key=f"yes_{idx}"):
                                    delete_candidate(row["Email"])
                                    st.success(f"❌ Candidate {row['Name']} permanently deleted")
                                    st.session_state[f"confirm_delete_{idx}"] = False
                                    st.rerun()
                            with colD:
                                if st.button("❌ Cancel", key=f"cancel_{idx}"):
                                    st.session_state[f"confirm_delete_{idx}"] = False
                                    st.info("Deletion cancelled")
                                    st.rerun()

            st.subheader("⬇️ Export Data")
            csv = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button("📥 Download CSV", csv, "filtered_candidates.csv", "text/csv")

    except FileNotFoundError:
        st.warning("⚠️ No candidate file found yet. Conduct an interview first.")
