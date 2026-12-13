"""Render five dense, native-resolution post images from audited localization catalogs."""
from pathlib import Path
import json, zipfile
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/post-cards'; PNG=OUT/'png'; PNG.mkdir(exist_ok=True)
DATA=json.loads((OUT/'content.json').read_text(encoding='utf-8'))
EXAMPLES=json.loads((OUT/'examples.json').read_text(encoding='utf-8'))
W,H=3200,2400
BG,PANEL,INK,MUTED='#0c141e','#142330','#f0f3f5','#afbfcb'
TEAL,AMBER,BLUE,ROSE='#7ce5c0','#f8ce81','#a8bbff','#efa7a1'
FONTS={}; BLOCKS=[]
def font(size,bold=False):
    key=size,bold
    if key not in FONTS:
        names=['segoeuib.ttf','DejaVuSans-Bold.ttf'] if bold else ['segoeui.ttf','DejaVuSans.ttf']
        paths=[Path(root)/n for root in ['C:/Windows/Fonts','/usr/share/fonts/truetype/dejavu'] for n in names]
        path=next((p for p in paths if p.exists()),None)
        if path is None:raise RuntimeError('Install Segoe UI or DejaVu Sans with Cyrillic glyphs')
        FONTS[key]=ImageFont.truetype(str(path),size)
    return FONTS[key]
class Page:
    def __init__(self,index,title,subtitle,color=TEAL):
        self.index,self.color,self.title=index,color,title
        self.im=Image.new('RGB',(W,H),BG); self.d=ImageDraw.Draw(self.im)
        for y in range(0,H,120):self.d.line((0,y,W,y),fill='#0f1b27',width=1)
        self.rect((80,67,92,112),color,4)
        self.text('HSK RUSSIAN LOCALIZATION EXTENDED  /  RIMWORLD 1.7',116,67,32,bold=True)
        self.text(title,80,147,90,bold=True,width=3040,limit=267)
        self.text(subtitle,84,274,34,color=MUTED,width=3032,limit=330)
        self.d.line((80,2304,3120,2304),fill='#304150',width=2)
        self.text('github.com/mmortall/HSK-Russian-Localization-extended',82,2338,27,color=MUTED,limit=2384)
        self.text(f'{index:02} / 05',2950,2329,34,bold=True,color=color,width=170,limit=2384)
    def rect(self,box,color=PANEL,r=24):self.d.rounded_rectangle(box,radius=r,fill=color)
    def line(self,box,color='#304150',width=2):self.d.line(box,fill=color,width=width)
    def wrap(self,text,size,width,bold=False):
        lines=[]
        for para in str(text).replace('\\n','\n').split('\n'):
            if not para:lines.append('');continue
            line=''
            for word in para.split():
                candidate=(line+' '+word).strip()
                if self.d.textlength(candidate,font=font(size,bold))>width and line:lines.append(line);line=word
                else:line=candidate
                # Long technical identifiers can break at punctuation in metadata only.
                if self.d.textlength(line,font=font(size,bold))>width:
                    if size>30:raise ValueError(f'Unbreakable text on page {self.index}: {line}')
                    segment=''
                    for char in line:
                        if self.d.textlength(segment+char,font=font(size,bold))>width:lines.append(segment);segment=''
                        segment+=char
                    line=segment
            lines.append(line)
        return lines
    def text(self,text,x,y,size=38,color=INK,bold=False,width=3000,limit=2285,leading=1.2):
        start=y;lines=self.wrap(text,size,width,bold)
        for line in lines:
            self.d.text((x,y),line,font=font(size,bold),fill=color,anchor='lt');y+=size*leading
        if y>limit:raise ValueError(f'Page {self.index} block exceeds {limit}: {str(text)[:75]} ({y})')
        BLOCKS.append({'page':self.index,'text':str(text),'x':x,'y':start,'width':width,'fontSize':size,'endY':y})
        return y
    def save(self,name):
        path=PNG/name;meta=PngImagePlugin.PngInfo();meta.add_text('Title',self.title);meta.add_text('Source','Full catalogs: docs/post-cards/README.md and TRANSLATIONS.md')
        self.im.save(path,optimize=True,pnginfo=meta);return path

