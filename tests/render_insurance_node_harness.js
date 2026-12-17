/**
 * Минимальная среда для render_insurance.js под Node (без браузера).
 */
const fs = require("fs");
const path = require("path");

global.document = {
  createElement() {
    const el = { _t: "" };
    Object.defineProperty(el, "textContent", {
      set(v) {
        el._t = String(v);
      },
      get() {
        return el._t;
      },
    });
    Object.defineProperty(el, "innerHTML", {
      get() {
        return el._t
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;");
      },
    });
    return el;
  },
};

const renderPath = path.join(__dirname, "..", "frontend", "render_insurance.js");
const InsuranceUI = new Function(
  "document",
  fs.readFileSync(renderPath, "utf8") + "\nreturn InsuranceUI;"
)(global.document);

const mode = process.argv[2];

if (mode === "general_conditions") {
  const html = InsuranceUI.renderText({
    company_name: "Тест",
    product_name: "Продукт",
    property_type: "квартира",
    target_audience: [],
    product_details: {
      general_conditions: {
        annual_premium: 5000,
        coverage: [{ object: "квартира", insured_amount: 1000000 }],
        covered_risks: ["пожар"],
        additional_options: [
          { name: "падение БПЛА", status: "optional" },
          { name: "терроризм", status: "optional" },
          { name: "Домовой-Сервис", status: "optional" },
        ],
        limitations: ["военные действия"],
        deductible: null,
      },
      tariffs: [],
    },
    strengths: [],
    weaknesses: [],
    unique_offers: [],
    marketing_insights: [],
    product_clarity_score: null,
    product_clarity_criteria: {
      product_purpose: { score: null, reason: "" },
      price_transparency: { score: null, reason: "" },
      coverage_clarity: { score: null, reason: "" },
      limitations_and_options: { score: null, reason: "" },
      comparison_clarity: { score: null, reason: "" },
    },
    missing_information: [],
    recommendations: [],
    summary: "",
  });
  const checks = {
    hasGeneralTitle: html.includes("Общие условия"),
    hasPremium: html.includes("5000"),
    hasOptional: html.includes("optional"),
    noTariffSection: !html.includes("<h3>Тарифы</h3>"),
    hasLimitations: html.includes("военные действия"),
  };
  console.log(JSON.stringify(checks));
  if (!Object.values(checks).every(Boolean)) process.exit(1);
} else {
  console.error("Unknown mode:", mode);
  process.exit(2);
}