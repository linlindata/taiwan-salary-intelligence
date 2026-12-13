import csv, io, urllib.request, pathlib, json, xml.etree.ElementTree as ET, hashlib, re
from datetime import datetime, timezone
root=pathlib.Path("data/official"); root.mkdir(parents=True,exist_ok=True)
sources={"monthly-regular":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230037/mp05002.xml","monthly-total":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230037/mp05001.xml","occupation-retail":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030093-7Yq","occupation-professional":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030099-PIe"}
sources.update({"occupation-manufacturing":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030089-dE0","occupation-accommodation":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030095-yGC","occupation-mining":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-020067-4V3","insured-region-2025":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030213-Qip","insured-region-codes":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030213-bCd"})
sources.update({"occupation-transport":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030094-znx","workforce-demographics-2006":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/232594/mp05003.xml","workforce-demographics-1997":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231844/Mp05003A.xml"})
sources.update({"occupation-other-services":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030104-mnq","occupation-health":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030102-3v9","occupation-electricity":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030090-d2m","occupation-information":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030096-kNI","entry-wage-average":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-020066-J3o","entry-wage-distribution":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-020066-aj4"})
sources.update({"occupation-education":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030101-TIZ","occupation-construction":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030092-TsJ","occupation-water":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030091-end","occupation-real-estate":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030098-Gvn","occupation-finance":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030097-Cif","occupation-support":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030100-hxv","occupation-arts":"https://apiservice.mol.gov.tw/OdService/download/A17000000J-030103-sCv","vacancy-rate":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230513/mp05006.xml"})
sources.update({"regional-employee-compensation":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/232214/082-%E6%89%80%E5%BE%97%E6%94%B6%E5%85%A5%E8%80%85%E5%B9%B3%E5%9D%87%E6%AF%8F%E4%BA%BA%E5%8F%97%E5%83%B1%E4%BA%BA%E5%93%A1%E5%A0%B1%E9%85%AC%E6%8C%89%E5%8D%80%E5%9F%9F%E5%88%A5%E5%88%86.csv","occupation-employee-compensation":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/232214/087-%E6%89%80%E5%BE%97%E6%94%B6%E5%85%A5%E8%80%85%E5%B9%B3%E5%9D%87%E6%AF%8F%E4%BA%BA%E5%8F%97%E5%83%B1%E4%BA%BA%E5%93%A1%E5%A0%B1%E9%85%AC%E6%8C%89%E8%81%B7%E6%A5%AD%E5%88%A5%E5%88%86.csv","monthly-employment":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230037/mp05003.xml"})
sources.update({"weekly-hours-2015":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066.xml","weekly-hours-2016":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066A105.xml","weekly-hours-2017":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066A106.xml","weekly-hours-2018":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066A107.xml","weekly-hours-2019":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066A108.xml","weekly-hours-2020":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066A109.xml","weekly-hours-2021":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/Mp04066A110.xml","weekly-hours-2022":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231804/mp04066a111.xml","weekly-hours-2023":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/233304/mp04066a112.xml","weekly-hours-2024":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/234748/mp04066a113.xml","weekly-hours-2025":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/236096/mp04066a114.xml"})
sources["consumer-price-index"]="https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230555/pr0101a1m.xml"
sources.update({"census-regional-services-2016":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231806/Mp02318.xml","census-regional-services-2021":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/233674/mp02318a110.xml"})
sources.update({"monthly-unemployment":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230038/mp0101a07.xml","regional-unemployment":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230038/mp0101a10.xml"})
sources.update({"employment-type-wages-2014":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/Mp05019.xml","employment-type-wages-2015":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/Mp05019A104.xml","employment-type-wages-2016":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05019A105.xml"})
sources["labor-compensation-structure"]="https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/232593/mp05004.xml"
sources["listed-company-wages"]="https://mopsfin.twse.com.tw/opendata/t187ap46_L_5.csv"
sources.update({"vacancy-offered-wage-2015":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/Mp05044.xml","vacancy-offered-wage-2016":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/Mp05044A105.xml","vacancy-offered-wage-2017":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05044A106.xml","vacancy-offered-wage-2018":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05044A107.xml","vacancy-offered-wage-2019":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05044A108.xml","vacancy-offered-wage-2020":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05044A109.xml","vacancy-offered-wage-2021":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05044A110.xml","vacancy-offered-wage-2022":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/mp05044a111.xml","vacancy-offered-wage-2023":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/232922/mp05044a112.xml","vacancy-offered-wage-2024":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/234463/mp05044a113.xml"})
sources.update({"normal-hours-2014":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/Mp05020.xml","normal-hours-2015":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/Mp05020A104.xml","normal-hours-2016":"https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/231704/MP05020A105.xml"})
sources["otc-company-wages"]="https://www.tpex.org.tw/openapi/v1/t187ap46_O_5"
report={}
for name,url in sources.items():
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"SalaryDataResearch/1.0"}),timeout=90) as r: raw=r.read(30_000_000)
        ext="csv" if url.endswith(".csv") else "xml" if url.lower().endswith(".xml") else "json"
        if ext=="csv":
            try: decoded=raw.decode("utf-8-sig")
            except UnicodeDecodeError: decoded=raw.decode("cp950")
            records=list(csv.DictReader(io.StringIO(decoded)))
            if any(None in x for x in records): raise ValueError("Irregular CSV columns")
        elif ext=="xml":
            tree=ET.fromstring(raw)
            def tag(x): return x.tag.rsplit("}",1)[-1]
            if tag(tree).lower() in ("html","error"): raise ValueError("Not statistical XML")
            records=[{tag(k):(k.text or "").strip() for k in e} for e in tree.iter() if len(e)>=3 and all(len(k)==0 for k in e)]
        else:
            obj=json.loads(raw)
            if isinstance(obj,list): records=obj
            else:
                records=next((v for v in obj.values() if isinstance(v,list) and v and isinstance(v[0],dict)),[])
        if len(records)<(3 if name.startswith("workforce-demographics") else 10) or not all(isinstance(x,dict) for x in records): raise ValueError("Unexpected schema or too few rows")
        fields=sorted(set().union(*(x.keys() for x in records)))
        if name.startswith("census-regional-"):
            if not any("薪資" in k for k in fields) or not any("人數" in k for k in fields): raise ValueError("Missing census payroll or headcount fields")
            for record in records: record["年度"]=name[-4:]
            fields=sorted(set(fields+["年度"]))
        if name.startswith("employment-type-wages-"):
            if not any("全時" in k for k in fields) or not any("部分工時" in k for k in fields): raise ValueError("Missing employment type wages")
            for record in records: record["年度"]=name[-4:]
            fields=sorted(set(fields+["年度"]))
        if name.startswith("vacancy-offered-wage-"):
            if not any("元" in k or "薪資" in k for k in fields): raise ValueError("Missing wage fields")
            for record in records: record["年度"]=name[-4:]
            fields=sorted(set(fields+["年度"]))
        if name.startswith("normal-hours-"):
            if not all(any(s in k for k in fields) for s in ("全時","部分工時","小時")): raise ValueError("Missing normal working hours fields")
            for record in records: record["年度"]=name[-4:]
            fields=sorted(set(fields+["年度"]))
        if name.startswith("weekly-hours-"):
            if not any("小時" in k or "時數" in k for k in fields): raise ValueError("Missing working hours fields")
            for record in records: record["年度"]=name[-4:]
            fields=sorted(set(fields+["年度"]))
        if name in ("listed-company-wages","otc-company-wages") and not any("薪資中位數" in k for k in fields): raise ValueError("Missing company median wage field")
        if not name.startswith("insured-region-") and not any(re.search("年月|年度|年別|^年$|year|month|TIME_PERIOD",str(k),re.I) for k in fields): raise ValueError("No period field; manual schema inspection required")
        (root/(name+"."+ext)).write_bytes(raw)
        (root/(name+".records.json")).write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
        period_keys=[k for k in fields if re.search("年月別|^年度$|^更新年月$|^年$|^年別$|^TIME_PERIOD$",k)]
        periods={k:sorted({str(x.get(k,"")) for x in records}) for k in period_keys}
        numeric_cells=sum(bool(re.fullmatch(r"[+-]?\d+(?:\.\d+)?",str(v).replace(",",""))) for x in records for k,v in x.items() if k not in period_keys)
        report[name]={"periods":periods,"numeric_cells":numeric_cells,"status":"downloaded","url":url,"rows":len(records),"fields":fields,"sha256":hashlib.sha256(raw).hexdigest()}
    except Exception as e:
        report[name]={"status":"failed","url":url,"error":str(e)}
(root/"manifest.json").write_text(json.dumps({"checked_at":datetime.now(timezone.utc).isoformat(),"sources":report},ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False))
