# TASK-02.1. Клонирование исходного проекта

**Статус — выполнено.** Исходный код преподавателя развёрнут в корне рабочей папки. Папки `data/` и `docs/` сохранены без изменений. Контрольные суммы SHA-256 до и после операций совпали для всех 33 файлов.

**Дата выполнения — 16 декабря 2026 года, МСК.** Фактически затрачено около 3 минут, с 22:50 до 22:53 МСК.

## Окружение

| Компонент | Версия / результат |
|---|---|
| Git | 2.56.0.windows.4 |
| Удалённый репозиторий | https://github.com/Toxap/pem08.git |
| Ветка преподавателя | `master` |
| Python (`py -0p`) | 3.14* — `C:\Users\AnZavtur\AppData\Local\Programs\Python\Python314\python.exe` |
| Команда `python` в PATH | не найдена (использовать `py`) |

## Выполненные команды

Рабочая папка: `PEm08_Insurance_Market_Analyzer`.

### 1. Контрольные суммы до клонирования

```powershell
Get-ChildItem -Path data, docs -Recurse -File |
  Sort-Object FullName |
  ForEach-Object {
    $h = (Get-FileHash -Algorithm SHA256 $_.FullName).Hash
    $rel = $_.FullName.Substring($root.Length + 1)
    "$h  $rel"
  }
```

Зафиксировано **33 файла** (32 в `data/`, 1 в `docs/task_reports/` на момент старта).

### 2. Инициализация Git и получение кода преподавателя

```powershell
git init
git remote add upstream https://github.com/Toxap/pem08.git
git fetch upstream
git checkout -b master upstream/master
```

Дополнительно:

```powershell
git status
git remote -v
git log --oneline
py -0p
```

### 3. Контрольные суммы после клонирования

Повторён тот же алгоритм `Get-FileHash` для `data/` и `docs/`. Сравнение построчно: **расхождений нет**.

## SHA-256 существующих материалов (эталон)

| SHA-256 | Путь |
|---|---|
| `5BC57CE17FC38B935EAB681624C5749E53FB5A032868D4FCF03464707F74FF14` | `data/alfastrakhovanie/flat_description.txt` |
| `E9C86FF8B8831D999A1A2E17E8C29649F2040B3E315019C850D019A6BA65DED8` | `data/alfastrakhovanie/flat_liability_rules.pdf` |
| `056CC3461EC5A0F7B2C6710EAC76AE4256B6778A039B36A4A4235E0704A5F7CB` | `data/alfastrakhovanie/flat_page.pdf` |
| `123A2149754CA93D4C38349497CF509958DD12564BA04855EA737714A388814C` | `data/alfastrakhovanie/flat_policy_terms.pdf` |
| `C90112919B588AAD3084C3B0B5E9318FC71B8E2AAA08CBA2CC5AA0B921EE5779` | `data/alfastrakhovanie/flat_property_rules.pdf` |
| `4B57DB045D620C75B2780D4BA7C1C64CE805AE6420E213876DBBA3CBCE9FDFA5` | `data/alfastrakhovanie/flat_screenshot.png` |
| `395607EFECC73A4CF0BC57E73A4980CAE018A9C1CA52238E4E2265974115E30F` | `data/alfastrakhovanie/house_description.txt` |
| `8C0D556577B04BB04879DC4F42FE6D32BF5AA17A1B1EA5B9C2BA4D3EBBEAB217` | `data/alfastrakhovanie/house_page.pdf` |
| `C5354212A3A56176E8D0612DC424D638018BEC873DDE1F1CF4E07CB01AD1E069` | `data/alfastrakhovanie/house_screenshot.png` |
| `C5B3814968D774A7A248B21A10B8422C52848DD8FC3C92F5C8B4CBDAF08CCB91` | `data/alfastrakhovanie/property_rules_2024-05-21.pdf` |
| `66B8584FEBC3616478157C5F78956D8475432EE3193F246E33D8B2437F86633A` | `data/alfastrakhovanie/source_urls.txt` |
| `213486D87333558627F6B826F9BC7B6E3E7DA2AC23816BF50F2D4D32639818B1` | `data/ingosstrakh/flat_description.txt` |
| `CE462A2EF9D9E86CA20246A1BC0514C5C273BFD75AC755CCD1C8F672293B8540` | `data/ingosstrakh/flat_page.pdf` |
| `58AEAD92EF0994490EE2C89CAD95710A9ADB9D683E8EEB57D75D430B97840691` | `data/ingosstrakh/flat_policy_offer.pdf` |
| `A2C404E07AFA3737A1E362CAEA3046A52606980CC560B130DE03EB2781304CB1` | `data/ingosstrakh/flat_screenshot.png` |
| `8BB3516FF6069A5263FD83568B69C31CFE2552443F1FBD0F084675C5AE87CCE5` | `data/ingosstrakh/house_description.txt` |
| `FBB8A0474432F69C6B347053BE4D582EEBEE7F76EF70BF82A5E07025907E42FE` | `data/ingosstrakh/house_page.pdf` |
| `89B7653EE8C4C5430DA834FD135B16D9B995CD72376C01F20AB406C393443C5F` | `data/ingosstrakh/house_screenshot.png` |
| `463CAEE2389E4DB6A4E16746F6F07576C0AA121875FFEA42A4F48C03816A6D47` | `data/ingosstrakh/property_rules_2024-01-21.pdf` |
| `33972C81C7628323782219A29DEB768E6D08418A1743743DD9FA379EFF636DF0` | `data/ingosstrakh/property_rules_2026-09-01.pdf` |
| `E85B1F20AF1219F739A5E9133341C7E1A8C9983A96AF3720070097A03355BA16` | `data/ingosstrakh/source_urls.txt` |
| `8C0E1D41D1971311992F5F35185534032ADAD5A38CC45E33B5E151F47754B550` | `data/reso/civil_liability_rules_2023-04-01.pdf` |
| `0D814E569F44F0C7BD3F7708CED214794E2297ADD5BD4AFE0428579A3DE84A43` | `data/reso/DOM text.txt` |
| `9ACD7362C68E1366FECF95AC659B7281271D7B0067CB511C4F0917EAB96A6457` | `data/reso/Kvartira text.txt` |
| `5969B1315C1919221D9682DE62A1B6E9B09FC3F6A2A42BC5E1335E7ACFA2DD87` | `data/reso/pravila-strakhovaniya-imushhestva-fizicheskikh-licz-08-12-2026.pdf` |
| `C268C3B845CDBECD20588C85D07AE47A1AD687B3E93E3F5B394460F696A52421` | `data/reso/property_fire_rules_2023-04-01.pdf` |
| `E0107F2CF6D8B5B68A40C266A6BCECB9EDEB295752FC407B5F94F11BD770DE70` | `data/reso/Reso dom.png` |
| `9CB1B9CFEB1BFBB683BF24EA08BE2E5701C9E53CFEC38DD6FFE48D119624064C` | `data/reso/Reso kvartira.png` |
| `8D28B4A2E3C0455F4AC37430D2495BBA9CB4AA838A04A36E794B75458FCAF0DC` | `data/reso/source_url.txt` |
| `0949A57F2377341A79093EA70ADF0464F7BFC930F3FBC0F8FC522FFA75A23662` | `data/reso/source_urls.txt` |
| `51E3753EFDA2A45723455345A51C4298E506A584F170238C2F3E33955CB2F060` | `data/reso/Страхование дач и домов в РЕСО-Гарантия.pdf` |
| `F585C6EFAD9130AB4763AFA3C70C97430622E041ECB38D41F2D53FB3ADACD26D` | `data/reso/Страхование квартиры онлайн – купить страховку в РЕСО-Гарантия.pdf` |
| `C42E538CFB7F2D9C7688616F4A65E83AD6251E9ED146EC5ECF6E08F79089262A` | `docs/task_reports/TASK_01_REPORT.md` |

