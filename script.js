// ==========================================
// DEALMIND V2 - CUSTOMER MEMORY INTEGRATION
// ==========================================

const API_URL = "https://dealmind-api-6nll.onrender.com";

// Navigation
document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        const section = button.dataset.section;

        document.querySelectorAll(".nav-item").forEach(item => {
            item.classList.remove("active");
        });

        document.querySelectorAll(".page-section").forEach(page => {
            page.classList.remove("active");
        });

        button.classList.add("active");

        document.getElementById(section).classList.add("active");
    });
});

// Navigation buttons
document.querySelectorAll("[data-go]").forEach(button => {
    button.addEventListener("click", () => {
        const section = button.dataset.go;

        document.querySelector(`[data-section="${section}"]`).click();
    });
});

// ==========================================
// CUSTOMER MEMORY
// ==========================================

const customerForm = document.getElementById("customerForm");
const customerList = document.getElementById("customerList");
const customerMessage = document.createElement("p");

customerForm.appendChild(customerMessage);

async function loadCustomers() {
    try {
        customerList.innerHTML = "Loading customers...";

        const response = await fetch(`${API_URL}/api/customers`);

        if (!response.ok) {
            throw new Error("Unable to load customers");
        }

        const customers = await response.json();

        if (customers.length === 0) {
            customerList.innerHTML =
                '<p class="empty-state">No customers added yet.</p>';
        } else {
            customerList.innerHTML = customers.map(customer => `
                <div class="customer-card">
                    <h3>${escapeHTML(customer.name)}</h3>
                    <p>${escapeHTML(customer.company || "No company")}</p>
                    <small>Customer ID: ${customer.id}</small>
                </div>
            `).join("");
        }

        document.getElementById("totalCustomers").textContent =
            customers.length.toString().padStart(2, "0");

    } catch (error) {
        customerList.innerHTML =
            '<p class="empty-state">Unable to connect to customer database.</p>';
        console.error(error);
    }
}

// Safe display of customer information
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[character]);
}

// Save customer
customerForm.addEventListener("submit", async event => {
    event.preventDefault();

    const name = document.getElementById("customerName").value.trim();
    const company = document.getElementById("customerCompany").value.trim();

    if (!name) {
        customerMessage.textContent = "Please enter customer name.";
        return;
    }

    try {
        customerMessage.textContent = "Saving customer...";

        const response = await fetch(`${API_URL}/api/customers`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                name: name,
                company: company
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Customer save failed");
        }

        customerMessage.textContent = "Customer saved successfully!";

        customerForm.reset();

        await loadCustomers();

    } catch (error) {
        customerMessage.textContent = error.message;
        console.error(error);
    }
});

// Customer search
document.getElementById("customerSearch").addEventListener("input", async event => {
    const query = event.target.value.toLowerCase();

    const response = await fetch(`${API_URL}/api/customers`);

    if (!response.ok) return;

    const customers = await response.json();

    const filtered = customers.filter(customer =>
        customer.name.toLowerCase().includes(query) ||
        (customer.company || "").toLowerCase().includes(query)
    );

    customerList.innerHTML = filtered.map(customer => `
        <div class="customer-card">
            <h3>${escapeHTML(customer.name)}</h3>
            <p>${escapeHTML(customer.company || "No company")}</p>
            <small>Customer ID: ${customer.id}</small>
        </div>
    `).join("") || '<p>No matching customers found.</p>';
});

// ==========================================
// BACKEND STATUS
// ==========================================

async function checkBackend() {
    try {
        const response = await fetch(`${API_URL}/api/status`);

        if (!response.ok) throw new Error("Backend unavailable");

        const status = await response.json();

        document.getElementById("backendStatus").textContent =
            status.backend.toUpperCase();

        document.getElementById("groqStatus").textContent =
            status.groq.toUpperCase();

        document.getElementById("hindsightStatus").textContent =
            status.hindsight.toUpperCase();

    } catch (error) {
        document.getElementById("backendStatus").textContent = "OFFLINE";
    }
}

// ==========================================
// INITIALIZE
// ==========================================

document.addEventListener("DOMContentLoaded", () => {
    loadCustomers();
    checkBackend();
});
