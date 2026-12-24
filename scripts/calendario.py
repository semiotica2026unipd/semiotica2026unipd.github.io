"""Genera Home, entrate delle lezioni e presentazioni dal calendario condiviso."""
import csv
import json
import re
from collections import defaultdict
from datetime import date, timedelta
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Disponibilità esplicitamente richiesta, senza inferire altri abbinamenti.
HANDOUTS = {
    '2026-09-29': ('Introduzione', 'dispensa/introduzione.pdf'),
    '2026-09-30': ('Presupposizioni', 'https://drive.google.com/file/d/16_lKXkUUlFYdpv10V5424agYixQkKI1U/view?usp=sharing'),
    '2026-10-05': ('Presupposizioni', 'https://drive.google.com/file/d/16_lKXkUUlFYdpv10V5424agYixQkKI1U/view?usp=sharing'),
    '2026-10-06': ('Presupposizioni', 'https://drive.google.com/file/d/16_lKXkUUlFYdpv10V5424agYixQkKI1U/view?usp=sharing'),
    '2026-10-07': ('Fonetica e fonologia', 'https://drive.google.com/file/d/1VSAiWJR47NwWqO8ea8SnKoOlh4Zw1bGx/view?usp=sharing'),
    '2026-10-12': ('Fonetica e fonologia', 'https://drive.google.com/file/d/1VSAiWJR47NwWqO8ea8SnKoOlh4Zw1bGx/view?usp=sharing'),
    '2026-10-19': ('Sintassi', 'https://drive.google.com/file/d/1onRYSO_3iR3xDVc-IYt6A206Kf-RRslL/view?usp=sharing'),
    '2026-10-20': ('Sintassi', 'https://drive.google.com/file/d/1onRYSO_3iR3xDVc-IYt6A206Kf-RRslL/view?usp=sharing'),
    '2026-10-21': ('Sintassi', 'https://drive.google.com/file/d/1onRYSO_3iR3xDVc-IYt6A206Kf-RRslL/view?usp=sharing'),
    '2026-10-27': ('Sintassi', 'https://drive.google.com/file/d/1onRYSO_3iR3xDVc-IYt6A206Kf-RRslL/view?usp=sharing'),
    '2026-10-28': ('Semantica', 'https://drive.google.com/file/d/1dpY62rV0bF7cYgh0xVonU7kbzurIOCxR/view?usp=sharing'),
    '2026-11-02': ('Semantica', 'https://drive.google.com/file/d/1dpY62rV0bF7cYgh0xVonU7kbzurIOCxR/view?usp=sharing'),
    '2026-11-09': ('Pragmatica', 'https://drive.google.com/file/d/1vsSbGGeXPhSFFtxaWutKlHdgbxCI37yv/view?usp=sharing'),
    '2026-11-10': ('Pragmatica', 'https://drive.google.com/file/d/1vsSbGGeXPhSFFtxaWutKlHdgbxCI37yv/view?usp=sharing'),
    '2026-11-16': ('Pragmatica e domande', 'https://drive.google.com/file/d/1oieonSgkWPYE4nNpWklcow7NKIrupAPg/view?usp=sharing'),
    '2026-11-23': ('Il significato della musica', 'https://drive.google.com/file/d/1ZAa7VW4cj5c4FCn1hZ9hQ-YhA-DC3KD-/view?usp=sharing'),
    '2026-11-24': ('Il significato della musica', 'https://drive.google.com/file/d/1ZAa7VW4cj5c4FCn1hZ9hQ-YhA-DC3KD-/view?usp=sharing'),
    '2026-11-25': ('Comunicazione animale', 'https://drive.google.com/file/d/17Em0Vp0r-T-I5xpETdi15afvBox5oqsd/view?usp=sharing'),
    '2026-12-01': ('Sociolinguistica', 'https://drive.google.com/file/d/1kABmxY6zOtppCAdsX2SiCbbAyS_QrKdq/view?usp=sharing'),
    '2026-12-09': ('Sociolinguistica', 'https://drive.google.com/file/d/1kABmxY6zOtppCAdsX2SiCbbAyS_QrKdq/view?usp=sharing'),
}
with (ROOT/'_data/calendario.csv').open(encoding='utf-8',newline='') as f:
    events = sorted(csv.DictReader(f),key=lambda row:row['data'] or '9999-12-31')
materials = json.loads((ROOT/'_data/slides.json').read_text(encoding='utf-8'))
exercises = json.loads((ROOT/'_data/esercizi.json').read_text(encoding='utf-8'))
resources = json.loads((ROOT/'_data/risorse.json').read_text(encoding='utf-8'))
slides = {}
for material in materials:
    for day in material['dates']:
        if day in slides: raise ValueError('Materiali duplicati per una lezione.')
        slides[day] = material
# Slide delle presentazioni, indicate per numero di gruppo.
group_slides = {file['group']: file['href'] for material in materials for file in material['files'] if file.get('group')}
dates = [date.fromisoformat(row['data']) if row['data'] else None for row in events]
scheduled_dates = [day for day in dates if day is not None]
if len(scheduled_dates)!=len(set(scheduled_dates)):
    raise ValueError('Il calendario contiene due righe con la stessa data.')
