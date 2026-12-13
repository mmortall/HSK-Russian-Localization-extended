"""Render evidence-based social cards. Requires Pillow and Cyrillic-capable fonts."""
from pathlib import Path
import argparse, json, math, zipfile
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'docs/post-cards/content.json').read_text(encoding='utf-8'))
W, H, S = 1080, 1350, 2
BG, PANEL, INK, MUTED = '#0c141e', '#142330', '#f0f3f5', '#a8b8c5'
TEAL, AMBER, BLUE, ROSE = '#7ce5c0', '#f8ce81', '#a8bbff', '#efa7a1'
OUT = ROOT / 'docs/post-cards/png'
OUT.mkdir(parents=True, exist_ok=True)
font_roots = [Path('C:/Windows/Fonts'), Path('/usr/share/fonts/truetype/dejavu')]
def font_path(bold=False):
    for folder in font_roots:
        for name in (['segoeuib.ttf','DejaVuSans-Bold.ttf'] if bold else ['segoeui.ttf','DejaVuSans.ttf']):
            if (folder/name).exists(): return folder/name
    raise RuntimeError('Install Segoe UI or DejaVu Sans with Cyrillic glyphs')
FONTS = {}
def font(size, bold=False):
    key=(size,bold)
    if key not in FONTS: FONTS[key]=ImageFont.truetype(str(font_path(bold)), round(size*S))
    return FONTS[key]
class Card:
    def __init__(self,index,section,title,accent=TEAL,title_size=64):
        self.index,self.title,self.accent=index,title,accent
        self.im=Image.new('RGB',(W*S,H*S),BG)
        self.d=ImageDraw.Draw(self.im)
        # Quiet grid and accent corner keep text primary.
        for y in range(0,H*S,80*S): self.d.line([(0,y),(W*S,y)],fill='#0e1a26',width=1)
        self.rect((56,56,66,91),accent,r=3)
        self.text('HSK / RIMWORLD 1.7',84,54,23,bold=True,color=INK)
        self.text(section.upper(),58,111,20,color=accent,bold=True)
        self.text(title,56,164,title_size,bold=True,width=970,limit=360)
        self.d.line([(56*S,1240*S),(1024*S,1240*S)],fill='#2b3c4b',width=2)
        self.text('HSK RUSSIAN LOCALIZATION EXTENDED',56,1266,18,color=MUTED,limit=1330)
        self.text(f'{index:02d} / 10',933,1260,24,color=accent,bold=True,limit=1330)
        self.blocks=[]
    def rect(self,box,color=PANEL,r=22,outline=None):
        self.d.rounded_rectangle(tuple(round(v*S) for v in box),radius=r*S,fill=color,outline=outline,width=S)
    def width(self,text,size,bold=False): return self.d.textlength(text,font=font(size,bold))/S
    def lines(self,text,size,width,bold=False):
        result=[]
        for para in text.split('\n'):
            if not para: result.append(''); continue
            line=''
            for word in para.split():
                probe=(line+' '+word).strip()
                if self.width(probe,size,bold)>width and line:
                    result.append(line); line=word
                else: line=probe
                if self.width(line,size,bold)>width+1: raise ValueError(f'Unbreakable text: {line}')
            result.append(line)
        return result
    def text(self,text,x,y,size=32,color=INK,bold=False,width=968,limit=1230,leading=1.27):
        lines=self.lines(text,size,width,bold)
        for line in lines:
            self.d.text((round(x*S),round(y*S)),line,font=font(size,bold),fill=color,anchor='lt')
            y+=size*leading
        if y>limit+1: raise ValueError(f'Card {self.index} text exceeds {limit}: {text[:80]} -> {y}')
        return y
    def note(self,text,y=1158): self.text(text,58,y,24,color=MUTED,width=960,limit=1225)
    def number(self,n,x,y,size=110,color=None): return self.text(str(n),x,y,size,color=color or self.accent,bold=True)
    def source(self,name): self.text('Источник: '+name,58,1203,18,color=MUTED,limit=1235)
    def save(self,slug):
        path=OUT/f'{self.index:02d}-{slug}.png'
        self.im=self.im.resize((W,H),Image.Resampling.LANCZOS)
        meta=PngImagePlugin.PngInfo(); meta.add_text('Title',self.title.replace('\n',' ')); meta.add_text('Source','HSK Alpha comparison; docs/post-cards/content.json')
        self.im.save(path,pnginfo=meta,optimize=True)
        return path

