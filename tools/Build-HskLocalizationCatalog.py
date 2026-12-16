"""Build complete readable Markdown catalogs from addon data and audited English sources."""
from pathlib import Path
from collections import Counter, defaultdict
import json, re, html, hashlib
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/post-cards'
load=lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
ru_re=re.compile('[А-Яа-яЁё]')
def cell(value):
    if value is None: return 'Исходник не найден в английском реестре'
    return html.escape(str(value).replace('\\n','\n'),quote=False).replace('|','&#124;').replace('`','&#96;').replace('\r','').replace('\n','<br>')
def write(path,text):path.write_text(text.rstrip()+'\n',encoding='utf-8',newline='\n')
def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(cell(v) for v in row)+' |' for row in rows])+'\n\n'

source=load(OUT/'english-sources.json')
source['entries'].extend(load(OUT/'english-supplement.json')['entries'])
conn_file='Languages/Russian/DefInjected/RecipeDef/LocalHskConnMake.xml'
generated=load(OUT/'conn-generated.json')
source_map={(e['file'],e['key'],e['index']):e for e in source['entries']}
assert len(source_map)==len(source['entries']), 'Duplicate English source identity'
xml=[]
for p in sorted((ROOT/'Languages').rglob('*.xml')):
    for node in ET.parse(p).getroot():
        vals=[(None,node.text or '')] if not len(node) else [(i,n.text or '') for i,n in enumerate(node)]
        for index,rus in vals:
            path=p.relative_to(ROOT).as_posix()
            if path==conn_file:
                xml.append(dict(file=path,key=node.tag,index=index,before=generated[node.tag],after=rus,owner='doug.conn',type='RecipeDef',category='generated'))
                continue
            en=source_map[(path,node.tag,index)]
            record={'file':path,'key':node.tag,'index':index,'before':en['english'],'after':rus,'owner':en['owner'],'type':p.parent.name}
            if en['english'] is None:record['category']='missing'
            elif re.search('[A-Za-z]',en['english']) and not ru_re.search(en['english']) and ru_re.search(rus):record['category']='translation'
            elif not ru_re.search(rus):record['category']='nonCyrillic'
            else:record['category']='other'
            xml.append(record)
assert Counter(e['category'] for e in xml)=={'translation':9462,'missing':93,'generated':45,'nonCyrillic':105}
keyed=load(ROOT/'Compatibility/KeyedCorrections.json')
defs=load(ROOT/'Compatibility/DefCorrections.json')
late=load(ROOT/'Compatibility/LateStrings.json')
rules=load(ROOT/'Compatibility/ExistingRuleCorrections.json')
repairs=load(ROOT/'Compatibility/DefInjectionRepairs.json')
assert len(keyed)+len(defs)==272

reasons={}
for line in (ROOT/'docs/localization/1.7-ru/RATIONALE.ru.md').read_text(encoding='utf-8-sig').splitlines():
    cols=[x.strip() for x in line.split('|')[1:-1]]
    if len(cols)==4 and cols[0]!='Ключ':reasons[cols[0]]=cols[3]
