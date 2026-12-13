import urllib.request, pathlib, json, hashlib, zipfile, io, re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
root=pathlib.Path("data/official/annual-wage-distribution"); root.mkdir(parents=True,exist_ok=True)
# Discover actual official attachment URLs instead of guessing filenames.
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, quote, urlsplit, urlunsplit
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.href=None; self.label=[]
    def handle_starttag(self, tag, attrs):
        if tag=="a": self.href=dict(attrs).get("href"); self.label=[]
    def handle_data(self, data):
        if self.href: self.label.append(data)
    def handle_endtag(self, tag):
        if tag=="a" and self.href:
            self.links.append((self.href,"".join(self.label).strip())); self.href=None
pages={2023:"https://www.dgbas.gov.tw/News_Content.aspx?n=3602&s=234206",2024:"https://www.dgbas.gov.tw/News_Content.aspx?n=3602&s=235514",2025:"https://www.dgbas.gov.tw/News_Content.aspx?n=3602&s=236912"}
sources=[]
discovery={}
for year,page in pages.items():
    try:
        req=urllib.request.Request(page,headers={"User-Agent":"Mozilla/5.0"})
        with urllib.request.urlopen(req,timeout=45) as response: html=response.read().decode("utf-8-sig")
        parser=Links(); parser.feed(html); seen=set()
        for href,label in parser.links:
            url=urljoin(page,href)
            parts=urlsplit(url)
            url=urlunsplit((parts.scheme,parts.netloc,quote(parts.path,safe="/%:@!url=urljoin(page,href)'()*+,;=-._~"),quote(parts.query,safe="%=&/:?+;,@-._~"),""))
            if "EXCEL" not in label.upper() and not urlparse(url).path.lower().endswith(".xlsx"): continue
            if urlparse(url).hostname not in ("ws.dgbas.gov.tw","www.dgbas.gov.tw") or url in seen: continue
            seen.add(url)
            sources.append({"name":f"annual-wage-{year}-table-{len(seen):02d}","title":label,"year":year,"url":url,"publication":page})
        expected=9 if year==2025 else 7
        discovery[str(year)]={"found":len(seen),"expected":expected,"status":"ok" if len(seen)==expected else "review"}
    except Exception as e: discovery[str(year)]={"status":"failed","error":str(e)}

report={}
ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
def tag(x): return x.tag.rsplit("}",1)[-1]
for source in sources:
    name=source["name"]
    try:
        req=urllib.request.Request(source["url"],headers={"User-Agent":"Mozilla/5.0","Referer":source["publication"]})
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
(root/"manifest.json").write_text(json.dumps({"checked_at":datetime.now(timezone.utc).isoformat(),"discovery":discovery,"sources":report},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
