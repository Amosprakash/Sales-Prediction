$(document).ready(function () {
    // Generic function to handle form submission and AJAX request
    function handleFormSubmission(formId, url, resultContainer) {
        $(formId).on("submit", function (event) {
            event.preventDefault();
            const engineerId = $("#engineerId").val();
            const id = $(this).find("input[type=number]").val(); // Get the ID based on the form submitted

            $.ajax({
                url: url,
                type: "POST",
                contentType: "application/json",
                data: JSON.stringify({ Engineerid: engineerId, [resultContainer === "#product-result" ? 'Productid' : 'Accountid']: id }),
                success: function (data) {
                    const winPercentage = data['win Percentage'];
                    const feedback = generateFeedback(winPercentage);

                    $(resultContainer).html(`
                        <table class="table mt-4">
                            <thead>
                                <tr>
                                    <th>Win Percentage</th>
                                    <th>Feedback</th>
                                    <th>Predicted Value</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr>
                                    <td>
                                        <div class="predicted-circle" style="--percentage: ${winPercentage * 3.6}deg;">${winPercentage}%</div>
                                    </td>
                                    <td>${feedback}</td>
                                    <td>${winPercentage > 70 ? "High" : "Low"}</td>
                                </tr>
                            </tbody>
                        </table>
                    `);
                },
                error: function (error) {
                    $(resultContainer).html(`<div class="alert alert-danger">${error.responseJSON.error}</div>`);
                }
            });
        });
    }

    // Generate feedback based on win percentage
    function generateFeedback(winPercentage) {
        if (winPercentage >= 80) {
            return "Excellent chance of winning!";
        } else if (winPercentage >= 60) {
            return "Good chance, keep pushing!";
        } else if (winPercentage >= 40) {
            return "Fair chance, consider improving your strategy.";
        } else {
            return "Low chance of winning, revisit your approach.";
        }
    }

    // Handle both product and account prediction form submissions
    handleFormSubmission("#product-form", "/predict/Product", "#product-result");
    handleFormSubmission("#account-form", "/predict/Account", "#account-result");
});