manual={
'CaptureLower':'Используется имя захватываемой цели {0_label}; прежний шаблон ссылался на другой аргумент.',
'LandInExistingMap':'Добавлен передаваемый параметр {0} в подсказку выбора места посадки.',
'PawnsAreInfertile':'Первый персонаж передаётся как PAWN1, а не PAWN.',
'PawnsAreTooYoung':'Первый персонаж передаётся как PAWN1, а не PAWN.',
'LetterLabelShamblerAnimalsArrived':'Вид животного передаётся именованным аргументом ANIMALKIND_label, а не {0}.',
'LetterShamblerAnimalsArrived':'Исправлены именованные параметры описания прибывших животных.',
'CreatureWildness':'Название вида передаётся готовой строкой; шаблон исправлен под реальный аргумент.',
'CreatureTrainability':'Название вида передаётся готовой строкой; шаблон исправлен под реальный аргумент.',
'RoyalFavorOn':'Исправлен смысл выбора награды: персонаж соглашается получать благосклонность.',
'IsReservedBy':'Исправлен смысл: цель зарезервирована, а не обязательно уже используется.',
'CannotUseReason':'Аргумент передаётся как готовая причина недоступности; убрана неверная обработка как названия.',
'LoadIntoCaravanSome':'Используется короткая метка предмета labelShort вместо label.',
'LoadIntoCaravanCount':'Используется короткая метка предмета labelShort вместо label; количество сохранено.',
'EnterBuilding':'Используется короткая метка объекта 0_labelShort вместо общего аргумента 0.',
'FertilizeThing':'Используется метка объекта 0_label вместо общего аргумента 0.',
'ForceTargetToEquipApparel':'Команда относится к экипировке одежды, а не вооружению; используется короткая метка.',
'ReturnAllPermits_Desc':'Стоимость складывается из базовой цены и досрочного восстановления недоступных привилегий.',
'ReturnAllPermits_Confirm':'Уточнено, что досрочное восстановление недоступных привилегий увеличивает цену возврата.',
'IdeoBuildingMissingDesc':'Убрана лишняя точка после подстановки {4}; сама подстановка сохранена.',
'LetterTitleInheritance_AsReplacement':'Убрана запятая, ошибочно отделявшая подлежащее от сказуемого.',
'LetterTitleInheritance_NoEffectHigherTitle':'Убрана запятая, ошибочно отделявшая подлежащее от сказуемого.',
'PsylinkTooLowForGainAbility':'Добавлена запятая перед придаточным с «чтобы».',
'AllColonistsWithSkillHaveDisabledConstructingTip':'Параметр {1} — название работы, на которую назначают поселенца.',
'CommandCallRoyalAidFavorOption':'Исправлена форма количества дней; выбор падежа остаётся в шаблоне.',
}
def reason(record):
    key=record.get('Key',record.get('Path'))
    if record.get('RequiredMod')=='doug.conn' or key.startswith('CONN.'):
        if key=='CONN.CantGetOtherPassion':return 'Игра выводит сообщение, когда повысить интерес к навыкам уже нельзя.'
        if key.startswith('CONN.'):return 'Исправлена формулировка сообщения с сохранением подстановок.'
        if key.startswith('NeurotrainersClearer'):return 'Уточнено действие стирателя воспоминаний.'
        if key.startswith('CONN_Remove'):return 'Название в операции удаления согласовано с имплантом.'
        if key.startswith('CONN_hediff_'):return 'Уточнён русский текст в карточке здоровья.'
        return 'Уточнена формулировка характеристики импланта.'
    if key == 'BioMicrochips.description':
        return 'Переведён термин DNA microarrays и исправлены грамматические ошибки.'
    if record.get('RequiredMod') and key.endswith('.label'):
        return 'В русской локализации оставалась английская подпись.'
    if record.get('RequiredMod') == 'ceteam.combatextended':
        return 'При активном Combat Extended убрано упоминание ударов и меньшего веса.' if key == 'AlphaThrumboHorn.description' else 'При активном Combat Extended описание трофея больше не обещает боевое применение.'
    if key in reasons:return reasons[key]
    if key in manual:return manual[key]
    if key.startswith(('MessageBillValidation','MessageTransmuted','LetterSpeechCancelled','MessageCorpseEscaped','MessageMechanitor','MessagePlantDied','CaptureCreeper','MessageNeedRoyalTitle','MessageInsect')):
        return 'Исправлена ссылка на передаваемый объект или его метку. Точные прежние и новые параметры приведены в соседних столбцах.'
    return 'Исправлен текст или шаблон подстановки; точная замена приведена рядом.'

header='''# Все исправления локализации HSK Russian Localization Extended

Эта страница содержит **все 272 исправления русской локализации**, дополнительную смешанную подсказку, динамическое исправление подписи боеприпасов и **все 4 278 правил совместимости**. Каждая запись приведена здесь, без необходимости искать её в исходниках.

**Новые переводы английского → русского находятся отдельно: [полный список переводов](TRANSLATIONS.md).** Там перечислены все 9 484 перевода и отдельно 45 полей рецептов CONN и 196 остальных XML-записей, не включённых в эту цифру.

Каталог от 16 декабря 2026 года включает дополнения к исходному аудиту HSK Alpha `d3e6faa251`. Исходные моды не переписываются: аддон применяет замены в памяти при совпадении ожидаемого текста, файла и доступности поля. Переносы строк показаны как разрывы внутри ячейки; фигурные скобки и параметры сохранены.

## Содержание

- [94 исправления строк интерфейса](#keyed)
- [178 исправлений полей](#defs)
- [Смешанная подсказка и динамические подписи](#additional)
- [Правила для отсутствующих определений — 3 996](#inactive)
- [Устаревшие поля — 255](#obsolete)
- [Дублирующиеся привязки — 27](#duplicates)
- [136 исправлений привязок наследуемых типов](#inherited-types)
- [Механизм загрузки и проверки](#loading)
- [Карточки высокого разрешения](#cards)

'''
parts=[header,'<a id="keyed"></a>\n## 94 исправления строк интерфейса\n\n']
# Group by actual original file. Each replacement occurs exactly once.
for suffix in sorted({e['ArchiveSuffix'] for e in keyed}):
    group=[(i,e) for i,e in enumerate(keyed,1) if e['ArchiveSuffix']==suffix]
    parts.append('### '+suffix.replace('\\','/')+'\n\n')
    parts.append(table(['№','Ключ','Было','Стало','Почему'],[(f'K{i:03}',e['Key'],e['Previous'],e['Russian'],reason(e)) for i,e in group]))
