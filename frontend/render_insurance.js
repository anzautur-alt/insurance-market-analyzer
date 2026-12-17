/**
 * Отображение результатов анализа страхового рынка (безопасный текст, без HTML от модели).
 */
const InsuranceUI = (() => {
    function escapeHtml(text) {
        if (text === null || text === undefined) return '';
        const div = document.createElement('div');
        div.textContent = String(text);
        return div.innerHTML;
    }

    function formatMoney(value) {
        if (value === null || value === undefined) return 'не указано';
        return `${escapeHtml(value)} ₽`;
    }

    function formatScore(score) {
        if (score === null || score === undefined) return 'н/д';
        return `${escapeHtml(score)}/10`;
    }

    function renderList(title, items, type = 'default') {
        if (!items || items.length === 0) return '';
        return `
            <div class="result-block">
                <h3>${escapeHtml(title)}</h3>
                <ul class="result-list result-list-${type}">
                    ${items.map((item) => `<li>${escapeHtml(item)}</li>`).join('')}
                </ul>
            </div>`;
    }

    function renderMetaBlock(analysis) {
        const rows = [
            ['Страховая компания', analysis.company_name],
            ['Продукт', analysis.product_name],
            ['Тип недвижимости', analysis.property_type],
        ];
        const filled = rows.filter(([, v]) => v);
        if (!filled.length) return '';
        return `
            <div class="result-block">
                <h3>Продукт</h3>
                <dl class="meta-grid">
                    ${filled
                        .map(
                            ([k, v]) =>
                                `<dt>${escapeHtml(k)}</dt><dd>${escapeHtml(v)}</dd>`
                        )
                        .join('')}
                </dl>
            </div>`;
    }

    function renderConditionsDataRow(data, firstCellHtml) {
        const coverage =
            data.coverage?.length > 0
                ? data.coverage
                      .map(
                          (c) =>
                              `${escapeHtml(c.object || '—')}: ${formatMoney(c.insured_amount)}`
                      )
                      .join('<br>')
                : '—';
        const options =
            data.additional_options?.length > 0
                ? data.additional_options
                      .map(
                          (o) =>
                              `${escapeHtml(o.name)} (${escapeHtml(o.status)})`
                      )
                      .join('<br>')
                : '—';
        const limitations =
            data.limitations?.length > 0
                ? data.limitations.map(escapeHtml).join('<br>')
                : '—';
        return `<tr>
            <td>${firstCellHtml}</td>
            <td>${formatMoney(data.annual_premium)}</td>
            <td>${coverage}</td>
            <td>${(data.covered_risks || []).map(escapeHtml).join('<br>') || '—'}</td>
            <td>${options}</td>
            <td>${limitations}</td>
            <td>${formatMoney(data.deductible)}</td>
        </tr>`;
    }

    function renderGeneralConditions(productDetails) {
        const gc = productDetails?.general_conditions;
        if (!gc) return '';
        const row = renderConditionsDataRow(gc, '—');
        return `
            <div class="result-block">
                <h3>Общие условия</h3>
                <div class="table-wrap">
                    <table class="tariff-table">
                        <thead>
                            <tr>
                                <th></th>
                                <th>Годовая премия</th>
                                <th>Покрытие</th>
                                <th>Риски</th>
                                <th>Опции</th>
                                <th>Ограничения</th>
                                <th>Франшиза</th>
                            </tr>
                        </thead>
                        <tbody>${row}</tbody>
                    </table>
                </div>
            </div>`;
    }

    function renderTariffs(productDetails) {
        const tariffs = productDetails?.tariffs || [];
        if (!tariffs.length) return '';
        const rows = tariffs
            .map((t) => {
                const name =
                    t.tariff_name != null
                        ? escapeHtml(t.tariff_name)
                        : 'не указано';
                return renderConditionsDataRow(t, name);
            })
            .join('');
        return `
            <div class="result-block">
                <h3>Тарифы</h3>
                <div class="table-wrap">
                    <table class="tariff-table">
                        <thead>
                            <tr>
                                <th>Тариф</th>
                                <th>Годовая премия</th>
                                <th>Покрытие</th>
                                <th>Риски</th>
                                <th>Опции</th>
                                <th>Ограничения</th>
                                <th>Франшиза</th>
                            </tr>
                        </thead>
                        <tbody>${rows}</tbody>
                    </table>
                </div>
            </div>`;
    }

    function renderProductDetails(productDetails) {
        return `${renderGeneralConditions(productDetails)}${renderTariffs(productDetails)}`;
    }

    function renderCriteriaGroup(title, criteria, totalScore) {
        if (!criteria) return '';
        const entries = Object.entries(criteria);
        const rows = entries
            .map(
                ([key, val]) => `<tr>
                <td>${escapeHtml(key)}</td>
                <td>${val.score === null || val.score === undefined ? 'н/д' : escapeHtml(val.score)}</td>
                <td>${escapeHtml(val.reason || '')}</td>
            </tr>`
            )
            .join('');
        return `
            <div class="result-block">
                <h3>${escapeHtml(title)} — ${formatScore(totalScore)}</h3>
                <table class="criteria-table">
                    <thead><tr><th>Критерий</th><th>Балл</th><th>Обоснование</th></tr></thead>
                    <tbody>${rows}</tbody>
                </table>
            </div>`;
    }

    function renderText(analysis) {
        return `
            ${renderMetaBlock(analysis)}
            ${renderList('Целевая аудитория', analysis.target_audience)}
            ${renderProductDetails(analysis.product_details)}
            ${renderList('Сильные стороны', analysis.strengths, 'strengths')}
            ${renderList('Слабые стороны', analysis.weaknesses, 'weaknesses')}
            ${renderList('Уникальные предложения', analysis.unique_offers, 'unique')}
            ${renderList('Маркетинговые наблюдения', analysis.marketing_insights, 'insights')}
            ${renderCriteriaGroup(
                'Понятность продукта',
                analysis.product_clarity_criteria,
                analysis.product_clarity_score
            )}
            ${renderList('Недостающая информация', analysis.missing_information)}
            ${renderList('Рекомендации', analysis.recommendations, 'recommendations')}
            ${
                analysis.summary
                    ? `<div class="result-block result-summary"><h3>Итог</h3><p>${escapeHtml(
                          analysis.summary
                      )}</p></div>`
                    : ''
            }`;
    }

    function renderImage(analysis) {
        return `
            ${renderMetaBlock(analysis)}
            ${
                analysis.description
                    ? `<div class="result-block"><h3>Описание</h3><p>${escapeHtml(
                          analysis.description
                      )}</p></div>`
                    : ''
            }
            ${renderProductDetails(analysis.product_details)}
            ${renderList('Маркетинговые наблюдения', analysis.marketing_insights, 'insights')}
            ${
                analysis.visual_style_analysis
                    ? `<div class="result-block"><h3>Визуальный стиль</h3><p>${escapeHtml(
                          analysis.visual_style_analysis
                      )}</p></div>`
                    : ''
            }
            ${renderCriteriaGroup(
                'Визуальное оформление',
                analysis.visual_style_criteria,
                analysis.visual_style_score
            )}
            ${renderCriteriaGroup(
                'Понятность продукта',
                analysis.product_clarity_criteria,
                analysis.product_clarity_score
            )}
            ${
                analysis.customer_journey_analysis
                    ? `<div class="result-block"><h3>Клиентский путь</h3><p>${escapeHtml(
                          analysis.customer_journey_analysis
                      )}</p></div>`
                    : ''
            }
            ${renderCriteriaGroup(
                'Клиентский путь',
                analysis.customer_journey_criteria,
                analysis.customer_journey_score
            )}
            ${renderList('Недостающая информация', analysis.missing_information)}
            ${renderList('Рекомендации', analysis.recommendations, 'recommendations')}`;
    }

    function renderAuto(analysis) {
        if (!analysis) return '';
        if (Object.prototype.hasOwnProperty.call(analysis, 'description')) {
            return renderImage(analysis);
        }
        return renderText(analysis);
    }

    return { renderText, renderImage, renderAuto, escapeHtml };
})();