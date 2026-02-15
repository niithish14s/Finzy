// ==================================
// INCOME CATEGORY AUTO-DETECTION
// Used only in add_income.html
// ==================================

document.addEventListener("DOMContentLoaded", () => {

    const incomeInput = document.getElementById("income_name");
    const categoryDisplay = document.getElementById("ai_category_display");
    const categoryHidden = document.getElementById("ai_category_value");

    // Exit safely if not on add income page
    if (!incomeInput || !categoryDisplay || !categoryHidden) return;

    const CATEGORY_MAP = [
        { keywords: ["salary", "pay", "monthly", "wage"], category: "Salary" },
        { keywords: ["freelance", "client", "gig", "project"], category: "Freelance" },
        { keywords: ["business", "profit", "invoice", "sales"], category: "Business" },
        { keywords: ["interest", "fd", "dividend", "returns"], category: "Investment" },
        { keywords: ["gift", "present", "pocket", "cashback"], category: "Gift" }
    ];

    function detectCategory(text) {
        const value = text.toLowerCase();

        for (const item of CATEGORY_MAP) {
            if (item.keywords.some(keyword => value.includes(keyword))) {
                return item.category;
            }
        }
        return "Other";
    }

    function setCategory(category) {
        categoryDisplay.value = category;
        categoryHidden.value = category;
    }

    // Default state
    setCategory("Other");

    incomeInput.addEventListener("input", () => {
        const text = incomeInput.value.trim();

        if (text.length === 0) {
            setCategory("Other");
            return;
        }

        const detected = detectCategory(text);
        setCategory(detected);
    });

});