lesson_dates = [d for row,d in zip(events,dates) if row['lezione']=='si' and d is not None]
if set(slides)-{d.isoformat() for d in lesson_dates}:
    raise ValueError('Una data delle slide non corrisponde a una lezione.')
if set(exercises)-{d.isoformat() for d in lesson_dates}:
    raise ValueError('Una data degli esercizi non corrisponde a una lezione.')
if set(resources)-{d.isoformat() for d in lesson_dates}:
    raise ValueError('Una data delle risorse non corrisponde a una lezione.')

def groups(row):
    return [(row[f'gruppo_{i}'],row[f'letture_{i}']) for i in (1,2) if row[f'gruppo_{i}']]

deadlines = defaultdict(list)
for row,day in zip(events,dates):
    if not groups(row):continue
    if day not in lesson_dates:raise ValueError('Presentazione in un giorno senza lezione.')
    prior = [d for d in lesson_dates if d<=day-timedelta(days=7)]
    if not prior:raise ValueError('Nessuna lezione disponibile prima della scadenza.')
    deadlines[max(prior)].append(row)

weekdays=['Lunedì','Martedì','Mercoledì','Giovedì','Venerdì','Sabato','Domenica']
months=['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre']
def full_date(day):
    return f'{weekdays[day.weekday()]} {day.day} {months[day.month-1]}' if day else 'Data da destinarsi'
def italic(text):return re.sub(r'\*([^*]+)\*',r'<em>\1</em>',escape(text))
def topic_links(text):
    """Consente collegamenti Markdown nell'argomento, mantenendo il resto come testo."""
    parts, start = [], 0
    for match in re.finditer(r'\[([^\]]+)\]\((https?://[^\s)]+)\)', text):
        parts += [escape(text[start:match.start()]),
                  f'<a href="{escape(match[2], quote=True)}">{escape(match[1])}</a>']
        start = match.end()
    parts.append(escape(text[start:]))
    return ''.join(parts)
def icon(kind,label,href=None):
    symbol={'slides':'easel','dispensa':'file-earmark-pdf','esercizi':'file-earmark-pdf'}[kind]
    glyph=f'<span class="bi bi-{symbol}" aria-hidden="true"></span>'
    label=escape(label,quote=True)
    if href:return f'<a class="material-icon" href="{escape(href,quote=True)}" aria-label="{label}" title="{label}">{glyph}</a>'
    return f'<span class="material-icon unavailable" role="img" aria-label="{label}" title="{label}">{glyph}</span>'
def table(headers,rows):
    lines=['| '+' | '.join(headers)+' |','| '+' | '.join([':---']*len(headers))+' |']
    lines+=['| '+' | '.join(cell.replace('|','&#124;') for cell in row)+' |' for row in rows]
    return '\n'.join(lines)+'\n'

def exercise_link(file):
    if not file.get('label'):
        return icon('esercizi',file['text'],file['href'])
    return (f'<a href="{escape(file["href"],quote=True)}" aria-label="{escape(file["text"],quote=True)}">'
            '<span class="bi bi-file-earmark-pdf" aria-hidden="true"></span> '
            f'{escape(file["label"])}</a>')

def group_slide_links(material):
    """Slide fatte dai gruppi: un collegamento per gruppo, con il testo che dice di chi sono."""
    if not material or not all(file.get('group') for file in material['files']): return None
    return ''.join(f'<a class="group-slides" href="{escape(file["href"],quote=True)}">Slide del gruppo&nbsp;{escape(file["group"])}</a>'
                   for file in material['files'])

def slide_target(material):
    if not material: return None
    return material['files'][0]['href'] if len(material['files']) == 1 else f"lezioni.html#{material['id']}"