После создания настоящего отчёта файл `docs/task_reports/TASK_02_1_REPORT.md` появился в `docs/` и пока не входил в эту таблицу.

## Итоговая структура проекта

```
PEm08_Insurance_Market_Analyzer/
├── backend/                 # код преподавателя (отслеживается Git)
├── desktop/
├── frontend/
├── data/                    # материалы TASK-01 (не в индексе)
│   ├── alfastrakhovanie/
│   ├── ingosstrakh/
│   └── reso/
├── docs/                    # отчёты (не в индексе)
│   └── task_reports/
├── .git/
├── .gitignore
├── README.md
├── docs.md
├── env.example.txt
├── history.json
├── requirements.txt
└── run.py
```

Конфликтов имён при развёртывании не возникло. Код преподавателя не редактировался.

## Состояние Git после операций

```
On branch master
Your branch is up to date with 'upstream/master'.

Untracked files:
  data/
  docs/

nothing added to commit but untracked files present
```

```
upstream	https://github.com/Toxap/pem08.git (fetch)
upstream	https://github.com/Toxap/pem08.git (push)
```

```
14e826d Initial commit
```

В удалённом репозитории преподавателя на момент `fetch` — один коммит. Локальные коммиты не создавались. Файлы в индекс не добавлялись.

## Лицензия исходного проекта

В репозитории нет отдельного файла `LICENSE`; в `README.md` указана **MIT License**.

## Ограничения и замечания для следующих задач

1. **`data/` и `docs/`** остаются неотслеживаемыми — это соответствует ограничению «не добавлять в индекс». Для версионирования учебных материалов потребуется отдельное разрешение и `git add`.
2. **Зависимости Python** не устанавливались; виртуальное окружение не создавалось.
3. **Python 3.14** — единственная зарегистрированная в `py` установка; в README преподавателя указан диапазон 3.9+. Совместимость с `requirements.txt` на следующем этапе нужно проверить отдельно.
4. Удалённый `upstream` указывает на репозиторий преподавателя; **не следует** выполнять `git push upstream` без явной необходимости.
5. GitHub CLI (`gh`) на машине не установлен; для клонирования использовался `git fetch`.

## Соблюдение ограничений TASK-02.1

| Ограничение | Соблюдено |
|---|---|
| Не удалять и не изменять материалы в `data/` | да (SHA-256 совпали) |
| Не изменять код преподавателя | да |
| Не устанавливать зависимости | да |
| Не создавать коммиты | да |
| Не публиковать на GitHub | да |
| Не добавлять файлы в индекс | да |