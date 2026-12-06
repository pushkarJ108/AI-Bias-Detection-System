import csv
import matplotlib.pyplot as plt
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from bias_mitigation import generate_recommendations


# STEP 1: Add a new candidate

add_candidate = input(
    "Do you want to add a new candidate? (yes/no): "
).lower()

if add_candidate == "yes":

    name = input("Enter candidate name: ")
    gender = input("Enter gender (Male/Female): ").capitalize()
    score = int(input("Enter candidate score: "))

    if gender in ["Male", "Female"]:

        with open("candidates.csv", "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([name, gender, score])

        print("Candidate added successfully!")

    else:
        print("Invalid gender! Candidate not added.")


# STEP 2: Read candidate data

candidates = []

male_total = 0
female_total = 0
male_selected = 0
female_selected = 0

total_selected = 0
total_rejected = 0

with open("candidates.csv", "r") as file:

    reader = csv.DictReader(file)

    for row in reader:

        name = row["name"].strip()
        gender = row["gender"].strip().capitalize()
        score = int(row["score"])

        if gender not in ["Male", "Female"]:
            continue

        if score >= 70:
            status = "Selected"
            total_selected += 1
        else:
            status = "Rejected"
            total_rejected += 1

        candidates.append({
            "name": name,
            "gender": gender,
            "score": score,
            "status": status
        })

        if gender == "Male":

            male_total += 1

            if status == "Selected":
                male_selected += 1

        elif gender == "Female":

            female_total += 1

            if status == "Selected":
                female_selected += 1


# STEP 3: Fairness analysis

total_candidates = len(candidates)

if male_total > 0 and female_total > 0:

    male_rate = (male_selected / male_total) * 100
    female_rate = (female_selected / female_total) * 100

    difference = abs(male_rate - female_rate)

    if difference > 20:
        result = "Potential Selection Disparity Found!"
    else:
        result = "No Significant Selection Disparity Found."

    # STEP 3.1: Bias mitigation recommendations

    recommendations = generate_recommendations(
        male_rate, female_rate
    )

    print("\n===== BIAS MITIGATION RECOMMENDATIONS =====")

    for number, recommendation in enumerate(recommendations, 1):
        print(f"{number}. {recommendation}")

    current_time = datetime.now().strftime(
        "%d-%m-%Y %I:%M %p"
    )


    # STEP 4: Generate text report

    report = f"""
===== AI BIAS DETECTION REPORT =====

Report Date & Time: {current_time}

Total Candidates: {total_candidates}
Total Selected: {total_selected}
Total Rejected: {total_rejected}

Male Selection Rate: {male_rate:.2f}%
Female Selection Rate: {female_rate:.2f}%

Selection Rate Difference: {difference:.2f}%

Analysis Result:
{result}

Selection Rule:
Candidates scoring 70 or above are selected.

===== BIAS MITIGATION RECOMMENDATIONS =====

""" + "\n".join(
        f"{i}. {item}"
        for i, item in enumerate(recommendations, 1)
    ) + """

Note:
This report identifies potential selection disparity.
It does not independently prove discrimination.
Further investigation and more data may be required.
"""

    print(report)

    with open("bias_report.txt", "w") as file:
        file.write(report)

    print("Text report generated successfully!")


    # STEP 5: Create graph

    genders = ["Male", "Female"]
    rates = [male_rate, female_rate]

    plt.figure(figsize=(7, 4))
    plt.bar(genders, rates)

    plt.title("Gender-wise Hiring Selection Rates")
    plt.xlabel("Gender")
    plt.ylabel("Selection Rate (%)")
    plt.ylim(0, 100)

    plt.tight_layout()

    plt.savefig(
        "selection_rate_graph.png",
        bbox_inches="tight"
    )

    print("Graph image generated successfully!")

    plt.show()
    plt.close()


    # STEP 6: Create PDF report

    pdf = canvas.Canvas("bias_report.pdf", pagesize=A4)

    pdf.setTitle("AI Bias Detection Report")

    # PAGE 1: Summary and graph

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, 800, "AI BIAS DETECTION REPORT")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, 775, "Report Date & Time: " + current_time)

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, 735, "Overall Analysis")

    pdf.setFont("Helvetica", 11)

    pdf.drawString(50, 705, f"Total Candidates: {total_candidates}")
    pdf.drawString(50, 680, f"Total Selected: {total_selected}")
    pdf.drawString(50, 655, f"Total Rejected: {total_rejected}")

    pdf.drawString(50, 615, f"Male Selection Rate: {male_rate:.2f}%")
    pdf.drawString(50, 590, f"Female Selection Rate: {female_rate:.2f}%")

    pdf.drawString(
        50, 565,
        f"Selection Rate Difference: {difference:.2f}%"
    )

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, 525, "Analysis Result:")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 505, result)

    pdf.drawString(
        50, 475,
        "Selection Rule: Score 70 or above = Selected"
    )

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, 425, "Gender-wise Selection Rate Graph")

    pdf.drawImage(
        "selection_rate_graph.png",
        50, 110,
        width=480,
        height=290,
        preserveAspectRatio=True,
        anchor="c"
    )

    pdf.setFont("Helvetica", 9)
    pdf.drawString(
        50, 75,
        "Note: Disparity does not independently prove discrimination."
    )


    # PAGE 2: Candidate-wise analysis table

    pdf.showPage()

    pdf.setFont("Helvetica-Bold", 17)
    pdf.drawString(50, 800, "CANDIDATE-WISE ANALYSIS")

    pdf.setFont("Helvetica", 10)
    pdf.drawString(
        50, 775,
        "Selection rule: Candidates scoring 70 or above are selected."
    )

    y = 735

    pdf.setFont("Helvetica-Bold", 11)
    pdf.drawString(50, y, "Name")
    pdf.drawString(220, y, "Gender")
    pdf.drawString(330, y, "Score")
    pdf.drawString(420, y, "Status")

    pdf.line(50, y - 10, 540, y - 10)

    y -= 35

    for candidate in candidates:

        if y < 70:

            pdf.showPage()

            pdf.setFont("Helvetica-Bold", 17)
            pdf.drawString(50, 800, "CANDIDATE-WISE ANALYSIS (CONT.)")

            y = 750

            pdf.setFont("Helvetica-Bold", 11)
            pdf.drawString(50, y, "Name")
            pdf.drawString(220, y, "Gender")
            pdf.drawString(330, y, "Score")
            pdf.drawString(420, y, "Status")

            pdf.line(50, y - 10, 540, y - 10)

            y -= 35

        pdf.setFont("Helvetica", 10)

        pdf.drawString(50, y, candidate["name"][:25])
        pdf.drawString(220, y, candidate["gender"])
        pdf.drawString(330, y, str(candidate["score"]))
        pdf.drawString(420, y, candidate["status"])

        y -= 30


    # PAGE 3: Bias mitigation recommendations

    pdf.showPage()

    pdf.setFont("Helvetica-Bold", 17)
    pdf.drawString(50, 800, "BIAS MITIGATION RECOMMENDATIONS")

    pdf.setFont("Helvetica", 11)

    y = 750

    for number, recommendation in enumerate(recommendations, 1):

        if y < 80:
            pdf.showPage()
            y = 800
            pdf.setFont("Helvetica", 11)

        pdf.drawString(
            50, y,
            f"{number}. {recommendation}"
        )

        y -= 35

    pdf.save()

    print("PDF report with graph, candidate table and recommendations generated!")
    print("Project analysis completed successfully!")


else:

    print("Not enough male and female data for comparison.")