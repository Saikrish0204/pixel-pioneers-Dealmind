
const API_URL = "https://dealmind-api-6nll.onrender.com";

// ---------- NAVIGATION ----------
document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        const section = button.dataset.section;

        document.querySelectorAll(".nav-item").forEach(item =>
            item.classList.remove("active")
        );

        document.querySelectorAll(".section").forEach(item =>
            item.classList.remove("active")
        );

        button.classList.add("active");

        const target = document.getElementById(section);
        if (target) target.classList.add("active");
    });
});

document.querySelectorAll("[data-go]").forEach(button => {
    button.addEventListener("click", () => {
        const section = button.dataset.go;
        const navButton = document.querySelector(
            `.nav-item[data-section="${section}"]`
        );
        if (navButton) navButton.click();
    });
});

// ---------- HELPERS ----------
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

function showMessage(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) element.textContent = message;
}

// ---------- BACKEND STATUS ----------
async function checkBackend() {
    try {
        const response = await fetch(`${API_URL}/api/status`);
        if (!response.ok) throw new Error("Backend unavailable");

        const data = await response.json();

        showMessage("backendStatus", "Connected");
        showMessage("groqStatus", data.groq_configured ? "Configured" : "Not configured");
        showMessage("hindsightStatus", data.hindsight_configured ? "Configured" : "Not configured");
    } catch (error) {
        showMessage("backendStatus", "Disconnected");
        showMessage("groqStatus", "Unknown");
        showMessage("hindsightStatus", "Unknown");
    }
}

// ---------- CUSTOMERS ----------
let customers = [];

async function loadCustomers() {
    const list = document.getElementById("customerList");
    if (!list) return;

    try {
        const response = await fetch(`${API_URL}/api/customers`);
        if (!response.ok) throw new Error("Could not load customers");

        customers = await response.json();
        displayCustomers(customers);
        updateDashboard();
    } catch (error) {
        list.innerHTML = "<p>Unable to load customers. Check your backend.</p>";
    }
}

function displayCustomers(data) {
    const list = document.getElementById("customerList");
    if (!list) return;

    if (!data.length) {
        list.innerHTML = "<p>No customers added yet.</p>";
        return;
    }

    list.innerHTML = data.map(customer => `
        <div class="customer-card">
            <h3>${escapeHTML(customer.name)}</h3>
            <p>${escapeHTML(customer.company || "No company")}</p>
            <p>${escapeHTML(customer.email || "No email")}</p>
            <p>${escapeHTML(customer.notes || "No notes")}</p>
            <small>Customer ID: ${customer.id}</small>
        </div>
    `).join("");
}

const customerForm = document.getElementById("customerForm");

if (customerForm) {
    customerForm.addEventListener("submit", async event => {
        event.preventDefault();

        const customer = {
            name: document.getElementById("customerName").value.trim(),
            email: document.getElementById("customerEmail").value.trim(),
            company: document.getElementById("customerCompany").value.trim(),
            notes: document.getElementById("customerNotes").value.trim()
        };

        if (!customer.name) {
            alert("Please enter the customer name.");
            return;
        }

        try {
            const response = await fetch(`${API_URL}/api/customers`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(customer)
            });

            if (!response.ok) throw new Error("Customer could not be saved");

            customerForm.reset();
            await loadCustomers();
            alert("Customer saved successfully!");
        } catch (error) {
            alert("Unable to save customer. Please check the backend.");
        }
    });
}

// Customer search
const customerSearch = document.getElementById("customerSearch");

if (customerSearch) {
    customerSearch.addEventListener("input", () => {
        const query = customerSearch.value.toLowerCase();

        const filtered = customers.filter(customer =>
            [customer.name, customer.company, customer.email, customer.notes]
                .some(value => String(value || "").toLowerCase().includes(query))
        );

        displayCustomers(filtered);
    });
}

// ---------- DASHBOARD ----------
function updateDashboard() {
    const totalCustomers = document.getElementById("totalCustomers");
    if (totalCustomers) totalCustomers.textContent = customers.length;

    const totalDeals = document.getElementById("totalDeals");
    if (totalDeals && !totalDeals.dataset.connected) {
        totalDeals.textContent = "0";
    }

    const totalMemories = document.getElementById("totalMemories");
    if (totalMemories && !totalMemories.dataset.connected) {
        totalMemories.textContent = "0";
    }

    const totalInsights = document.getElementById("totalInsights");
    if (totalInsights && !totalInsights.dataset.connected) {
        totalInsights.textContent = "0";
    }

    const activity = document.getElementById("recentActivity");
    if (activity && customers.length) {
        activity.innerHTML = `<p>${customers.length} customer profile(s) available.</p>`;
    }
}

// ---------- DEAL INTELLIGENCE ----------
const dealForm = document.getElementById("dealForm");

