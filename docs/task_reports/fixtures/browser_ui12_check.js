(async () => {
  delete window.__xss_err;
  const orig = window.fetch;
  window.fetch = async (url, init) => {
    const u = String(url);
    if (u.includes("/analyze_text")) {
      return {
        ok: true,
        json: async () => ({
          success: false,
          error: "Ошибка API: тест <img src=x onerror=window.__xss_err=1>",
          analysis: null,
        }),
      };
    }
    return orig(url, init);
  };
  document.getElementById("competitor-text").value =
    "Тестовый текст для UI-12, длина достаточна.";
  document.getElementById("analyze-text-btn").click();
  await new Promise((r) => setTimeout(r, 800));
  const rc = document.getElementById("results-content");
  return {
    xssErrFlag: !!window.__xss_err,
    hasErrorClass: rc.querySelector(".error-message") !== null,
    visibleText: rc.innerText.slice(0, 160),
    hasImgElement: rc.querySelector("img") !== null,
    innerHasRawImg: rc.innerHTML.includes("<img"),
    showsEscapedLt: rc.innerHTML.includes("&lt;img"),
  };
})()