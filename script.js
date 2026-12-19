/* ==========================================
   DEALMIND V2
   Interactive Frontend
========================================== */

const STORAGE_KEYS = {
    customers: "dealmind_customers",
    deals: "dealmind_deals",
    memories: "dealmind_memories",
    activities: "dealmind_activities",
    settings: "dealmind_settings"
};

let customers = loadData(STORAGE_KEYS.customers, []);
let deals = loadData(STORAGE_KEYS.deals, []);
let memories = loadData(STORAGE_KEYS.memories, []);
let activities = loadData(STORAGE_KEYS.activities, []);
let settings = loadData(STORAGE_KEYS.settings, {});

/* ==========================================
   1. STORAGE MANAGEMENT
========================================== */

function loadData(key, fallback) {
    try {
        const saved = localStorage.getItem(key);
        return saved ? JSON.parse(saved) : fallback;
    } catch {
        return fallback;
    }
}

function saveAll() {
    localStorage.setItem(STORAGE_KEYS.customers, JSON.stringify(customers));
    localStorage.setItem(STORAGE_KEYS.deals, JSON.stringify(deals));
    localStorage.setItem(STORAGE_KEYS.memories, JSON.stringify(memories));
    localStorage.setItem(STORAGE_KEYS.activities, JSON.stringify(activities));
    localStorage.setItem(STORAGE_KEYS.settings, JSON.stringify(settings));
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

function addActivity(message) {
    activities.unshift({
        message,
        date: new Date().toLocaleString()
    });

    activities = activities.slice(0, 10);

    saveAll();
    renderActivity();
}

/* ==========================================
   2. NAVIGATION
========================================== */

function showSection(sectionId) {

    document.querySelectorAll(".page-section").forEach(section => {
        section.classList.remove("active");
    });

    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.remove("active");
    });

    const section = document.getElementById(sectionId);

    if (!section) return;

    section.classList.add("active");

    const navButton = document.querySelector(
        `.nav-item[data-section="${sectionId}"]`
    );

    if (navButton) {
        navButton.classList.add("active");
    }

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });
}

document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => {
        showSection(button.dataset.section);
    });
});

document.querySelectorAll("[data-go]").forEach(button => {
    button.addEventListener("click", () => {
        showSection(button.dataset.go);
    });
});

/* ==========================================
   3. DASHBOARD
========================================== */

function updateDashboard() {

    document.getElementById("totalDeals").textContent =
        String(deals.length).padStart(2, "0");

    document.getElementById("totalCustomers").textContent =
        String(customers.length).padStart(2, "0");

    document.getElementById("totalMemories").textContent =
        String(memories.length).padStart(2, "0");

    document.getElementById("totalInsights").textContent =
        String(deals.length > 0 ? 1 : 0).padStart(2, "0");

    const risks = deals.filter(deal => deal.score < 50).length;

    const opportunities = deals.filter(
        deal => deal.score >= 75
    ).length;

    document.getElementById("riskCount").textContent = risks;
    document.getElementById("opportunityCount").textContent = opportunities;

    renderActivity();
}

function renderActivity() {

    const container = document.getElementById("recentActivity");

    if (!activities.length) {
        container.innerHTML =
            '<p class="empty-state">No recent activity.</p>';
        return;
    }

    container.innerHTML = activities.map(activity => `
        <div class="activity-item">
            <p>${escapeHTML(activity.message)}</p>
            <small>${escapeHTML(activity.date)}</small>
        </div>
    `).join("");
}

/* ==========================================
   4. CUSTOMER MEMORY
========================================== */

document.getElementById("customerForm").addEventListener(
    "submit",
    function(event) {

        event.preventDefault();

        const name = document.getElementById("customerName").value.trim();
        const email = document.getElementById("customerEmail").value.trim();
        const company = document.getElementById("customerCompany").value.trim();
        const notes = document.getElementById("customerNotes").value.trim();

        if (!name) return;

        const customer = {
            id: Date.now(),
            name,
            email,
            company,
            notes,
            createdAt: new Date().toLocaleString()
        };

        customers.push(customer);

        if (notes) {
            memories.push({
                customerId: customer.id,
                customerName: name,
                text: notes,
                date: new Date().toLocaleString()
            });
        }

        saveAll();

        addActivity(`Customer added: ${name}`);

        this.reset();

        renderCustomers();
        updateDashboard();
    }
);

