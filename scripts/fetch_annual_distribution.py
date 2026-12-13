import urllib.request, pathlib, json, hashlib, zipfile, io, re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
root=pathlib.Path("data/official/annual-wage-distribution"); root.mkdir(parents=True,exist_ok=True)
sources=[{"name":"annual-wage-distribution-table-1","title":"各業受僱員工全年總薪資統計－按性別及教育程度分","url":"https://ws.dgbas.gov.tw/001/Upload/463/relfile/11753/232642/%E8%A1%A81%E3%80%80%E5%90%84%E6%A5%AD%E5%8F%97%E5%83%B1%E5%93%A1%E5%B7%A5%E5%85%A8%E5%B9%B4%E7%B8%BD%E8%96%AA%E8%B3%87%E7%B5%B1%E8%A8%88%EF%BC%8D%E6%8C%89%E6%80%A7%E5%88%A5%E5%8F%8A%E6%95%99%E8%82%B2%E7%A8%8B%E5%BA%A6%E5%88%86.xlsx"},{"name":"annual-wage-distribution-table-2","title":"各業受僱員工全年總薪資統計－按年齡別分","url":"https://ws.dgbas.gov.tw/001/Upload/463/relfile/11753/232642/%E8%A1%A82%E3%80%80%E5%90%84%E6%A5%AD%E5%8F%97%E5%83%B1%E5%93%A1%E5%B7%A5%E5%85%A8%E5%B9%B4%E7%B8%BD%E8%96%AA%E8%B3%87%E7%B5%B1%E8%A8%88%EF%BC%8D%E6%8C%89%E5%B9%B4%E9%BD%A1%E5%88%A5%E5%88%86.xlsx"},{"name":"annual-wage-distribution-table-3","title":"各業受僱員工全年總薪資統計－按員工規模別分","url":"https://ws.dgbas.gov.tw/001/Upload/463/relfile/11753/232642/%E8%A1%A83%E3%80%80%E5%90%84%E6%A5%AD%E5%8F%97%E5%83%B1%E5%93%A1%E5%B7%A5%E5%85%A8%E5%B9%B4%E7%B8%BD%E8%96%AA%E8%B3%87%E7%B5%B1%E8%A8%88%EF%BC%8D%E6%8C%89%E5%93%A1%E5%B7%A5%E8%A6%8F%E6%A8%A1%E5%88%A5%E5%88%86.xlsx"},{"name":"annual-wage-distribution-table-4","title":"工業及服務業受僱員工全年總薪資統計－按員工特性及員工規模別分","url":"https://ws.dgbas.gov.tw/001/Upload/463/relfile/11753/232642/%E8%A1%A84%E3%80%80%E5%B7%A5%E6%A5%AD%E5%8F%8A%E6%9C%8D%E5%8B%99%E6%A5%AD%E5%8F%97%E5%83%B1%E5%93%A1%E5%B7%A5%E5%85%A8%E5%B9%B4%E7%B8%BD%E8%96%AA%E8%B3%87%E7%B5%B1%E8%A8%88%EF%BC%8D%E6%8C%89%E5%93%A1%E5%B7%A5%E7%89%B9%E6%80%A7%E5%8F%8A%E5%93%A1%E5%B7%A5%E8%A6%8F%E6%A8%A1%E5%88%A5%E5%88%86.xlsx"},{"name":"annual-wage-distribution-table-5","title":"工業及服務業受僱員工全年總薪資統計－按年齡及教育程度分","url":"https://ws.dgbas.gov.tw/001/Upload/463/relfile/11753/232642/%E8%A1%A85%E3%80%80%E5%B7%A5%E6%A5%AD%E5%8F%8A%E6%9C%8D%E5%8B%99%E6%A5%AD%E5%8F%97%E5%83%B1%E5%93%A1%E5%B7%A5%E5%85%A8%E5%B9%B4%E7%B8%BD%E8%96%AA%E8%B3%87%E7%B5%B1%E8%A8%88%EF%BC%8D%E6%8C%89%E5%B9%B4%E9%BD%A1%E5%8F%8A%E6%95%99%E8%82%B2%E7%A8%8B%E5%BA%A6%E5%88%86.xlsx"},{"name":"annual-wage-distribution-table-6","title":"工業及服務業全年總薪資統計－本國籍全時受僱員工按工作場所所在市縣別及年齡別分","url":"https://ws.dgbas.gov.tw/001/Upload/463/relfile/11753/232642/%E8%A1%A86%E3%80%80%E5%B7%A5%E6%A5%AD%E5%8F%8A%E6%9C%8D%E5%8B%99%E6%A5%AD%E5%85%A8%E5%B9%B4%E7%B8%BD%E8%96%AA%E8%B3%87%E7%B5%B1%E8%A8%88%EF%BC%8D%E6%9C%AC%E5%9C%8B%E7%B1%8D%E5%85%A8%E6%99%82%E5%8F%97%E5%83%B1%E5%93%A1%E5%B7%A5%E6%8C%89%E5%B7%A5%E4%BD%9C%E5%A0%B4%E6%89%80%E6%89%80%E5%9C%A8%E5%B8%82%E7%B8%A3%E5%88%A5%E5%8F%8A%E5%B9%B4%E9%BD%A1%E5%88%A5%E5%88%86.xlsx"}]
report={}
ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
def tag(x): return x.tag.rsplit("}",1)[-1]
for source in sources:
    name=source["name"]
    try:
        req=urllib.request.Request(source["url"],headers={"User-Agent":"SalaryDataResearch/1.0"})
        with urllib.request.urlopen(req,timeout=90) as response: raw=response.read(30000000)
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            strings=[]
            if "xl/sharedStrings.xml" in z.namelist():
                strings=["".join(t.text or "" for t in e.iter() if tag(t)=="t") for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
            wb=ET.fromstring(z.read("xl/workbook.xml"))
            rels={e.attrib["Id"]:e.attrib["Target"] for e in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
            sheets=[]
            for s in wb.findall("m:sheets/m:sheet",ns):
                rid=next(v for k,v in s.attrib.items() if k.endswith("}id"))
                target=rels[rid]
                path=target.lstrip("/") if target.startswith("/") else "xl/"+target
                tree=ET.fromstring(z.read(path))
                rows=[]
                for row in tree.findall(".//m:sheetData/m:row",ns):
                    cells={}
                    for cell in row.findall("m:c",ns):
                        v=cell.find("m:v",ns)
                        if cell.attrib.get("t")=="inlineStr": val="".join(t.text or "" for t in cell.iter() if tag(t)=="t")
                        elif v is None: continue
                        elif cell.attrib.get("t")=="s": val=strings[int(v.text)]
                        else: val=v.text
                        if val is not None: cells[cell.attrib["r"]]=val
                    if cells: rows.append(cells)
                merges=[e.attrib.get("ref") for e in tree.findall(".//m:mergeCell",ns)]
                sheets.append({"sheet":s.attrib["name"],"rows":rows,"merged_ranges":merges})
            total=sum(len(s["rows"]) for s in sheets)
            if total<10: raise ValueError("Too few workbook rows")
        (root/(name+".xlsx")).write_bytes(raw)
        (root/(name+".json")).write_text(json.dumps({"source":source,"sheets":sheets},ensure_ascii=False,indent=2),encoding="utf-8")
        report[name]={"status":"downloaded","rows_including_headers":total,"sheets":[s["sheet"] for s in sheets],"sha256":hashlib.sha256(raw).hexdigest(),"url":source["url"]}
    except Exception as e: report[name]={"status":"failed","error":str(e),"url":source["url"]}
(root/"manifest.json").write_text(json.dumps({"checked_at":datetime.now(timezone.utc).isoformat(),"sources":report},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
