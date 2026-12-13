import urllib.request, pathlib, json, xml.etree.ElementTree as ET, hashlib, re
from datetime import datetime, timezone
root=pathlib.Path("data/official"); root.mkdir(parents=True,exist_ok=True)
sources={"monthly-regular":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230037/mp05002.xml","monthly-total":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230037/mp05001.xml","occupation-retail":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030093-7Yq","occupation-professional":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030099-PIe"}
sources.update({"occupation-manufacturing":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030089-dE0","occupation-accommodation":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030095-yGC","occupation-mining":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-020067-4V3","insured-region-2025":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030213-Qip","insured-region-codes":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030213-bCd"})
sources.update({"occupation-transport":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030094-znx","workforce-demographics-2006":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/232594/mp05003.xml","workforce-demographics-1997":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231844/Mp05003A.xml"})
sources.update({"occupation-other-services":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030104-mnq","occupation-health":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030102-3v9","occupation-electricity":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030090-d2m","occupation-information":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030096-kNI","entry-wage-average":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-020066-J3o","entry-wage-distribution":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-020066-aj4"})
sources.update({"occupation-education":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030101-TIZ","occupation-construction":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030092-TsJ","occupation-water":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030091-end","occupation-real-estate":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030098-Gvn","occupation-finance":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030097-Cif","occupation-support":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030100-hxv","occupation-arts":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030103-sCv","vacancy-rate":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230513/mp05006.xml"})
report={}
for name,url in sources.items():
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"SalaryDataResearch/1.0"}),timeout=90) as r: raw=r.read(30_000_000)
        ext="xml" if url.endswith(".xml") else "json"
        if ext=="xml":
            tree=ET.fromstring(raw)
            def tag(x): return x.tag.rsplit("}",1)[-1]
            if tag(tree).lower() in ("html","error"): raise ValueError("Not statistical XML")
            records=[{tag(k):(k.text or "").strip() for k in e} for e in tree.iter() if len(e)>=3 and all(len(k)==0 for k in e)]
        else:
            obj=json.loads(raw)
            if isinstance(obj,list): records=obj
            else:
                records=next((v for v in obj.values() if isinstance(v,list) and v and isinstance(v[0],dict)),[])
        if len(records)<10 or not all(isinstance(x,dict) for x in records): raise ValueError("Unexpected schema or too few rows")
        fields=sorted(set().union(*(x.keys() for x in records)))
        if not name.startswith("insured-region-") and not any(re.search("年月|年度|年別|year|month",str(k),re.I) for k in fields): raise ValueError("No period field; manual schema inspection required")
        (root/(name+"."+ext)).write_bytes(raw)
        (root/(name+".records.json")).write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
        period_keys=[k for k in fields if re.search("年月別|^年度$|^更新年月$",k)]
        periods={k:sorted({str(x.get(k,"")) for x in records}) for k in period_keys}
        numeric_cells=sum(bool(re.fullmatch(r"[+-]?\d+(?:\.\d+)?",str(v).replace(",",""))) for x in records for k,v in x.items() if k not in period_keys)
        report[name]={"periods":periods,"numeric_cells":numeric_cells,"status":"downloaded","url":url,"rows":len(records),"fields":fields,"sha256":hashlib.sha256(raw).hexdigest()}
    except Exception as e:
        report[name]={"status":"failed","url":url,"error":str(e)}
(root/"manifest.json").write_text(json.dumps({"checked_at":datetime.now(timezone.utc).isoformat(),"sources":report},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