def calendar_table(rows):
    names = ['Data','Argomento','Slides','Dispensa','Esercizi visti in classe','Compiti e scadenze']
    classes = ['data','argomento','slides','dispensa','esercizi','compiti']
    lines = ['```{=html}', '<table class="table course-calendar">', '<thead><tr>',
             '<th id="cal-settimana" scope="col">Settimana</th>']
    lines += [f'<th id="cal-{cls}" scope="col">{name}</th>' for cls,name in zip(classes,names)]
    lines += ['</tr></thead>', '<tbody>']
    keys = [row['data'] for row in events]
    # Un solo tbody conserva le celle dei materiali unite anche fra settimane.
    first_monday = scheduled_dates[0] - timedelta(days=scheduled_dates[0].weekday())
    weeks = [(day - first_monday).days // 7 + 1 if day else None for day in dates]
    shared_targets = {
        'slides': [slide_target(slides.get(key)) for key in keys],
        'dispensa': [HANDOUTS.get(key, (None, None))[1] for key in keys],
    }
    for index,cells in enumerate(rows):
        week_start = index == 0 or weeks[index] != weeks[index-1]
        row_class = ' class="week-start"' if week_start else ''
        lines.append(f'<tr data-date="{keys[index]}"{row_class}>')
        if week_start:
            week_span = 1
            while index+week_span < len(rows) and weeks[index+week_span] == weeks[index]:
                week_span += 1
            week_label = weeks[index] if weeks[index] is not None else ''
            lines.append(f'<td class="settimana-cell" headers="cal-settimana" rowspan="{week_span}">{week_label}</td>')
        for col,(cls,cell) in enumerate(zip(classes,cells)):
            rowspan = 1
            targets = shared_targets.get(cls)
            if targets and targets[index]:
                if index and targets[index-1] == targets[index]: continue
                while index+rowspan < len(rows) and targets[index+rowspan] == targets[index]:
                    rowspan += 1
            span = f' rowspan="{rowspan}"' if rowspan > 1 else ''
            lines.append(f'<td class="{cls}-cell" headers="cal-{cls}"{span}>{cell}</td>')
        lines.append('</tr>')
    lines += ['</tbody></table>', '```', '']
    return '\n'.join(lines)

calendar, presentations, entries = [],[],[]
for row,day in zip(events,dates):
    key=row['data'];date_text=full_date(day)
    if row['provvisoria']=='si':date_text+='<br><span class="tentative">da confermare</span>'
    topic=topic_links(row['argomento'])
    if row.get('collegamento'):
        topic=f'<a href="{escape(row["collegamento"],quote=True)}">{topic}</a>'
    for group,reading in groups(row):
        topic+=f'<span class="presentation-group">Gruppo {group}: {italic(reading)}</span>'
        group_href = group_slides.get(group)
        presentations.append([date_text,group,reading,
            icon('slides',f'Slide del gruppo {group}' + ('' if group_href else ' — non disponibili'),group_href)])
    material=slides.get(key)
    target = slide_target(material)
    label = f'Slide — {full_date(day)} — non disponibili'
    if material:
        label = f"Materiali — {material['title']}"
    slide=group_slide_links(material) or icon('slides',label,target)
    name,pdf=HANDOUTS.get(key,('Dispensa non disponibile',None))
    handout=icon('dispensa',name,pdf)
    exercise_links='<br>'.join(exercise_link(file) for file in exercises.get(key,[]))
    due=[]
    if key == "2026-10-05":
        due.append('<a href="https://forms.gle/uiVe4Yv5rFTqnxkk8">Scadenza per l’iscrizione al lavoro di gruppo.</a>')
    if key == "2026-10-14":
        due.append('Termine per comunicare gli scambi di data tra gruppi e i nominativi del referente per le comunicazioni e del responsabile dell’organizzazione.')
    for presentation in deadlines[day]:
        numbers=' e '.join(group for group,_ in groups(presentation))
        deadline_text=f'Postare sul blog domande o commenti per i gruppi {numbers}'
        due.append('<span class="deadline"><span class="deadline-icon" aria-hidden="true">💬</span> '
                   f'{deadline_text}.</span>')
    calendar.append([date_text,topic,slide,handout,exercise_links,'<br>'.join(due)])
    if (material and key == material['dates'][0]) or (not material and (exercises.get(key) or resources.get(key))):
        lesson_rows = [event for event in events if event['data'] in material['dates']] if material else [row]
        entry_id = material['id'] if material else f'lezione-{key}'
        dates_text = ' e '.join(full_date(date.fromisoformat(event['data'])) for event in lesson_rows) + ' 2026'
        heading = material['title'] if material else f'Lezione del {day.day} {months[day.month-1]}'
        if len(lesson_rows) == 1:
            heading += '. ' + resources.get(key, {}).get('title', lesson_rows[0]['argomento'])
            topics = ''
        else:
            topics = '\n\n'.join(f"{full_date(date.fromisoformat(event['data']))}: {event['argomento']}" for event in lesson_rows)
        links = '\n'.join(f"- [{file['text']}]({file['href']})" for file in (material['files'] if material else []))
        for event in lesson_rows:
            for file in exercises.get(event['data'],[]):
                links += f"\n- [{file['text']}]({file['href']})"
            for file in resources.get(event['data'], {}).get('files', []):
                links += f"\n- [{file['text']}]({file['href']})"
        handouts = dict.fromkeys(HANDOUTS[event['data']] for event in lesson_rows if event['data'] in HANDOUTS)
        for handout_name, handout_url in handouts:
            links += f"\n- [Dispensa: {handout_name}]({handout_url})"
        entries.append(f"::: {{.lesson-entry}}\n::: {{.lesson-date}}\n{dates_text}\n:::\n\n## {heading} {{#{entry_id}}}\n\n{topics}\n\n{links}\n\n:::\n")
includes=ROOT/'_includes';includes.mkdir(exist_ok=True)
for name,content in {
 'calendario.md':calendar_table(calendar),
 'presentazioni.md':table(['Data','Gruppo','Letture assegnate','Slide'],presentations),
 'lezioni.md':'\n'.join(entries),
}.items():(includes/name).write_text(content,encoding='utf-8')
lesson_count = sum(row['lezione']=='si' for row in events)
print(f'Calendario: {len(events)} righe, {lesson_count} incontri ({lesson_count-len(lesson_dates)} da fissare), {len(presentations)} gruppi, {sum(map(len,deadlines.values()))} scadenze.')
