function analyzeDeal() {

    const customer = document.getElementById("customer").value.trim();
    const company = document.getElementById("company").value.trim();
    const details = document.getElementById("details").value.trim();

    const result = document.getElementById("result");

    if (!customer || !company || !details) {
        alert("Please complete all fields.");
        return;
    }

    result.style.display = "block";

    result.innerHTML = `
        <h3>Deal Information Received</h3>
        <p><strong>Customer:</strong> ${escapeHTML(customer)}</p>
        <p><strong>Company:</strong> ${escapeHTML(company)}</p>
        <p><strong>Details:</strong> ${escapeHTML(details)}</p>
        <br>
        <p>✓ Information successfully captured.</p>
        <p>AI analysis integration is coming next.</p>
    `;
}

function escapeHTML(text) {
    const element = document.createElement("div");
    element.textContent = text;
    return element.innerHTML;
}