function renderCustomers() {

    const container = document.getElementById("customerList");

    const search = document.getElementById("customerSearch")
        .value.toLowerCase();

    const filtered = customers.filter(customer =>
        customer.name.toLowerCase().includes(search) ||
        (customer.company || "").toLowerCase().includes(search)
    );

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
            <p>Notes: ${escapeHTML(customer.notes || "No notes")}</p>

            <button class="primary-btn"
                data-customer-id="${customer.id}">
                View Customer Memory
            </button>
        </div>
    `).join("");
}

document.getElementById("customerSearch").addEventListener(
    "input",
    renderCustomers
);

document.getElementById("customerList").addEventListener(
    "click",
    event => {

        const button = event.target.closest("[data-customer-id]");

        if (!button) return;

        const customer = customers.find(
            item => item.id === Number(button.dataset.customerId)
        );

        if (!customer) return;

        document.getElementById("memoryQuery").value = customer.name;

        showSection("customers");

        searchMemories();
    }
);

/* ==========================================
   5. MEMORY SEARCH
========================================== */

function searchMemories() {

    const query = document.getElementById("memoryQuery")
        .value.trim().toLowerCase();

    const container = document.getElementById("memoryResults");

    if (!query) {
        container.innerHTML =
            '<p class="empty-state">Enter a search term.</p>';
        return;
    }

    const results = memories.filter(memory =>
        memory.customerName.toLowerCase().includes(query) ||
        memory.text.toLowerCase().includes(query)
    );

    if (!results.length) {
        container.innerHTML =
            '<p class="empty-state">No matching saved memories found.</p>';
        return;
    }

    container.innerHTML = results.map(memory => `
        <div class="content-card">
            <h3>${escapeHTML(memory.customerName)}</h3>
            <p>${escapeHTML(memory.text)}</p>
            <small>${escapeHTML(memory.date)}</small>
        </div>
    `).join("");
}

document.getElementById("memorySearchForm").addEventListener(
    "submit",
    event => {
        event.preventDefault();
        searchMemories();
    }
);

/* ==========================================
   6. DEAL INTELLIGENCE
========================================== */

function calculateDealScore(budget, price, requirements) {

    let score = 0;

    if (budget > 0) {

        if (price <= budget) {
            score += 40;
        } else if (price <= budget * 1.1) {
            score += 25;
        } else {
            score += 10;
        }

    } else {
        score += 20;
    }

    const requirementLength = requirements.trim().length;

    if (requirementLength >= 40) {
        score += 20;
    } else if (requirementLength >= 15) {
        score += 15;
    } else if (requirementLength > 0) {
        score += 8;
    }

    score += 15;

    let classification = "WEAK";

    if (score >= 75) {
        classification = "STRONG";
    } else if (score >= 50) {
        classification = "MODERATE";
    }

    return {
        score,
        classification
    };
}

document.getElementById("dealForm").addEventListener(
    "submit",
    function(event) {

        event.preventDefault();

        const customerName =
            document.getElementById("dealCustomer").value.trim();

        const title =
            document.getElementById("dealTitle").value.trim();

        const budget =
            Number(document.getElementById("dealBudget").value) || 0;

        const price =
            Number(document.getElementById("dealPrice").value);

        const requirements =
            document.getElementById("dealRequirements").value.trim();

        if (!customerName || !title || !Number.isFinite(price) || price < 0) {
            return;
        }

        const analysis = calculateDealScore(
            budget,
            price,
            requirements
        );

        const deal = {
            id: Date.now(),
            customerName,
            title,
            budget,
            price,
            requirements,
            score: analysis.score,
            classification: analysis.classification,
            status: "New",
            createdAt: new Date().toLocaleString()
        };

        deals.push(deal);

        memories.push({
            customerName,
            text: `Deal: ${title}. Budget: ${budget}. Quoted price: ${price}. Requirements: ${requirements}`,
            date: new Date().toLocaleString()
        });

        saveAll();

        addActivity(`New deal created: ${title}`);

        document.getElementById("dealAnalysis").innerHTML = `
            <h3>Deal Assessment</h3>
            <h2>${analysis.score}/100</h2>
            <p>Classification: ${analysis.classification}</p>
            <p>Customer: ${escapeHTML(customerName)}</p>
            <p>Quoted Price: ₹${price.toLocaleString("en-IN")}</p>
            <p>Budget: ₹${budget.toLocaleString("en-IN")}</p>
            <p><small>Prototype heuristic score, not a predicted closing probability.</small></p>
        `;

        this.reset();

        renderDeals();
        updateDashboard();
    }
);

function renderDeals() {

    const container = document.getElementById("dealList");

    if (!deals.length) {
        container.innerHTML =
            '<p class="empty-state">No deals available yet.</p>';
        return;
    }

    container.innerHTML = deals.map(deal => `
        <div class="content-card">
            <h3>${escapeHTML(deal.title)}</h3>
            <p>Customer: ${escapeHTML(deal.customerName)}</p>
            <p>Deal Value: ₹${deal.price.toLocaleString("en-IN")}</p>
            <p>Score: ${deal.score}/100</p>
            <p>Classification: ${escapeHTML(deal.classification)}</p>
            <p>Status: ${escapeHTML(deal.status)}</p>
        </div>
    `).join("");
}

/* ==========================================
   7. MEETING ASSISTANT
========================================== */

document.getElementById("meetingForm").addEventListener(
    "submit",
    function(event) {

        event.preventDefault();

        const name =
            document.getElementById("meetingCustomer").value.trim();

        const purpose =
            document.getElementById("meetingPurpose").value.trim();

        const customer = customers.find(
            item => item.name.toLowerCase() === name.toLowerCase()
        );

        const customerDeals = deals.filter(
            deal => deal.customerName.toLowerCase() === name.toLowerCase()
        );

        const customerMemories = memories.filter(
            memory => memory.customerName.toLowerCase() === name.toLowerCase()
        );

        const container = document.getElementById("meetingResult");

        container.innerHTML = `
            <div class="content-card">
                <h3>Meeting Brief: ${escapeHTML(name)}</h3>

                <h4>Meeting Purpose</h4>
                <p>${escapeHTML(purpose)}</p>

                <h4>Customer Information</h4>
                <p>${escapeHTML(customer?.company || "No company information saved.")}</p>

                <h4>Previous Deals</h4>
                <p>${customerDeals.length} deal(s) found.</p>

                <h4>Available Customer Memories</h4>
                <p>${customerMemories.length} saved record(s) found.</p>

                <h4>Suggested Discussion Points</h4>
                <ul>
                    <li>Understand the customer's current requirements.</li>
                    <li>Review previous discussions and commitments.</li>
                    <li>Discuss budget and possible concerns.</li>
                    <li>Agree on clear next steps.</li>
                </ul>

                <p class="small-note">
                    This is a locally generated preparation brief.
                    AI-generated briefs require backend integration.
                </p>
            </div>
        `;

        addActivity(`Meeting brief prepared for ${name}`);
    }
);

/* ==========================================
   8. AI INSIGHTS - DEMO ANALYSIS
========================================== */

document.getElementById("generateInsightsBtn").addEventListener(
    "click",
    function() {

        const risks = deals.filter(deal => deal.score < 50);
        const opportunities = deals.filter(deal => deal.score >= 75);

        const container = document.getElementById("insightsResult");

        container.innerHTML = `
            <div class="content-card">
                <h3>Business Analysis</h3>

                <p>Total Deals: ${deals.length}</p>
                <p>Strong Deals: ${opportunities.length}</p>
                <p>Deals Requiring Attention: ${risks.length}</p>
                <p>Total Customers: ${customers.length}</p>

                <h4>Observations</h4>

                <p>
                    ${deals.length === 0
                        ? "Add deals to begin analysing your sales activity."
                        : "Your current deal portfolio has been analysed using prototype scoring rules."
                    }
                </p>

                <p class="small-note">
                    These are rule-based prototype insights, not AI-generated conclusions.
                </p>
            </div>
        `;

        document.getElementById("recommendations").innerHTML = `
            <ul>
                <li>Follow up on deals requiring attention.</li>
                <li>Review customer requirements and budget information.</li>
                <li>Keep customer interaction records updated.</li>
                <li>Prepare meeting briefs before important discussions.</li>
            </ul>
        `;

        addActivity("Business insights generated");
    }
);

/* ==========================================
   9. SETTINGS
========================================== */

document.getElementById("apiUrl").value =
    settings.apiUrl || "";

document.getElementById("saveSettingsBtn").addEventListener(
    "click",
    function() {

        const apiUrl = document.getElementById("apiUrl").value.trim();

        if (apiUrl) {
            try {
                const parsed = new URL(apiUrl);

                if (!["http:", "https:"].includes(parsed.protocol)) {
                    throw new Error("Invalid protocol");
                }
            } catch {
                document.getElementById("settingsMessage").textContent =
                    "Please enter a valid backend URL.";
                return;
            }
        }

        settings.apiUrl = apiUrl;

        saveAll();

        document.getElementById("settingsMessage").textContent =
            "Preferences saved successfully.";
    }
);

/* ==========================================
   10. INITIALISE APPLICATION
========================================== */

function initialiseApp() {

    renderCustomers();
    renderDeals();

    updateDashboard();

    document.getElementById("backendStatus").textContent =
        "NOT CONNECTED";

    document.getElementById("groqStatus").textContent =
        "NOT CONNECTED";

    document.getElementById("hindsightStatus").textContent =
        "NOT CONNECTED";

    showSection("overview");

}

initialiseApp();
