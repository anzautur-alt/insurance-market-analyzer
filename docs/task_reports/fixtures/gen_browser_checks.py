import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
payload = json.loads(
    (Path(__file__).parent / "_browser_eval_payload.json").read_text(encoding="utf-8")
)
image = payload["image"]
text = payload["text"]

js = (
    "(() => {\n"
    f"  const image = {json.dumps(image, ensure_ascii=False)};\n"
    f"  const textPayload = {json.dumps(text, ensure_ascii=False)};\n"
    """  const results = {};
  const rc = document.getElementById("results-content");
  const rs = document.getElementById("results-section");

  function renderAndCheck(html, checks) {
    rc.innerHTML = html;
    rs.hidden = false;
    return checks(rc);
  }

  const imgHtml = InsuranceUI.renderImage(image);
  results.image = renderAndCheck(imgHtml, (el) => {
    const tbody = el.querySelector(".tariff-table tbody");
    const rows = tbody ? tbody.querySelectorAll("tr").length : 0;
    const txt = el.innerText;
    const html = el.innerHTML;
    return {
      rowCount: rows,
      hasCompany: txt.includes("Тест-Страх"),
      hasProduct: txt.includes("Продукт"),
      hasProperty: txt.includes("квартира"),
      has4500: txt.includes("4500") && txt.includes("₽"),
      hasNeUkazano: (txt.match(/не указано/g) || []).length >= 2,
      hasZeroRub: /\\b0\\s*₽/.test(txt),
      hasRisks: txt.includes("Пожар") && txt.includes("Стихия"),
      hasOptions: txt.includes("included") && txt.includes("optional"),
      score8: txt.includes("8/10"),
      scoreNdProduct: txt.includes("н/д"),
      score7: txt.includes("7/10"),
      hasCriteriaReason: txt.includes("Крупный шрифт"),
      hasMarketing: txt.includes("четыре колонки"),
      hasMissing: txt.includes("Франшиза для тарифа"),
      hasReco: txt.includes("подсказки"),
      xssCompanyFlag: !!window.__xss_company,
      htmlHasRawScript: html.includes("<script>"),
      htmlHasOnerror: html.includes("onerror="),
    };
  });

  const txtHtml = InsuranceUI.renderText(textPayload);
  results.text = renderAndCheck(txtHtml, (el) => {
    const txt = el.innerText;
    return {
      hasMeta: txt.includes("АльфаСтрахование") && txt.includes("загородный дом"),
      noTariffTable: el.querySelector(".tariff-table") === null,
      noEmptyLists: !txt.includes("Целевая аудитория") && !txt.includes("Маркетинговые наблюдения"),
      score5: txt.includes("5/10"),
      noSummary: !txt.includes("Итог"),
    };
  });

  const xssPayload = InsuranceUI.renderText({
    ...textPayload,
    summary: "<script>window.__xss_summary=1</script>",
    company_name: "<b>Жирный</b>",
  });
  rc.innerHTML = xssPayload;
  results.xss_analysis = {
    summaryScriptFlag: !!window.__xss_summary,
    rawBTag: rc.innerHTML.includes("<b>Жирный</b>"),
    escapedLt: rc.innerHTML.includes("&lt;"),
  };

  return results;
})()"""
)

(Path(__file__).parent / "browser_image_text_checks.js").write_text(js, encoding="utf-8")
print("ok", len(js))