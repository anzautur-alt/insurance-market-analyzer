(() => {
  const image = {"company_name": "Тест-Страх <img src=x onerror=window.__xss_company=1>", "product_name": "Продукт «Квартира»", "property_type": "квартира", "description": "Описание со <script>window.__xss_desc=1</script> вставкой", "product_details": {"general_conditions": null, "tariffs": [{"tariff_name": "Базовый", "annual_premium": 4500, "coverage": [{"object": "Конструктив", "insured_amount": 1500000}], "covered_risks": ["Пожар", "Залив"], "additional_options": [{"name": "ГО", "status": "included"}], "limitations": [], "deductible": null}, {"tariff_name": "Стандарт", "annual_premium": 7200, "coverage": [{"object": "Отделка", "insured_amount": 500000}], "covered_risks": ["Кража"], "additional_options": [{"name": "Ассистанс", "status": "optional"}], "limitations": [], "deductible": 3000}, {"tariff_name": "Комфорт", "annual_premium": null, "coverage": [{"object": "Имущество", "insured_amount": null}], "covered_risks": [], "additional_options": [], "limitations": [], "deductible": null}, {"tariff_name": null, "annual_premium": 9900, "coverage": [], "covered_risks": ["Стихия"], "additional_options": [{"name": "Без статуса", "status": "unknown"}], "limitations": [], "deductible": null}]}, "marketing_insights": ["Акцент на четыре колонки тарифов"], "visual_style_score": 8, "visual_style_analysis": "Единый стиль блоков", "visual_style_criteria": {"readability": {"score": 2, "reason": "Крупный шрифт"}, "visual_hierarchy": {"score": 1, "reason": "Цена выделена частично"}, "color_and_contrast": {"score": 2, "reason": "Контраст достаточный"}, "layout": {"score": 2, "reason": "Сетка из 4 тарифов"}, "key_elements_visibility": {"score": 1, "reason": "CTA видна"}}, "product_clarity_score": null, "product_clarity_criteria": {"product_purpose": {"score": null, "reason": "Не видно заголовка"}, "price_transparency": {"score": 1, "reason": "Одна цена скрыта"}, "coverage_clarity": {"score": 2, "reason": "Таблица рисков"}, "limitations_and_options": {"score": 1, "reason": "Опции без пояснений"}, "comparison_clarity": {"score": 2, "reason": "4 колонки"}}, "customer_journey_score": 7, "customer_journey_analysis": "Кнопка оформления на экране", "customer_journey_criteria": {"tariff_selection_clarity": {"score": 2, "reason": "Понятно"}, "call_to_action_visibility": {"score": 1, "reason": "Кнопка мелкая"}, "next_step_clarity": {"score": 2, "reason": "Ясно"}, "alternative_channels": {"score": 1, "reason": "Телефон мелко"}, "decision_information": {"score": 1, "reason": "Не все суммы"}}, "missing_information": ["Франшиза для тарифа Стандарт"], "recommendations": ["Добавить подсказки к опциям"]};
  const textPayload = {"company_name": "АльфаСтрахование", "product_name": "Защита дома", "property_type": "загородный дом", "target_audience": [], "product_details": {"general_conditions": {"annual_premium": 3800, "coverage": [{"object": "дом", "insured_amount": 2000000}], "covered_risks": ["пожар"], "additional_options": [{"name": "залив соседей", "status": "included"}], "limitations": [], "deductible": null}, "tariffs": []}, "strengths": [], "weaknesses": [], "unique_offers": [], "marketing_insights": [], "product_clarity_score": 5, "product_clarity_criteria": {"product_purpose": {"score": 1, "reason": "Текст"}, "price_transparency": {"score": 1, "reason": "Текст"}, "coverage_clarity": {"score": 1, "reason": "Текст"}, "limitations_and_options": {"score": 1, "reason": "Текст"}, "comparison_clarity": {"score": 1, "reason": "Текст"}}, "missing_information": [], "recommendations": [], "summary": ""};
  const results = {};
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
      hasZeroRub: /\b0\s*₽/.test(txt),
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
})()