if (dealForm) {
    dealForm.addEventListener("submit", event => {
        event.preventDefault();

        const customer = document.getElementById("dealCustomer").value;
        const title = document.getElementById("dealTitle").value;
        const budget = Number(document.getElementById("dealBudget").value);
        const price = Number(document.getElementById("dealPrice").value);
        const requirements = document.getElementById("dealRequirements").value;

        const result = document.getElementById("dealAnalysis");
        if (!result) return;

        if (!title || budget <= 0 || price < 0) {
            result.textContent = "Enter valid deal information.";
            return;
        }

        const difference = budget - price;

        result.innerHTML = `
            <h3>Deal Overview</h3>
            <p><strong>Deal:</strong> ${escapeHTML(title)}</p>
            <p><strong>Customer:</strong> ${escapeHTML(customer || "Not specified")}</p>
            <p><strong>Budget:</strong> ₹${budget.toLocaleString("en-IN")}</p>
            <p><strong>Proposed Price:</strong> ₹${price.toLocaleString("en-IN")}</p>
            <p><strong>Budget Difference:</strong> ₹${difference.toLocaleString("en-IN")}</p>
            <p><strong>Requirements:</strong> ${escapeHTML(requirements || "None provided")}</p>
            <p>${difference >= 0 ? "The proposed price is within the entered budget." : "The proposed price exceeds the entered budget."}</p>
            <small>Basic demo analysis — AI deal analysis will be connected later.</small>
        `;

        const dealList = document.getElementById("dealList");
        if (dealList) {
            const item = document.createElement("div");
            item.className = "deal-card";
            item.textContent = `${title} — ₹${price.toLocaleString("en-IN")}`;
            dealList.prepend(item);
        }
    });
}

// ---------- CUSTOMER MEMORY SEARCH ----------
const memorySearchForm = document.getElementById("memorySearchForm");

if (memorySearchForm) {
    memorySearchForm.addEventListener("submit", event => {
        event.preventDefault();

        const query = document.getElementById("memoryQuery").value.trim();
        const results = document.getElementById("memoryResults");

        if (results) {
            results.textContent = query
                ? "Memory search interface is ready. Connect the Hindsight API to retrieve real customer memories."
                : "Please enter a search query.";
        }
    });
}

// ---------- MEETING ASSISTANT ----------
const meetingForm = document.getElementById("meetingForm");

if (meetingForm) {
    meetingForm.addEventListener("submit", event => {
        event.preventDefault();

        const customer = document.getElementById("meetingCustomer").value;
        const purpose = document.getElementById("meetingPurpose").value;
        const result = document.getElementById("meetingResult");

        if (result) {
            result.innerHTML = `
                <h3>Meeting Preparation</h3>
                <p><strong>Customer:</strong> ${escapeHTML(customer || "Not specified")}</p>
                <p><strong>Purpose:</strong> ${escapeHTML(purpose || "Not specified")}</p>
                <h4>Suggested discussion points</h4>
                <ul>
                    <li>Understand the customer's current requirements.</li>
                    <li>Discuss possible solutions.</li>
                    <li>Review budget and expectations.</li>
                    <li>Agree on the next steps.</li>
                </ul>
                <small>Demo preparation — AI meeting assistance will be connected later.</small>
            `;
        }
    });
}

// ---------- AI INSIGHTS ----------
const insightsButton = document.getElementById("generateInsightsBtn");

if (insightsButton) {
    insightsButton.addEventListener("click", () => {
        const output = document.getElementById("insightsResult");
        const recommendations = document.getElementById("recommendations");

        if (output) {
            output.innerHTML = `
                <h3>Business Overview</h3>
                <p>Customer profiles currently available: ${customers.length}</p>
                <p>More insights will be generated after deal and customer activity data is connected.</p>
            `;
        }

        if (recommendations) {
            recommendations.innerHTML = `
                <ul>
                    <li>Keep customer profiles updated.</li>
                    <li>Record customer requirements after meetings.</li>
                    <li>Track deal budgets and proposed prices.</li>
                </ul>
            `;
        }

        showMessage("riskCount", "0");
        showMessage("opportunityCount", "0");
    });
}

// ---------- SETTINGS ----------
const saveSettingsButton = document.getElementById("saveSettingsBtn");

if (saveSettingsButton) {
    saveSettingsButton.addEventListener("click", () => {
        const apiInput = document.getElementById("apiUrl");
        const message = document.getElementById("settingsMessage");

        if (apiInput) apiInput.value = API_URL;
        if (message) {
            message.textContent = "The API URL is currently managed in script.js.";
        }
    });
}

// ---------- STARTUP ----------
document.addEventListener("DOMContentLoaded", async () => {
    await checkBackend();
    await loadCustomers();
});
