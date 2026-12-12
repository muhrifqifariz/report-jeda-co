import openpyxl, json, datetime, sys
wb=openpyxl.load_workbook(sys.argv[1],data_only=True)
out={}
for ws in wb.worksheets:
    rows=[]
    for r in ws.iter_rows(values_only=True):
        rows.append([({"__d":v.isoformat()} if isinstance(v,(datetime.datetime,datetime.date)) else ({"__t":v.isoformat()} if isinstance(v,datetime.time) else ("" if v is None else v))) for v in r])
    # trim trailing empty rows
    while rows and all(c=="" for c in rows[-1]): rows.pop()
    w=max((len(r) for r in rows),default=0)
    # trim trailing empty cols
    while w>0 and all((len(r)<w or r[w-1]=="") for r in rows): w-=1
    rows=[ (r+[""]*w)[:w] for r in rows]
    out[ws.title]={"data":rows,"maxCols":max(w,ws.max_column or 0)}
json.dump(out,open(sys.argv[2],'w'))
print({k:(len(v["data"]),len(v["data"][0]) if v["data"] else 0) for k,v in out.items()})
