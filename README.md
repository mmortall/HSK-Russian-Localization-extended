# HSK Russian Localization Extended

[![Build addon](https://github.com/mmortall/HSK-Russian-Localization-extended/actions/workflows/hsk-russian-addon.yml/badge.svg)](https://github.com/mmortall/HSK-Russian-Localization-extended/actions/workflows/hsk-russian-addon.yml)

Standalone Russian translation addon for **HSK Alpha / RimWorld 1.7**. Русский перевод и исправления локализации для HSK Alpha / RimWorld 1.7.

[Полный список исправлений и карточки для поста](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/post-cards/README.md) · [Все переводы: было → стало](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/post-cards/TRANSLATIONS.md)

## Русский

Аддон дополняет недостающий русский перевод и исправляет ошибки существующей локализации: неверный смысл, пропущенные параметры и некорректные поля перевода. Файлы других модов не заменяются. Корректирующие замены проверяют исходный текст перед применением.

При активном Combat Extended аддон также исправляет описания рогов трумбо и альфа-трумбо, бивней слона и мастодонта.

### Объём изменений

По каталогу аддона от 15 декабря 2026 года

| Изменение | Количество |
| --- | ---: |
| Переводы с английского на русский | 9 483 записи |
| Исправления русской локализации, включая пропущенные переводы | 223 |
| Восстановленные подстановки в 34 шаблонах | 38 |
| Поля рецептов CONN с исправленным склонением и регистром | 36 |
| Правила совместимости | 4 278 |

Переводы включают отдельные элементы списков и повторяющиеся фразы; уникальных английских исходных строк — 7 208. Правила совместимости — настроенные случаи, а не число ошибок за один запуск. Все пары «было → стало» и обоснования доступны по ссылкам выше.

### Скачать и установить

1. Откройте [последний готовый релиз](https://github.com/mmortall/HSK-Russian-Localization-extended/releases/latest).
2. В **Assets** скачайте `HSK-Russian-Addon-<commit>.zip`. Рядом доступен файл SHA-256. Выбирайте архив аддона, а не автоматически добавленный GitHub архив исходников.
3. Распакуйте ZIP в `RimWorld/Mods`. Папка `Local-HSK-Russian-Supplement` должна находиться непосредственно внутри `Mods`.
4. Включите **HSK Russian Localization Extended** и поставьте его последним в списке загрузки, после остальных модов и переводов. Требуется Harmony. Выберите русский язык и перезапустите игру.

Для скачивания из приватного репозитория войдите в GitHub под аккаунтом с доступом.

Готовый ZIP содержит DLL; компилировать её для установки не нужно. Package ID остаётся `local.hsk.russian.supplement`: при переходе со старого аддона замените его папку и не включайте обе копии одновременно.

[PDF: изменения относительно исходной HSK Alpha](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/hsk-russian-localization-1.7-dark.pdf) · [Подробный обзор](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/REVIEW.md) · [Обоснование исправлений](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/RATIONALE.ru.md)

Переводы и код совместимости перенесены из [нашей HSK-ветки](https://github.com/mmortall/Hardcore-SK/tree/c1e7b557b766ab246662bf3818816c998a314f7b/Mods/Local-HSK-Russian-Supplement). PDF сохранён без изменений: это отчёт о локализации, а не описание нового репозитория и CI. Life Lessons, Settlement Threats и игровые механики Wooden Weapon Recycling распространяются отдельно.

### Проверка

В основном профиле с 183 модами проверены 9650 значений: 9615 совпали после нормализации переносов строк, 35 описаний рецептов получили ожидаемый список продуктов. Исправлены 136 привязок перевода; новых сообщений ERROR относительно проверки без аддона не обнаружено. [Результаты, известные ошибки сборки и ограничения](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/MAIN-PROFILE-2026-12-13.md). [Кросс-ревью Astra 6.3](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/ASTRA-CROSS-REVIEW-2026-12-13.md).

В исходном изолированном профиле RimWorld 1.7.5028 с 183 модами прошли 685 проверок текстов. Отчёт не содержит общих ошибок загрузки, DefInjected и отсутствующих keyed-переводов; в нём остаются 406 предупреждений о числе аргументов и 89 keyed-значений, совпадающих с английскими. [Полный отчёт и ограничения](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/ADDON-VALIDATION.md).

DLL собирается для .NET 10; игровой тест относится к указанному профилю RimWorld 1.7.5028.

CI компилирует DLL и проверяет архив: ревизию исходников, SHA-256 каждого файла, XML/JSON и отсутствие DLL зависимостей. CI не запускает игру. Перенос в новый репозиторий не является новым игровым тестированием.

## English

This standalone addon fills missing Russian translations and fixes translation errors, missing string parameters and invalid translation fields for HSK Alpha / RimWorld 1.7. It applies corrections at load time without replacing other mods' files. Corrective replacements check the original text before applying.

With Combat Extended active, the addon also corrects the descriptions of both thrumbo horns and the elephant and mastodon tusks.

### Change summary

Based on the December 15, 2026 addon catalog

| Change | Count |
| --- | ---: |
| English-to-Russian translations | 9,483 entries |
| Russian localization corrections, including untranslated text | 223 |
| Restored placeholders across 34 templates | 38 |
| CONN recipe fields with corrected grammar and capitalization | 36 |
| Compatibility rules | 4,278 |

Translation counts include list elements and repeated text, representing 7,208 unique English source strings. Compatibility counts describe configured cases, not errors observed in one run. Full before/after catalogs are linked above.

### Download and install

Open the [latest ready-to-install release](https://github.com/mmortall/HSK-Russian-Localization-extended/releases/latest). Download `HSK-Russian-Addon-<commit>.zip` from **Assets**, not the GitHub-generated source archive. Extract it directly into `RimWorld/Mods`. The SHA-256 file is alongside the ZIP. The `Local-HSK-Russian-Supplement` directory must sit directly inside `Mods`. CI artifacts remain available for 30 days as an alternative. Private repository downloads require a GitHub account with access.

Place **HSK Russian Localization Extended** last in the load order, after other mods and translations. Keep Harmony enabled, select Russian and restart. The ZIP includes the compiled DLL. The package ID remains `local.hsk.russian.supplement`; replace the old addon directory and keep only one copy enabled.

The linked Russian PDF compares localization against the original HSK Alpha. It is unchanged from the source fork and does not describe this repository migration or CI. The earlier isolated game run checked 685 values in a 183-mod profile; remaining warnings and scope limits are documented in the validation report. The DLL targets .NET 10. CI validates compilation and packaging, not gameplay or every optional mod combination.

The main default 183-mod profile was also tested: 9,650 effective text checks, 136 corrected subtype bindings and no additional ERROR messages compared with the addon-disabled startup baseline. [Results and limits](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/MAIN-PROFILE-2026-12-13.md). [Astra 6.3 cross-review](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/localization/1.7-ru/ASTRA-CROSS-REVIEW-2026-12-13.md).

## Build

Run these commands from a clone of this repository; the installation ZIP does not include build tools. PowerShell 7 and .NET SDK 10 are required. No game installation or Steam credentials are needed for reference-assembly builds:

```powershell
./tools/Build-HskRussianAddon.ps1 -UseReferenceAssemblies -OutputDirectory ./artifacts
```

The build pins `Krafs.Rimworld.Ref` 1.7.5028 and `Lib.Harmony` 3.0.0-rc.7, matching the Harmony version used by the source HSK branch. Neither dependency DLL is bundled. You can instead compile against a local RimWorld 1.7 installation by omitting `-UseReferenceAssemblies` and passing `-RimWorldRoot` if needed. `-BuildRoot` selects temporary build storage.

To verify an archive from a clean revision:

```powershell
./tools/Test-HskRussianAddon.ps1 -Archive ./artifacts/HSK-Russian-Addon-<commit>.zip -ExpectedRevision <full-commit-sha>
```

A dirty source tree produces a `-working` ZIP and is rejected by clean-revision validation. Keep output outside the checkout for clean CI builds, or use the ignored `artifacts` directory.

## Continuous integration

The default branch is `main`; `master` is also supported by the workflow if used. Every push to either branch, every pull request and manual **Run workflow** compiles the addon, verifies the ZIP and uploads ZIP plus SHA-256 as an artifact. Successful push or manual runs on `main` or `master` also publish the verified ZIP and SHA-256 in GitHub Releases. Each source commit gets its own `build-<commit>` tag; reruns update the same assets. Pull requests retain build artifacts but never publish releases. CI does not modify branches. The repository is independent of the full HSK checkout.

## Credits and provenance

See [CREDITS.md](CREDITS.md) and [import provenance](https://github.com/mmortall/HSK-Russian-Localization-extended/blob/main/docs/import-provenance.json). Original game/mod authors and translators retain their rights; no new blanket license is asserted for third-party material. This is a community addon, not an official Ludeon or HardcoreSK release.