parts.append('<a id="defs"></a>\n## 178 исправлений полей\n\n')
mod_names = {
    'doug.conn': 'Cybernetic Organism and Neural Network', None: 'Rimatomics', 'ceteam.combatextended': 'Combat Extended',
    'unlimitedhugs.allowtool': 'Allow Tool', 'skyarkhangel.hsk': 'Core SK',
    'dubwise.dubsbadhygiene': "Dubs Bad Hygiene",
}
groups=defaultdict(list)
for i,e in enumerate(defs,1):
    groups[mod_names[e.get('RequiredMod')],e['File']].append((f'D{i:03}',e['Path'],e['Previous'],e['Russian'],reason(e)))
for (mod,filename),rows in sorted(groups.items()):
    parts.append('### '+mod+' / '+filename+'\n\n')
    parts.append(table(['№','Поле','Было','Стало','Почему'],rows))
parts.append('<a id="additional"></a>\n## Дополнительные исправления\n\nСледующие случаи не прибавляются повторно к 272 заменам выше.\n\n')
mixed=[e for e in late if ru_re.search(e['English'])];assert len(mixed)==1
parts.append(table(['Где','Ключ / поле','Было','Стало','Почему'],[(e['Type'],e['Name']+'.'+e['Path'],e['English'],e['Russian'],'Завершён перевод смешанной англо-русской подсказки.') for e in mixed]))
ammo=next(e['after'] for e in xml if e['key']=='LocalHsk.GeneratedAmmoLabel')
parts.append(table(['Где','Было','Стало','Условие'],[('CombatExtended.LoadoutGenericDef / GenericAmmo-*.label','Любые боеприпасы для {название оружия}',ammo,'Заменяется только подпись с указанным русским префиксом; {0} получает название оружия. Это правило для генерируемого семейства, а не одна фиксированная строка.')]))

sections=[('inactive','Inactive','3 996 правил для отсутствующих определений','До: загрузчик пытается привязать перевод к определению. После: запись пропускается **только если** соответствующий Def действительно отсутствует. Наличие правила не означает, что оно сработало в текущем профиле. Имя Def — часть пути до первой точки.',''),('obsolete','ObsoleteFields','255 устаревших полей','До: загрузчик пытается применить перевод к старому пути. После: запись пропускается **только если** такого переводимого поля больше нет. В том числе здесь находится Mosquito.tools.head.label.',''),('duplicates','Duplicates','27 дублирующихся привязок','До: два пути могут указывать на одно поле. После: повтор удаляется только при наличии уже применённого непустого алиаса с тем же нормализованным путём.','AppliedAlias')]
for anchor,kind,title,desc,extra in sections:
    parts.append(f'<a id="{anchor}"></a>\n## {title}\n\n{desc}\n\n')
    groups=defaultdict(list)
    for i,e in enumerate(repairs[kind],1):groups[(e['Type'],e['File'])].append((i,e))
    for (typ,filename),rows in sorted(groups.items()):
        parts.append(f'### {typ} / {filename}\n\n')
        headers=['№','Путь перевода']+(['Def / условие'] if extra else [])+(['Нормализованное поле'] if kind=='Duplicates' else [])
        parts.append(table(headers,[(f'{kind[0]}{i:04}',e['Path'])+((e[extra],) if extra else ())+((e['FieldPath'],) if kind=='Duplicates' else ()) for i,e in rows]))
typed = [e for e in xml if e['file'] in {
    'Languages/Russian/DefInjected/AlienRace.ThingDef_AlienRace/LocalFullRussian.xml',
    'Languages/Russian/DefInjected/SeedsPlease.SeedDef/LocalFullRussian.xml'}]
assert len(typed) == 136
parts.append('<a id="inherited-types"></a>\n## 136 исправлений привязок наследуемых типов\n\n'
             'Проверка основного профиля выявила 128 полей семян и 8 полей рас, которые заменялись старыми переводами дочерних типов. '
             'Записи перенесены из `ThingDef` в точные типы определений. Формулировки сохранены. '
             'Это исправление загрузки уже перечисленных переводов; оно не увеличивает число переведённых строк и не входит в 4 278 правил JSON выше.\n\n')
