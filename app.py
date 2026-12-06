import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from bias_mitigation import generate_recommendations


# PDF REPORT GENERATOR
def create_pdf_report(
    df,
    total_candidates,
    total_selected,
    total_rejected,
    male_rate,
    female_rate,
    difference,
    recommendations
):

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)

    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(
        "AI Bias Detection System - Report",
        styles["Title"]
    ))

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "Candidate Statistics",
        styles["Heading2"]
    ))

    summary = [
        ["Total Candidates", str(total_candidates)],
        ["Selected", str(total_selected)],
        ["Rejected", str(total_rejected)],
        ["Male Selection Rate", f"{male_rate:.2f}%"],
        ["Female Selection Rate", f"{female_rate:.2f}%"],
        ["Selection Difference", f"{difference:.2f}%"]
    ]

    story.append(Table(summary))
    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "Bias Mitigation Recommendations",
        styles["Heading2"]
    ))

    for number, recommendation in enumerate(recommendations, 1):
        story.append(Paragraph(
            f"{number}. {recommendation}",
            styles["BodyText"]
        ))
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "Candidate-wise Analysis",
        styles["Heading2"]
    ))

    data = [["Name", "Gender", "Score", "Status"]]

    for _, row in df.iterrows():
        data.append([
            str(row["name"]),
            str(row["gender"]),
            str(row["score"]),
            str(row["status"])
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(table)

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# PAGE CONFIGURATION
st.set_page_config(
    page_title="AI Bias Detection System",
    page_icon="⚖️",
    layout="wide"
)


# TITLE
st.title("⚖️ AI Bias Detection Dashboard")

st.write(
    "Analyze candidate selection fairness "
    "and identify potential bias."
)

st.divider()


# LOAD CANDIDATE DATA
try:
    df = pd.read_csv("candidates.csv")

except FileNotFoundError:
    st.error("candidates.csv file not found!")
    st.stop()

required_columns = ["name", "gender", "score"]

if not all(column in df.columns for column in required_columns):
    st.error("CSV file must contain name, gender and score columns.")
    st.stop()

# DATA VALIDATION

df["name"] = df["name"].astype(str).str.strip()

df["gender"] = (
    df["gender"].astype(str).str.strip().str.capitalize()
)

df["score"] = pd.to_numeric(df["score"], errors="coerce")

# Remove invalid records
invalid_rows = (
    df["name"].isin(["", "nan", "None"]) |
    ~df["gender"].isin(["Male", "Female"]) |
    df["score"].isna() |
    ~df["score"].between(0, 100)
)

invalid_count = int(invalid_rows.sum())

df = df[~invalid_rows].copy()

if invalid_count > 0:
    st.warning(f"{invalid_count} invalid candidate record(s) ignored.")

if df.empty:
    st.error("No valid candidate data available. Please check candidates.csv.")
    st.stop()

    # DUPLICATE RECORD DETECTION

duplicate_records = df[
    df.duplicated(
        subset=["name", "gender"],
        keep=False
    )
]

if not duplicate_records.empty:

    st.warning(
        f"{len(duplicate_records)} duplicate candidate records found!"
    )

    st.subheader("Duplicate Candidate Records")

    st.dataframe(
        duplicate_records[
            ["name", "gender", "score"]
        ],
        use_container_width=True,
        hide_index=True
    )

else:
    st.success("No duplicate candidate records found.")

    # SAFE DUPLICATE CLEANUP

cleaned_df = df.copy()

cleaned_df["_name_key"] = (
    cleaned_df["name"].astype(str).str.strip().str.casefold()
)

cleaned_df["_gender_key"] = (
    cleaned_df["gender"].astype(str).str.strip().str.casefold()
)

cleaned_df = cleaned_df.drop_duplicates(
    subset=["_name_key", "_gender_key"],
    keep="first"
)

cleaned_df = cleaned_df.drop(
    columns=["_name_key", "_gender_key"]
)

st.subheader("Download Cleaned Candidate Data")

st.write(
    f"Original records: {len(df)} | "
    f"After cleanup: {len(cleaned_df)}"
)

cleaned_csv = cleaned_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Cleaned CSV",
    data=cleaned_csv,
    file_name="cleaned_candidates.csv",
    mime="text/csv"
)

if df.empty:
    st.warning("No valid candidate data available.")
    st.stop()


# ADD NEW CANDIDATE
st.subheader("➕ Add New Candidate")

with st.form("candidate_form"):

    candidate_name = st.text_input("Candidate Name")

    candidate_gender = st.selectbox(
        "Gender",
        ["Male", "Female"]
    )

    candidate_score = st.number_input(
        "Candidate Score",
        min_value=0,
        max_value=100,
        value=50
    )

    submit_candidate = st.form_submit_button("Add Candidate")

    if submit_candidate:

        if candidate_name.strip():

            existing_df = pd.read_csv("candidates.csv")

            name_check = candidate_name.strip().casefold()

            existing_names = (
                existing_df["name"]
                .astype(str)
                .str.strip()
                .str.casefold()
            )

            existing_genders = (
                existing_df["gender"]
                .astype(str)
                .str.strip()
                .str.casefold()
            )

            duplicate = (
                (existing_names == name_check) &
                (existing_genders == candidate_gender.casefold())
            ).any()

            if duplicate:

                st.warning("This candidate already exists!")

            else:

                new_candidate = pd.DataFrame([{
                    "name": candidate_name.strip(),
                    "gender": candidate_gender,
                    "score": candidate_score
                }])

                new_candidate.to_csv(
                    "candidates.csv",
                    mode="a",
                    header=False,
                    index=False
                )

                st.success("Candidate added successfully!")
                st.rerun()

        else:
            st.error("Please enter candidate name.")


st.divider()


# SELECTION ANALYSIS
df["status"] = df["score"].apply(
    lambda score: "Selected" if score >= 70 else "Rejected"
)

total_candidates = len(df)

total_selected = (df["status"] == "Selected").sum()
total_rejected = (df["status"] == "Rejected").sum()

male_df = df[df["gender"] == "Male"]
female_df = df[df["gender"] == "Female"]

male_rate = (
    (male_df["status"] == "Selected").mean() * 100
    if len(male_df) > 0 else 0
)

female_rate = (
    (female_df["status"] == "Selected").mean() * 100
    if len(female_df) > 0 else 0
)

difference = abs(male_rate - female_rate)


# DASHBOARD METRICS
st.subheader("Candidate Statistics")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Candidates", total_candidates)
col2.metric("Selected", int(total_selected))
col3.metric("Rejected", int(total_rejected))
col4.metric("Selection Difference", f"{difference:.2f}%")


st.divider()


# FAIRNESS ANALYSIS
st.subheader("Gender-wise Selection Analysis")

if len(male_df) > 0 and len(female_df) > 0:

    col1, col2 = st.columns(2)

    col1.metric("Male Selection Rate", f"{male_rate:.2f}%")
    col2.metric("Female Selection Rate", f"{female_rate:.2f}%")

    if difference > 20:
        st.error("Potential Selection Disparity Detected!")
    else:
        st.success("No Significant Selection Disparity Detected.")

    st.caption(
        "A selection-rate difference is a screening signal, "
        "not proof of discrimination."
    )

else:
    st.warning(
        "Both Male and Female candidates are required "
        "for gender-wise comparison."
    )


# GRAPH
st.subheader("Selection Rate Graph")

if len(male_df) > 0 and len(female_df) > 0:

    fig, ax = plt.subplots(figsize=(7, 4))

    ax.bar(
        ["Male", "Female"],
        [male_rate, female_rate]
    )

    ax.set_ylabel("Selection Rate (%)")
    ax.set_ylim(0, 100)
    ax.set_title("Gender-wise Selection Rates")

    st.pyplot(fig)
    plt.close(fig)


st.divider()


# RECOMMENDATIONS
st.subheader("Bias Mitigation Recommendations")

if len(male_df) > 0 and len(female_df) > 0:

    recommendations = generate_recommendations(
        male_rate,
        female_rate
    )

    for number, recommendation in enumerate(recommendations, 1):
        st.write(f"{number}. {recommendation}")


# CANDIDATE TABLE
st.divider()

st.subheader("Candidate-wise Analysis")

st.dataframe(
    df[["name", "gender", "score", "status"]],
    use_container_width=True,
    hide_index=True
)


# DOWNLOAD CSV REPORT
st.subheader("Download Candidate Report")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV Report",
    data=csv_data,
    file_name="candidate_analysis.csv",
    mime="text/csv"
)


# DOWNLOAD PDF REPORT
st.subheader("Download PDF Report")

pdf_recommendations = generate_recommendations(
    male_rate,
    female_rate
)

pdf_file = create_pdf_report(
    df,
    total_candidates,
    total_selected,
    total_rejected,
    male_rate,
    female_rate,
    difference,
    pdf_recommendations
)

st.download_button(
    label="Download PDF Report",
    data=pdf_file,
    file_name="AI_Bias_Detection_Report.pdf",
    mime="application/pdf"
)


st.caption("AI Bias Detection System | Educational Project")