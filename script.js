/* =====================================================
   DEALMIND V6 - COMPLETE FRONTEND
===================================================== */

const DEFAULT_API_URL =
    "https://dealmind-api-6nll.onrender.com";

let API_URL =
    localStorage.getItem("dealmind_api_url") ||
    DEFAULT_API_URL;

let customers = [];
let deals = [];
let dashboardData = {};


/* =====================================================
   HELPERS
===================================================== */

function el(id) {
    return document.getElementById(id);
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

async function apiRequest(path, options = {}) {
    const response = await fetch(`${API_URL}${path}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    let data = {};

    try {
        data = await response.json();
    } catch {
        data = {};
    }

    if (!response.ok) {
        throw new Error(
            data.detail || `Request failed (${response.status})`
        );
    }

    return data;
}

function setText(id, value) {
    const node = el(id);
    if (node) node.textContent = value;
}

function showResult(id, text) {
    const node = el(id);
    if (node) node.textContent = text;
}

function setLoading(button, loading, originalText) {
    if (!button) return;

    button.disabled = loading;
    button.textContent = loading
        ? "Please wait..."
        : originalText;
}


/* =====================================================
   NAVIGATION
===================================================== */

function showSection(sectionId) {
    document.querySelectorAll(".page-section")
        .forEach(section => {
            section.classList.toggle(
                "active",
                section.id === sectionId
            );
        });

    document.querySelectorAll(".nav-item")
        .forEach(button => {
            button.classList.toggle(
                "active",
                button.dataset.section === sectionId
            );
        });

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

document.querySelectorAll(".nav-item")
    .forEach(button => {
        button.addEventListener("click", () => {
            showSection(button.dataset.section);
        });
    });

document.querySelectorAll("[data-go]")
    .forEach(button => {
        button.addEventListener("click", () => {
            showSection(button.dataset.go);
        });
    });


/* =====================================================
   CUSTOMER DIRECTORY
===================================================== */

async function loadCustomers() {
    customers = await apiRequest("/api/customers");

    renderCustomers();

    setText(
        "totalCustomers",
        String(customers.length).padStart(2, "0")
    );
}

function renderCustomers() {
    const container = el("customerList");
    if (!container) return;

    const query = (
        el("customerSearch")?.value || ""
    ).toLowerCase();

    const filtered = customers.filter(customer => {
        const text = [
            customer.name,
            customer.company,
            customer.email,
            customer.notes
        ].join(" ").toLowerCase();

        return text.includes(query);
    });

    if (!filtered.length) {
        container.innerHTML =
            '<p class="empty-state">No matching customers found.</p>';
        return;
    }

    container.innerHTML = filtered.map(customer => `
        <div class="customer-item content-card">
            <h3>${escapeHTML(customer.name)}</h3>

            <p>Company: ${escapeHTML(customer.company || "Not provided")}</p>
            <p>Email: ${escapeHTML(customer.email || "Not provided")}</p>

            <p>
                Budget:
                ₹${Number(customer.budget || 0).toLocaleString("en-IN")}
            </p>

            <p>Notes: ${escapeHTML(customer.notes || "No notes")}</p>

            <button
                class="primary-btn"
                type="button"
                data-customer-name="${escapeHTML(customer.name)}">
                Search Customer Memory
            </button>
        </div>
    `).join("");
}

el("customerForm")?.addEventListener(
    "submit",
    async event => {
        event.preventDefault();

        const button = event.submitter;
        const originalText =
            button?.textContent || "Save Customer";

        setLoading(button, true, originalText);

        const customer = {
            name: el("customerName").value.trim(),
            email: el("customerEmail").value.trim(),
            company: el("customerCompany").value.trim(),
            notes: el("customerNotes").value.trim()
        };

        try {
            await apiRequest("/api/customers", {
                method: "POST",
                body: JSON.stringify(customer)
            });

            event.target.reset();

            await refreshAll();

            alert("Customer saved successfully.");

        } catch (error) {
            alert(error.message);

        } finally {
            setLoading(button, false, originalText);
        }
    }
);

el("customerSearch")?.addEventListener(
    "input",
    renderCustomers
);

el("customerList")?.addEventListener(
    "click",
    event => {
        const button =
            event.target.closest("[data-customer-name]");

        if (!button) return;

        el("memoryQuery").value =
            button.dataset.customerName;

        showSection("customers");
        searchMemories();
    }
);


/* =====================================================
   DEAL INTELLIGENCE + V6 DASHBOARD METRICS
===================================================== */

async function loadDeals() {
    deals = await apiRequest("/api/deals");

    renderDeals();

    // Total deals
    setText(
        "totalDeals",
        String(deals.length).padStart(2, "0")
    );

    // Calculate open deals
    const openDeals = deals.filter(deal =>
        String(deal.status || "Open").toLowerCase() === "open"
    );

    // Calculate pipeline value
    const pipelineTotal = openDeals.reduce(
        (total, deal) => {
            return total + Number(deal.quoted_price || 0);
        },
        0
    );

    // Update V6 dashboard cards
    setText(
        "openDealsCount",
        String(openDeals.length).padStart(2, "0")
    );

    setText(
        "pipelineValue",
        "₹" + pipelineTotal.toLocaleString("en-IN")
    );
}

function renderDeals() {
    const container = el("dealList");
    if (!container) return;

    if (!deals.length) {
        container.innerHTML =
            '<p class="empty-state">No deals available yet.</p>';
        return;
    }

    container.innerHTML = deals.map(deal => `
        <div class="content-card">
            <h3>${escapeHTML(deal.product)}</h3>

            <p>
                Customer:
                ${escapeHTML(deal.customer_name || "Unknown")}
            </p>

            <p>
                Quoted Price:
                ₹${Number(deal.quoted_price || 0).toLocaleString("en-IN")}
            </p>

            <p>
                Status:
                ${escapeHTML(deal.status || "Open")}
            </p>

            <small>Deal #${escapeHTML(deal.deal_id)}</small>
        </div>
    `).join("");
}

el("dealForm")?.addEventListener(
    "submit",
    async event => {
        event.preventDefault();

        const button = event.submitter;
        const originalText =
            button?.textContent || "Analyse Deal";

        setLoading(button, true, originalText);

        const deal = {
            customer_name: el("dealCustomer").value.trim(),
            title: el("dealTitle").value.trim(),
            budget: Number(el("dealBudget").value || 0),
            quoted_price: Number(el("dealPrice").value),
            requirements: el("dealRequirements").value.trim()
        };

        try {
            const result = await apiRequest(
                "/api/deals/analyze",
                {
                    method: "POST",
                    body: JSON.stringify(deal)
                }
            );

            el("dealAnalysis").innerHTML = `
                <div class="content-card">
                    <h3>DEALMIND AI Analysis</h3>

                    <p>
                        <strong>Deal ID:</strong>
                        ${escapeHTML(result.deal_id)}
                    </p>

                    <div class="ai-response">
                        ${escapeHTML(result.analysis).replace(/\n/g, "<br>")}
                    </div>

                    <small>
                        Customer memory saved:
                        ${result.memory_saved ? "Yes" : "Not available"}
                    </small>
                </div>
            `;

            event.target.reset();

            await refreshAll();

        } catch (error) {
            showResult("dealAnalysis", error.message);

        } finally {
            setLoading(button, false, originalText);
        }
    }
);


/* =====================================================
   CUSTOMER MEMORY SEARCH
===================================================== */

async function searchMemories() {
    const query = el("memoryQuery")?.value.trim();

    if (!query) {
        showResult("memoryResults", "Enter a search term.");
        return;
    }

    showResult(
        "memoryResults",
        "Searching customer memories..."
    );

    try {
        const data = await apiRequest(
            "/api/memories/search",
            {
                method: "POST",
                body: JSON.stringify({
                    query: query
                })
            }
        );

        if (!data.results || !data.results.length) {
            showResult(
                "memoryResults",
                "No matching memories found."
            );
            return;
        }

        el("memoryResults").innerHTML =
            data.results.map(item => `
                <div class="content-card">
                    <h3>${escapeHTML(item.customer_name)}</h3>

                    <p>${escapeHTML(item.text)}</p>

                    <small>
                        ${escapeHTML(item.source || "Saved memory")}
                    </small>

                    ${item.date
                        ? `<br><small>${escapeHTML(item.date)}</small>`
                        : ""
                    }
                </div>
            `).join("");

    } catch (error) {
        showResult("memoryResults", error.message);
    }
}

el("memorySearchForm")?.addEventListener(
    "submit",
    event => {
        event.preventDefault();
        searchMemories();
    }
);


/* =====================================================
   MEETING ASSISTANT
===================================================== */

el("meetingForm")?.addEventListener(
    "submit",
    async event => {
        event.preventDefault();

        const button = event.submitter;
        const originalText =
            button?.textContent || "Generate Meeting Brief";

        setLoading(button, true, originalText);

        try {
            const data = await apiRequest(
                "/api/meetings/brief",
                {
                    method: "POST",
                    body: JSON.stringify({
                        customer_name:
                            el("meetingCustomer").value.trim(),

                        purpose:
                            el("meetingPurpose").value.trim()
                    })
                }
            );

            el("meetingResult").innerHTML = `
                <div class="content-card">
                    <h3>Personalised Meeting Brief</h3>

                    <div class="ai-response">
                        ${escapeHTML(data.brief).replace(/\n/g, "<br>")}
                    </div>
                </div>
            `;

            event.target.reset();

            await loadDashboard();

        } catch (error) {
            showResult("meetingResult", error.message);

        } finally {
            setLoading(button, false, originalText);
        }
    }
);


/* =====================================================
   AI INSIGHTS
===================================================== */

el("generateInsightsBtn")?.addEventListener(
    "click",
    async event => {
        const button = event.currentTarget;
        const originalText = button.textContent;

        setLoading(button, true, originalText);

        try {
            const data = await apiRequest(
                "/api/insights/generate",
                {
                    method: "POST",
                    body: JSON.stringify({})
                }
            );

            const metrics = data.metrics || {};

            setText(
                "riskCount",
                metrics.risks ?? "0"
            );

            setText(
                "opportunityCount",
                metrics.opportunities ?? "0"
            );

            el("insightsResult").innerHTML = `
                <div class="content-card">
                    <h3>AI Business Insights</h3>

                    <div class="ai-response">
                        ${escapeHTML(data.insights).replace(/\n/g, "<br>")}
                    </div>
                </div>
            `;

            el("recommendations").innerHTML = `
                <div class="content-card">
                    <p>
                        Insights are generated from stored
                        customer and deal records.
                    </p>

                    <p>Customers: ${metrics.customers ?? 0}</p>
                    <p>Deals: ${metrics.deals ?? 0}</p>
                    <p>Open deals: ${metrics.open_deals ?? 0}</p>
                    <p>Won deals: ${metrics.won_deals ?? 0}</p>
                    <p>Lost deals: ${metrics.lost_deals ?? 0}</p>
                </div>
            `;

            await loadDashboard();

        } catch (error) {
            showResult("insightsResult", error.message);

        } finally {
            setLoading(button, false, originalText);
        }
    }
);


/* =====================================================
   V6 BUSINESS DASHBOARD
===================================================== */

async function loadDashboard() {
    dashboardData = await apiRequest("/api/dashboard");

    setText(
        "totalCustomers",
        String(dashboardData.customers || 0).padStart(2, "0")
    );

    setText(
        "totalDeals",
        String(dashboardData.deals || 0).padStart(2, "0")
    );

    setText(
        "totalMemories",
        String(dashboardData.memories || 0).padStart(2, "0")
    );

    setText(
        "totalInsights",
        String(dashboardData.insights || 0).padStart(2, "0")
    );

    setText(
        "riskCount",
        dashboardData.risks || 0
    );

    setText(
        "opportunityCount",
        dashboardData.opportunities || 0
    );

    // Recent activity
    const activity = el("recentActivity");
    if (!activity) return;

    const records = dashboardData.recent_activity || [];

    if (!records.length) {
        activity.innerHTML =
            '<p class="empty-state">No recent activity yet.</p>';
        return;
    }

    activity.innerHTML = records.map(item => `
        <div class="activity-item">
            <p>${escapeHTML(item.activity)}</p>

            <small>
                ${escapeHTML(item.created_at || "")}
            </small>
        </div>
    `).join("");
}


/* =====================================================
   SETTINGS AND CONNECTION STATUS
===================================================== */

async function checkBackend() {
    try {
        const data = await apiRequest("/api/status");

        setText("backendStatus", "CONNECTED");

        setText(
            "groqStatus",
            data.groq_configured
                ? "CONFIGURED"
                : "NOT CONFIGURED"
        );

        setText(
            "hindsightStatus",
            data.hindsight_configured
                ? "CONFIGURED"
                : "NOT CONFIGURED"
        );

    } catch {
        setText("backendStatus", "DISCONNECTED");
        setText("groqStatus", "UNKNOWN");
        setText("hindsightStatus", "UNKNOWN");
    }
}

if (el("apiUrl")) {
    el("apiUrl").value = API_URL;
}

el("saveSettingsBtn")?.addEventListener(
    "click",
    async () => {
        const value = el("apiUrl").value.trim();

        try {
            const parsed = new URL(value);

            if (!["https:", "http:"].includes(parsed.protocol)) {
                throw new Error("Invalid URL");
            }

            API_URL = value.replace(/\/+$/, "");

            localStorage.setItem(
                "dealmind_api_url",
                API_URL
            );

            el("settingsMessage").textContent =
                "API URL saved. Checking connection...";

            await checkBackend();

            el("settingsMessage").textContent =
                "Settings saved successfully.";

            await refreshAll();

        } catch {
            el("settingsMessage").textContent =
                "Please enter a valid backend URL.";
        }
    }
);


/* =====================================================
   APPLICATION REFRESH
===================================================== */

async function refreshAll() {
    const results = await Promise.allSettled([
        loadCustomers(),
        loadDeals(),
        loadDashboard()
    ]);

    results.forEach(result => {
        if (result.status === "rejected") {
            console.error(
                "DEALMIND data loading error:",
                result.reason
            );
        }
    });
}


/* =====================================================
   APPLICATION STARTUP
===================================================== */

async function initialiseApp() {
    showSection("overview");

    setText("backendStatus", "CHECKING...");
    setText("groqStatus", "CHECKING...");
    setText("hindsightStatus", "CHECKING...");

    await checkBackend();

    await refreshAll();
}

document.addEventListener(
    "DOMContentLoaded",
    initialiseApp
);