parts.append(table(['Ключ', 'Было: тип', 'Стало: тип'],
                   [(e['key'], 'ThingDef', e['type']) for e in typed]))
parts.append('''<a id="loading"></a>
## Механизм загрузки и проверки

| Изменение | Без аддона | С аддоном |
| --- | --- | --- |
| Корректирующие замены | Используется исходный русский текст | Проверяются ключ, файл и прежний текст; при несовпадении замена пропускается |
| Переносы строк в проверках | JSON может содержать буквальное `\\n`, а движок уже развернул его в перенос | Проверяемые и новые строки нормализуются тем же способом |
| Поздние определения | XML-перевода может ещё не быть при первоначальной загрузке | Перевод поздних полей применяется после создания определений и только при совпадении английского текста |
| Генерируемые определения | Описания покрытий, категорий клавиш и боеприпасов могут появиться на английском | Динамические шаблоны переведены; сами пары перечислены на странице переводов |
| Кэш подписей | После поздних замен могли оставаться старые подписи | После применённых поздних переводов кэш подписей очищается |

Прежний изолированный тест: RimWorld 1.7.5028, 183 мода, 685 проверенных значений. Отчёт: 0 общих ошибок загрузки, 0 ошибок DefInjected и 0 отсутствующих keyed-переводов. Остаются 406 предупреждений о числе аргументов и 89 keyed-значений, совпадающих с английскими. Это не заявление о проверке всех комбинаций модов. CI проверяет сборку и упаковку, а не запускает игру.

<a id="cards"></a>
## Карточки для поста

Карточки отражают предыдущий выпуск. Актуальные цифры приведены в каталоге выше. Пять самостоятельных PNG **3200 × 2400**. Каждая картинка читается отдельно; общий обзор служит только навигацией.

[Скачать все PNG одним ZIP](HSK-Russian-Localization-extended-post-cards.zip) · [Текст поста](POST.ru.md)

| Картинка | Содержание |
| --- | --- |
| [01 — Итоги и пакеты](png/01-summary.png) | Объём переводов, группы исправлений, крупнейшие пакеты |
| [02 — Переводы](png/02-translations.png) | Двенадцать отдельных примеров английский → русский |
| [03 — Смысловые ошибки](png/03-meaning.png) | Восемь разных замен, включая условие аварийных остановок |
| [04 — Параметры](png/04-parameters.png) | Восемь других примеров пропущенных или неправильных подстановок |
| [05 — Совместимость и проверка](png/05-validation.png) | Правила загрузки, реальные результаты теста, оставшиеся предупреждения, установка |

PDF не менялся. Исходники карточек: `content.json`, `examples.json`, `../../tools/Render-HskPostCards.py`. Скрипт построения этого каталога: `../../tools/Build-HskLocalizationCatalog.py`. Все переводы и правила сверены с файлами аддона; отчёт проверки — `validation.json`.
''')
write(OUT/'README.md',''.join(parts))

# Translation page: all pairs, no summaries in place of actual rows.
parts=['''# Полный список переводов английский → русский

[Все исправления русского текста и совместимости](README.md) · [PDF](../localization/1.7-ru/hsk-russian-localization-1.7-dark.pdf)

**9 484 перевода**: 9 462 записи XML, 17 поздних полей и 5 правил генерации фраз. Каждая пара ниже содержит исходный английский текст, итоговый русский и точный ключ. Уникальных английских исходных строк — 7 209; одинаковые фразы в разных ключах не объединяются.

Помимо 45 полей рецептов CONN в конце приведены ещё 198 XML-записей: 105 без кириллицы в результате и 93 без английского исходника в сохранённом реестре. Они не объявляются новыми переводами и не входят в 9 484. Вложенные элементы списков имеют индекс, начиная с нуля.

Английские строки из аудита HSK дополнены 140 записями из XML модов, шаблонов заданий и кода CONN. Сопоставление учитывает файл, ключ и индекс. Путь в заголовке — место русского текста в аддоне; пакет указан для записи, если атрибуция известна. «Пакет не определён» означает отсутствие подтверждённой атрибуции в реестре, а не отсутствие перевода.

## Навигация

- [Пары из XML (9 462)](#xml)
- [17 поздних полей](#late)
- [5 правил фраз](#rules)
- [Динамические шаблоны](#generated)
- [105 записей без кириллицы](#symbols)
- [93 записи без найденного английского исходника](#unresolved)

<a id="xml"></a>
## 9 462 перевод из XML

''']
package_names={}
for line in (ROOT/'docs/localization/1.7-ru/REVIEW.md').read_text(encoding='utf-8-sig').splitlines():
    cols=[x.strip() for x in line.split('|')[1:-1]]
    if len(cols)==3 and cols[1].startswith('`'):package_names[cols[1].strip('`')]=cols[0]