def label(c,text,x,y,color=MUTED): c.text(text.upper(),x,y,20,color=color,bold=True)
def compare(c,example,y,height,small=False):
    c.rect((56,y,1024,y+height))
    label(c,example.get('mod',example.get('key','')),80,y+22,c.accent)
    cursor=y+61
    label(c,'Было',80,cursor,ROSE)
    cursor=c.text(example['before'],80,cursor+32,29 if small else 32,width=920,limit=y+height-12)
    cursor+=15
    label(c,'Стало',80,cursor,TEAL)
    c.text(example['after'],80,cursor+32,29 if small else 32,width=920,limit=y+height-12)

paths=[]
c=Card(1,'Перевод и исправления','HSK говорит\nпо-русски',title_size=76)
c.text('Отдельный аддон для HSK Alpha',58,365,31,color=MUTED)
c.rect((56,438,1024,728)); c.number('9 346',80,465,148)
c.text('записей переведено с английского',84,650,34)
for x,n,desc,col in [(56,'112','исправлений\nрусского текста',AMBER),(552,'4 271','правило\nсовместимости',BLUE)]:
 c.rect((x,760,x+472,1038)); c.number(n,x+27,789,82,col); c.text(desc,x+29,912,30,width=410)
c.note('Сравнение с официальной HSK Alpha d3e6faa251.\nЧисло правил не равно числу ошибок в запуске.',1100)
c.source('PDF, разделы 1–2'); paths.append(c.save('overview'))

c=Card(2,'Объём работы','Что именно\nпереведено')
c.rect((56,353,1024,560)); c.number('9 324',82,374,100); c.text('перевода в XML-файлах',440,399,34,width=540)
y=603
for n,desc in [('2 922','строки интерфейса'),('6 384','поля определений и элементы списков'),('18','строк рецептов Wooden Weapon Recycling')]:
 c.text(n,76,y,43,bold=True,color=TEAL,width=210); c.text(desc,298,y+5,29,width=695); y+=100
c.rect((56,938,1024,1070)); c.text('+ 17 поздних полей  +  5 правил фраз',80,965,32,bold=True,width=910)
c.note('Итого 9 346 записей; 7 081 уникальный исходный текст.\nОдинаковая фраза может встречаться в разных ключах.',1110)
c.source('REVIEW.md: What changed against Alpha'); paths.append(c.save('translation-counts'))

c=Card(3,'Исправления русского','112 исправлений.\nТри группы.',AMBER)
y=357
for n,title,desc in [('34','шаблона с параметрами','В них восстановлено 38 пропущенных подстановок.'),('39','других строк модов','28 — Rimatomics, 8 — Need Bar Overflow, 3 — шаблоны с названиями.'),('39','строк игры и дополнений','Замена применяется при совпадении ожидаемого исходного текста.')]:
 c.rect((56,y,1024,y+219)); c.number(n,80,y+32,88,AMBER)
 c.text(title,270,y+32,33,bold=True,width=715)
 c.text(desc,272,y+91,27,width=695,limit=y+210); y+=247
c.note('38 подстановок входят в 34 шаблона.\nЭто не дополнительные 38 исправленных строк.',1120)
c.source('PDF, разделы 1, 5 и 9'); paths.append(c.save('correction-counts'))

c=Card(4,'Было / стало','Английские строки —\nтеперь по-русски',title_size=60)
for y,e in zip([354,611,868],DATA['englishExamples']):
 compare(c,{'mod':e[0],'before':e[1],'after':e[2]},y,238,small=True)
c.note('Примеры реального текста из языковых файлов.',1144)
c.source('REVIEW.md; Languages/Russian'); paths.append(c.save('english-before-after'))

c=Card(5,'Было / стало','В подсказки\nвернулись значения',BLUE,title_size=62)
a=DATA['examples'][0]; b=DATA['examples'][1]
compare(c,{'mod':'Combat Extended · передача боеприпасов',**a},350,270)
c.text('Получатель {0} снова виден в команде.',80,641,27,color=MUTED,width=920)
compare(c,{'mod':'Core SK / Deep Storage · ограничение предмета',**b},702,340,small=True)
c.note('Возвращены имя получателя и название показателя.\nСмысл ограничения сохранён.',1107)
c.source('RATIONALE.ru.md: CE_GiveAmmoToThing; MaxSize'); paths.append(c.save('parameters-before-after'))

c=Card(6,'Было / стало','Считаются остановки,\nа не реакторы',AMBER,title_size=60)
e=DATA['examples'][3]
compare(c,{'mod':'Rimatomics · этап исследования',**e},368,430)
c.rect((56,837,1024,1078),color='#28283a')
c.text('Почему это важно',80,868,33,bold=True,color=AMBER)
c.text('Задание требует двух аварийных остановок.\nПрежняя формулировка меняла условие на остановку двух реакторов.',80,928,32,width=909,limit=1060)
c.note('Это исправление смысла, а не стилистическая правка.',1128)
c.source('RATIONALE.ru.md: ControlRodActuators2.label'); paths.append(c.save('reactor-before-after'))

