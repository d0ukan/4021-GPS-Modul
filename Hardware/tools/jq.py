import json,urllib.request,sys
def q(kw,n=12,k=6):
    d=json.dumps({"keyword":kw,"currentPage":1,"pageSize":n}).encode()
    r=urllib.request.Request("https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList",data=d,headers={"Content-Type":"application/json"})
    L=json.load(urllib.request.urlopen(r))["data"]["componentPageInfo"]["list"] or []
    L.sort(key=lambda c:(c["componentLibraryType"]!="base",-c["stockCount"]))
    print("##",kw)
    for c in L[:k]:
        p=(c.get("componentPrices") or [{}])[0].get("productPrice")
        print(f'  {c["componentCode"]}|{c["componentLibraryType"]}|{c["stockCount"]}|{c["componentModelEn"]}|{c["componentBrandEn"]}|{c["componentSpecificationEn"]}|${p}|{(c.get("describe") or "")[:70]}')
for a in sys.argv[1:]: q(a)