def compare(p,e,x,y,w,h,body=38):
    p.rect((x,y,x+w,y+h));pad=30
    p.text(e['mod'],x+pad,y+24,31,color=p.color,bold=True,width=w-2*pad,limit=y+70)
    p.text(e['key'],x+pad,y+72,26,color=MUTED,width=w-2*pad,limit=y+135)
    mid=x+w/2;col=w/2-2*pad
    p.text('БЫЛО',x+pad,y+135,25,color=ROSE,bold=True,width=col,limit=y+174)
    p.text('СТАЛО',mid+pad,y+135,25,color=TEAL,bold=True,width=col,limit=y+174)
    p.line((mid,y+135,mid,y+h-104))
    limit=y+h-105 if e['why'] else y+h-28
    size=body
    while True:
        before=p.wrap(e['before'].strip(),size,col)
        after=p.wrap(e['after'].strip(),size,col)
        if y+184+max(len(before),len(after))*size*1.17<=limit:break
        size-=1
        if size<32:raise ValueError(f'Example too long: {e["key"]}')
    p.text(e['before'].strip(),x+pad,y+184,size,width=col,limit=limit,leading=1.17)
    p.text(e['after'].strip(),mid+pad,y+184,size,width=col,limit=limit,leading=1.17)
    if e['why']:
        p.line((x+pad,y+h-91,x+w-pad,y+h-91))
        p.text(e['why'],x+pad,y+h-72,27,color=MUTED,width=w-2*pad,limit=y+h-8,leading=1.1)