c=Card(7,'Затронутые пакеты','Где добавлены\nпереводы',BLUE)
c.number('105',58,342,112,BLUE); c.text('пакетов с подтверждённой\nпривязкой строк',345,365,33,width=660)
y=555
for name,n in DATA['topPackages']:
 c.text(name,58,y,25,width=780); c.text(f'{n:,}'.replace(',',' '),905,y,28,bold=True,color=BLUE,width=119)
 c.rect((58,y+37,1022,y+42),color='#26394a',r=2)
 c.rect((58,y+37,58+964*n/1262,y+42),color=BLUE,r=2); y+=66
c.note('Показаны 8 крупнейших групп. Полный каталог — в PDF.\nЧасть записей не имеет однозначной привязки к пакету.',1114)
c.source('REVIEW.md: Package breakdown'); paths.append(c.save('affected-packages'))

c=Card(8,'Совместимость','4 271 правило\nдля загрузки перевода',BLUE,title_size=61)
y=365
for n,title,desc in [('3 989','записей для отсутствующих Def','Не применять перевод к отсутствующему контенту.'),('255','устаревших полей','Пропустить поля, которых больше нет в определении.'),('27','дублирующихся записей','Обработать повторные привязки перевода.')]:
 c.rect((56,y,1024,y+216)); c.number(n,78,y+24,75,BLUE)
 c.text(title,367,y+33,30,bold=True,width=625)
 c.text(desc,369,y+119,25,width=615,limit=y+210); y+=245
c.note('Это настроенные случаи совместимости.\nЧисло срабатываний зависит от состава модов.',1120)
c.source('Compatibility/DefInjectionRepairs.json'); paths.append(c.save('compatibility'))

c=Card(9,'Проверка в игре','Что проверено\nи что осталось',TEAL)
c.rect((56,356,1024,577)); c.number('685',80,381,108)
c.text('значений проверено\nв профиле со 183 модами',381,395,34,width=610)
c.text('RimWorld 1.7.5028 · отдельная копия профиля',58,607,28,color=MUTED)
c.rect((56,675,1024,858)); c.number('0',80,693,99)
c.text('общих ошибок загрузки, ошибок\nDefInjected и пропущенных keyed-строк',243,709,31,width=740)
c.rect((56,894,1024,1096),color='#2a2630')
c.text('В отчёте остаются',80,922,29,bold=True,color=AMBER)
c.text('406 предупреждений о числе аргументов\n89 keyed-значений, совпадающих с английским',80,975,29,width=910)
c.note('Результаты прежнего игрового теста.\nCI проверяет сборку и архив; игра в CI не запускается.',1120)
c.source('ADDON-VALIDATION.md'); paths.append(c.save('validation'))

c=Card(10,'Установка','Один аддон.\nГотовая DLL.',TEAL)
y=356
for n,title,desc in [('01','Распаковать ZIP','Папку аддона поместить в RimWorld/Mods.'),('02','Включить после переводимых модов','Требуется Harmony. Оставить одну копию аддона.'),('03','Выбрать русский и перезапустить','Файлы других модов остаются прежними.')]:
 c.text(n,58,y,54,bold=True,color=TEAL,width=115)
 c.text(title,190,y+3,32,bold=True,width=810)
 c.text(desc,190,y+57,28,width=790,limit=y+160); y+=181
c.rect((56,934,1024,1135)); c.text('Исходники, PDF и CI-сборки',80,961,31,bold=True)
c.text('github.com/mmortall/\nHSK-Russian-Localization-extended',80,1019,29,color=TEAL,width=905)
c.source('README.md; workflow hsk-russian-addon.yml'); paths.append(c.save('install'))

# Overview is a navigation/contact sheet, not a substitute for full-size review.
thumb_w,thumb_h=270,338
sheet=Image.new('RGB',(thumb_w*5,thumb_h*2),BG)
for i,path in enumerate(paths):
 thumb=Image.open(path).resize((thumb_w,thumb_h),Image.Resampling.LANCZOS)
 sheet.paste(thumb,((i%5)*thumb_w,(i//5)*thumb_h))
sheet.save(ROOT/'docs/post-cards/contact-sheet.jpg',quality=95,subsampling=0)
archive=ROOT/'docs/post-cards/HSK-Russian-Localization-extended-post-cards.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
 for path in paths: z.write(path,path.name)
print(f'Rendered {len(paths)} cards at {W}x{H}; {archive}')