for category in ['translation','generated','nonCyrillic','missing']:
    if category=='generated':parts.append('## 45 полей рецептов CONN\n\nСлева приведены автоматически созданные строки из теста HSK с русскими названиями предметов. В описаниях показан текст до списка продуктов.\n\n')
    if category=='nonCyrillic':parts.append('<a id="symbols"></a>\n## Остальные XML-записи: 105 без кириллицы\n\nИмена, символы, единицы и другие записи без кириллицы. Не посчитаны новыми русскими переводами.\n\n')
    if category=='missing':parts.append('<a id="unresolved"></a>\n## Остальные XML-записи: 93 без английского исходника\n\nПрежний английский текст не был найден в сохранённом реестре. Он не выдумывается. Итоговый русский и путь доступны для проверки.\n\n')
    groups=defaultdict(list)
    for e in xml:
        if e['category']==category:groups[e['file']].append(e)
    for file,rows in sorted(groups.items()):
        parts.append('### '+file+'\n\n')
        items=[]
        for e in rows:
            key=e['key']+(f' [li {e["index"]}]' if e['index'] is not None else '')
            owner=package_names.get(e['owner']) or (e['owner'] if e['owner'] and '.' in e['owner'] and e['owner'] not in {e['type'],'current.game.defs'} else 'Пакет не определён')
            items.append((key,owner,e['before'],e['after']))
        parts.append(table(['Ключ / элемент списка','Пакет','Было','Стало'],items))
    if category=='translation':
        parts.append('<a id="late"></a>\n## 17 переводов поздних полей\n\n')
        pure=[e for e in late if not ru_re.search(e['English'])];assert len(pure)==17
        parts.append(table(['Тип / определение / поле','Было','Стало'],[(e['Type']+' / '+e['Name']+'.'+e['Path'],e['English'],e['Russian']) for e in pure]))
        parts.append('<a id="rules"></a>\n## 5 переводов правил генерации фраз\n\n')
        parts.append(table(['Тип / файл / правило','Было','Стало'],[(e['Type']+' / '+e['File']+' / '+e['Path'],e['Previous'],e['Russian']) for e in rules]))
        parts.append('''<a id="generated"></a>
## Динамические шаблоны

Эти шаблоны используют уже перечисленные XML-ключи `LocalHsk.Generated*`; их не следует прибавлять к статистике повторно. Число игровых объектов, созданных по шаблону, зависит от сборки. Аргумент в фигурных скобках — переменная, а не буквальный игровой текст.

''')
        parts.append(table(['Где / ключ','Было','Стало'],[
            ('ThingDef: каркасы покрытий / LocalHsk.GeneratedTerrainFrame','Terrain building in progress.','Идёт строительство покрытия.'),
            ('KeyBindingCategoryDef: Architect_* / LocalHsk.GeneratedArchitectKeyBindings','Key bindings for the "{раздел}" section of the Architect menu','Клавиши раздела «{0}» в меню «Проекты»'),
            ('CombatExtended.LoadoutGenericDef: GenericAmmo-* / LocalHsk.GeneratedAmmoDescription','Generic Loadout ammo for {оружие}. Intended for generic collection of ammo for given gun.','Универсальный набор боеприпасов ({0}).')]))
write(OUT/'TRANSLATIONS.md',''.join(parts))
# Machine-readable records for rendering and completeness checks; current Russian is always rescanned.
write(OUT/'catalog.json',json.dumps({'xml':xml,'correctedKeyed':[dict(e,Reason=reason(e)) for e in keyed],'correctedDefinitions':[dict(e,Reason=reason(e)) for e in defs]},ensure_ascii=False,separators=(',',':'))+'\n')
for name in ['README.md','TRANSLATIONS.md']:
    p=OUT/name
    assert p.stat().st_size<2_000_000,(name,p.stat().st_size)
    print(name,p.stat().st_size,'bytes')
print('Complete: 272 Russian corrections, 4278 compatibility cases, 9484 translations, 45 generated recipe fields, 198 other XML entries')