def sample_page(index,title,subtitle,group,columns,color):
    p=Page(index,title,subtitle,color)
    gap=36;w=(3040-(columns-1)*gap)//columns;h=448
    for i,e in enumerate(EXAMPLES[group]):
        compare(p,e,80+(i%columns)*(w+gap),354+(i//columns)*478,w,h,body=36 if columns==3 else 40)
    destination='TRANSLATIONS.md' if group=='english' else 'README.md'
    p.text('Полный список «было → стало» с местом изменения: docs/post-cards/'+destination,84,2253,27,color=MUTED,width=3020,limit=2290)
    return p

paths=[]
p=Page(1,'Что изменено в русском переводе HSK','Сравнение с официальной HSK Alpha d3e6faa251. Записи считаются отдельно от уникальных фраз.')
metrics=[('9 346','переводов с английского',TEAL),('112','исправлений русского текста',AMBER),('38','возвращённых подстановок',BLUE),('105','пакетов с атрибуцией строк',BLUE)]
for i,(number,title,col) in enumerate(metrics):
    x=80+i*770;p.rect((x,366,x+730,676));p.text(number,x+30,394,127,color=col,bold=True,width=675,limit=560)
    p.text(title,x+32,568,39,width=665,limit=663)
p.rect((80,730,1570,2223));p.rect((1606,730,3120,2223))
p.text('Состав новых переводов',116,772,53,bold=True,width=1410)
y=883
for n,desc in [('2 922','строки интерфейса'),('6 384','поля определений и элементы списков'),('18','рецепты Wooden Weapon Recycling'),('17','поля, создаваемые поздно'),('5','правила генерации фраз')]:
    p.text(n,118,y,59,color=TEAL,bold=True,width=235);p.text(desc,390,y+8,37,width=1110,limit=y+106);y+=119
p.text('7 081 уникальная английская строка.\nОдна фраза может использоваться в разных ключах.',118,1491,35,color=MUTED,width=1380)
p.line((116,1610,1530,1610))
p.text('Группы исправлений русского',118,1654,48,bold=True,width=1370)
for y,n,desc in [(1764,'34','шаблона с пропущенными параметрами'),(1884,'39','других строк модов'),(2004,'39','строк игры и дополнений')]:
    p.text(n,120,y,60,color=AMBER,bold=True,width=190);p.text(desc,325,y+11,38,width=1190,limit=y+106)
p.text('Число подстановок входит в группу шаблонов;\nего не следует прибавлять к числу исправленных строк.',120,2130,29,color=MUTED,width=1380,limit=2215)
p.text('Крупнейшие группы переводов',1644,772,49,bold=True,width=1425)
y=885
for name,n in DATA['topPackages']:
    p.text(name,1648,y,36,width=1190);p.text(str(n),2910,y-1,39,color=BLUE,bold=True,width=165)
    p.rect((1648,y+62,3077,y+72),'#2d4051',4);p.rect((1648,y+62,1648+1429*n/1262,y+72),BLUE,4);y+=137
p.text('Это пакеты игры, DLC и модов с подтверждённой\nпривязкой части строк. Не все записи атрибутированы.',1648,2057,34,color=MUTED,width=1400,limit=2200)
p.text('Полный перечень правок: docs/post-cards/README.md  ·  Все переводы: TRANSLATIONS.md',84,2253,27,color=MUTED,width=3020,limit=2290)
paths.append(p.save('01-summary.png'))

p=sample_page(2,'Новые переводы: английский → русский','Двенадцать разных записей из действующих языковых файлов. Значения и параметры сохранены.','english',3,TEAL)
paths.append(p.save('02-translations.png'))
p=sample_page(3,'Исправления смысла, названий и грамматики','Условие задания, название оружия, предмет исследования, согласование и смысл команды.','meaning',2,AMBER)
paths.append(p.save('03-meaning.png'))
p=sample_page(4,'Исправления пропущенных и неверных параметров','Ещё восемь примеров: получатель, показатель, мощность, состояние системы, персонаж и вид животного.','parameters',2,BLUE)
paths.append(p.save('04-parameters.png'))

p=Page(5,'Совместимость, проверка и установка','Правила ниже — настроенные случаи обработки перевода. Их число не равно числу ошибок в одном запуске.',BLUE)
p.rect((80,354,1570,2223));p.rect((1606,354,3120,2223))
p.text('4 271 правило совместимости',118,402,60,bold=True,color=BLUE,width=1390)
y=535
for n,title,desc in [('3 989','записей для отсутствующих определений','Перевод пропускается, только если нужного Def действительно нет.'),('255','устаревших полей','Пропускается путь, который больше не ведёт к переводимому полю.'),('27','дублирующихся привязок','Удаляется повтор с уже применённым алиасом того же поля.')]:
    p.text(n,120,y,85,color=BLUE,bold=True,width=305)
    p.text(title,470,y+4,39,bold=True,width=1030,limit=y+113)
    p.text(desc,470,y+115,35,color=MUTED,width=1015,limit=y+260);y+=325
p.line((118,1556,1527,1556))
p.text('Как защищены чужие переводы',120,1606,48,bold=True,width=1360)
p.text('Перед заменой проверяются ключ, файл и прежний текст.\nЕсли версия или строка уже отличаются, замена пропускается.\nОригинальные файлы модов остаются на месте.',120,1698,38,width=1360,limit=1940)
p.text('Полный реестр всех путей и условий:\ndocs/post-cards/README.md',120,2020,34,color=TEAL,width=1360,limit=2180)
p.text('Результат изолированного игрового теста',1648,402,46,bold=True,width=1408)
p.text('685',1648,500,104,bold=True,color=TEAL,width=400)
p.text('проверенных значений',2047,532,39,width=1010)
p.text('183',1648,651,104,bold=True,color=TEAL,width=400)
p.text('мода в тестовом профиле',2047,683,39,width=1010)
p.text('RimWorld 1.7.5028 · отдельная копия профиля',1650,807,35,color=MUTED,width=1390)
p.rect((1648,912,3077,1145),'#183330')
p.text('0',1678,944,98,bold=True,color=TEAL,width=170)
p.text('общих ошибок загрузки, ошибок DefInjected\nи отсутствующих keyed-переводов',1861,964,37,width=1165,limit=1126)
p.rect((1648,1190,3077,1450),'#2a2630')
p.text('Оставшиеся предупреждения в отчёте',1680,1221,37,bold=True,color=AMBER,width=1340)
p.text('406 — о числе аргументов\n89 — keyed-значения, совпадающие с английским',1680,1302,35,width=1335,limit=1433)
p.text('Установить готовый ZIP',1648,1515,46,bold=True,width=1390)
p.text('1. Распаковать папку аддона в RimWorld/Mods.\n2. Включить после переводимых модов; требуется Harmony.\n3. Выбрать русский язык и перезапустить игру.',1650,1610,38,width=1390,limit=1900)
p.text('DLL уже внутри архива. CI собирает и проверяет ZIP,\nно не запускает игру. Приведены результаты прежнего\nтеста; все сочетания дополнительных модов не проверены.',1650,1985,34,color=MUTED,width=1390,limit=2200)
p.text('Источники: Compatibility/*.json  ·  ADDON-VALIDATION.md  ·  README.md',84,2253,27,color=MUTED,width=3020,limit=2290)
paths.append(p.save('05-validation.png'))

allkeys=[e['key'] for group in EXAMPLES.values() for e in group]
assert len(allkeys)==len(set(allkeys))==28
# Small overview is explicitly not a publishing asset.
thumb_w,thumb_h=640,480
sheet=Image.new('RGB',(thumb_w*3,thumb_h*2),BG)
for i,path in enumerate(paths):sheet.paste(Image.open(path).resize((thumb_w,thumb_h),Image.Resampling.LANCZOS),((i%3)*thumb_w,(i//3)*thumb_h))
ImageDraw.Draw(sheet).text((1320,560),'PREVIEW ONLY\nUse separate 3200 x 2400 PNGs',font=font(24,True),fill=MUTED)
sheet.save(OUT/'contact-sheet.jpg',quality=95,subsampling=0)
archive=OUT/'HSK-Russian-Localization-extended-post-cards.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for path in paths:z.write(path,path.name)
(OUT/'layout-check.json').write_text(json.dumps({'resolution':[W,H],'images':[p.name for p in paths],'uniqueExampleKeys':allkeys,'minimumExampleBodyFont':32,'blocks':BLOCKS},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Rendered five native 3200x2400 images; 28 unique examples; ZIP ready')
