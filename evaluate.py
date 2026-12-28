from pathlib import Path
from time import perf_counter
from threading import Event, Thread
import os, psutil
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from assistant import index, answer, PDF, choose

def add(book,name,headers,widths):
    sheet=book.create_sheet(name)
    sheet.append(headers.split('|'))
    sheet.freeze_panes='B2'
    for i,w in enumerate(widths,1):
        sheet.column_dimensions[get_column_letter(i)].width=w
    return sheet

def style(book):
    for s in book:
        for i,row in enumerate(s.rows,1):
            s.row_dimensions[i].height=34 if i==1 else 92
            for c in row:
                c.alignment=Alignment(wrap_text=True,vertical='center')
                c.font=Font(name='Calibri',size=11,bold=i==1,color='FFFFFF' if i==1 else '173450')
                c.fill=PatternFill('solid',fgColor='154260' if i==1 else 'FFF1C5' if c.value is None else 'E1F4EF' if i%2==0 else 'F1F6FA')

def monitor(stop,samples):
    while True:
        total=0
        for p in psutil.process_iter(['name','memory_info']):
            if p.pid==os.getpid() or 'ollama' in (p.info['name'] or '').lower():
                if p.info['memory_info']:
                    total+=p.info['memory_info'].rss
        samples.append(total/1048576)
        if stop.wait(.25): break

def run(template=False):
    questions=[line.split('|') for line in Path('questions.txt').read_text(encoding='utf8').splitlines()]
    assert len(questions)==25
    book=Workbook()
    book.remove(book.active)
    summary=add(book,'Comparison','Run|Accuracy|Mean seconds|Peak RSS MiB|Unsupported rate|Reviewed / 25',[24,18,18,18,22,19])
    if not template:
        db=index(PDF)
        choose('Return JSON {"id":0}') # warm the model before timing
    for name,k in [('Before',3),('After',7)]:
        s=add(book,name,'ID|Type|Question|Expected meaning|PDF ref|Actual answer|Page|Seconds|Peak MiB|Correct 1/0|Unsupported 1/0',[7,12,43,38,11,68,10,12,13,14,17])
        dv=DataValidation(type='list',formula1='"0,1"',showErrorMessage=True)
        s.add_data_validation(dv)
        dv.add('J2:K26')
        for i,(page,q,gold) in enumerate(questions,1):
            result=[None]*4
            if not template:
                print(name,i,flush=True)
                samples=[]
                stop=Event()
                thread=Thread(target=monitor,args=(stop,samples))
                thread.start()
                start=perf_counter()
                try:
                    hit=answer(db,q,limit=k)
                    elapsed=perf_counter()-start
                finally:
                    stop.set()
                    thread.join()
                result=[hit[1] if hit else 'Abstain',hit[0] if hit else '-',round(elapsed,3),round(max(samples),1)]
            s.append([i,'Easy' if i<=10 else 'Hard' if i<=20 else 'Absent',q,gold,page,*result,None,None])
        def metric(col,fn):
            r=f'{name}!{col}2:{col}26'
            return f'=IF(COUNT({r})=25,{fn}({r}),"Pending")'
        summary.append([f'{name} / top {k}',metric('J','AVERAGE'),metric('H','AVERAGE'),metric('I','MAX'),metric('K','AVERAGE'),f'=COUNTIFS({name}!J2:J26,">=0",{name}!K2:K26,">=0",{name}!J2:J26,"<>",{name}!K2:K26,"<>")'])
        for col in ['B','E']: summary[col+str(summary.max_row)].number_format='0.0%'
    f=add(book,'Failures','Priority|Run and ID|Observed error|Likely cause|Fix and retest',[12,18,42,38,46])
    for n in range(1,4): f.append([n,None,None,None,None])
    style(book)
    book.save('Evaluation_template.xlsx' if template else 'Evaluation_results.xlsx')

if __name__=='__main__':
    run()
