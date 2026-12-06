def generate_recommendations(male_rate, female_rate):

    difference = abs(male_rate - female_rate)

    recommendations = []

    if difference <= 5:
        recommendations.append(
            "Selection rates are relatively balanced."
        )
    else:
        recommendations.append(
            "A significant gender selection-rate difference was detected."
        )

        recommendations.append(
            "Review the recruitment and selection criteria."
        )

        recommendations.append(
            "Check whether historical training data contains bias."
        )

        recommendations.append(
            "Ensure all candidates are evaluated using consistent criteria."
        )

        recommendations.append(
            "Conduct regular fairness audits."
        )

    return recommendations


if __name__ == "__main__":

    male_rate = 100
    female_rate = 0

    results = generate_recommendations(male_rate, female_rate)

    print("\nAI Bias Mitigation Recommendations")
    print("----------------------------------")

    for number, recommendation in enumerate(results, 1):
        print(f"{number}. {recommendation}")