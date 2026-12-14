"""Make a static preview of the latest comparable slice in an offline dashboard."""
from argparse import ArgumentParser
from collections import defaultdict
from datetime import date
from pathlib import Path
import json
import math

from PIL import Image, ImageDraw, ImageFont

from export_tableau import Dataset


def typography(size, bold=False):
    font = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(font, size)


def inr(value):
    return f"₹{value:,.2f}".rstrip("0").rstrip(".") if value % 1 else f"₹{value:,.0f}"


def read_quotes(payload):
    market = {m["market"]: m for m in payload["markets"] if m.get("transport") is not None}
    quotes = defaultdict(set)
    for p in payload["prices"]:
        if p["market"] in market and float(p["price"]) > 0:
            quotes[p["vegetable"], p["variety"], p["grade"], p["date"], p["market"]].add(float(p["price"]))
    grouped = defaultdict(dict)
    for (crop, variety, grade, day, name), values in quotes.items():
        if len(values) == 1:
            grouped[crop, variety, grade, day][name] = next(iter(values))
    return market, grouped


def build(html, output):
    dataset = Dataset()
    dataset.feed(html.read_text(encoding="utf-8"))
    payload = json.loads("".join(dataset.parts))
    markets, grouped = read_quotes(payload)
    series_scores = defaultdict(int)
    for (crop, variety, grade, _), offerings in grouped.items():
        series_scores[crop, variety, grade] += len(offerings) >= 2
    choices = sorted(series_scores, key=lambda key: (
        key[0] != "Tomato", key[0], -series_scores[key], key[1] or "", key[2] or ""))
    comparable = [s for s in choices if series_scores[s] >= 1]
    series = comparable[0] if comparable else choices[0] if choices else None
    qty = min(100, int(payload.get("capacity") or 500))
    offers = [(key[3], val) for key, val in grouped.items() if key[:3] == series]
    history = sorted(offers)
    comparable_days = [(day, values) for day, values in history if len(values) >= 2]
    focus, selected = (comparable_days or history or [("No date", {})])[-1]
    rankings = sorted((round(price*qty+float(markets[m]["transport"]),2), m, price)
                      for m, price in selected.items())
    canvas = Image.new("RGB", (1050, 1260), "#f2f6f9")
    d = ImageDraw.Draw(canvas)
    dark, ink, muted, teal, line = "#142d42", "#13253a", "#4c6274", "#00675f", "#d9e3eb"

    def txt(x, y, s, size=22, color=ink, bold=False, anchor=None):
        d.text((x, y), s, font=typography(size, bold), fill=color, anchor=anchor)

    def fit(s, max_width, size, bold=False):
        font = typography(size, bold)
        if font.getlength(s) <= max_width:
            return s
        while len(s)>1 and font.getlength(s+"…")>max_width:
            s=s[:-1]
        return s+"…"

    def card(x, y, right, bottom):
        d.rounded_rectangle((x, y, right, bottom), radius=13, fill="white", outline=line, width=2)

    d.rectangle((0,0,1050,198), fill=dark)
    d.rectangle((0,194,1050,198), fill="#2bd4ba")
    txt(40,28,"WHOLESALE SOURCING  /  KARNATAKA",17,"#b2ebdf",True)
    txt(40,62,"Bengaluru Grocery Price Watch",46,"white",True)
    txt(40,130,"One purchase delivered to "+payload.get("destination","Bengaluru"),22,"#e0ebf0")
    txt(40,160,"Static preview  /  Open the HTML file to use the filters and calculator.",16,"#e0ebf0")

    category="  /  ".join(str(v or "Not recorded") for v in series) if series else "No records"
    txt(42,224,fit(category,640,22,True),22,ink,True)
    txt(1010,224,f"{qty} kg  /  {focus}",20,muted,anchor="ra")
    card(40,269,552,382);card(568,269,1010,382)
    txt(59,287,"LOWEST ESTIMATED TOTAL",15,muted,True)
    if len(rankings)>=2:
        best=rankings[0][0]
        tied=[m for total,m,_ in rankings if total == best]
        txt(59,324,fit(tied[0] if len(tied)==1 else "Tie: "+", ".join(tied),475,25,True),25,teal,True)
        txt(591,324,inr(best),25,teal,True)
    else:
        txt(59,324,"Not enough comparable prices",24,muted,True)
        txt(591,324,"—",25,muted,True)
    txt(591,287,"TOTAL WITH ESTIMATED TRANSPORT",15,muted,True)

    card(40,408,1010,735)
    txt(62,431,"Market comparison",27,ink,True)
    txt(62,471,"Same reporting date, variety and grade",18,muted)
    xpos=[65,584,781,983]
    for i,label in enumerate(["Market","Price / kg","Transport*","Total*"]):
        txt(xpos[i],509,label,17,muted,True,anchor=None if i==0 else "ra")
    for i,(total,m,price) in enumerate(rankings[:5]):
        y=540+i*32
        if i==0 and len(rankings)>=2:
            d.rectangle((58,y-3,991,y+28),fill="#e9f6f3")
        txt(xpos[0],y,fit(m,372,18,True),18,ink,True)
        for x,value in zip(xpos[1:],[price,float(markets[m]["transport"]),total]):
            txt(x,y,inr(value),18,ink,anchor="ra")
    if not rankings:
        txt(65,545,"No eligible quotes.",19,muted)
    txt(65,708,"* Costs are estimated for one vehicle load; check availability before buying.",15,muted)

    card(40,762,1010,1184)
    txt(62,784,"Price history",27,ink,True)
    txt(62,824,"Wholesale modal prices per kg. Gaps are not filled in.",18,muted)
    hist=[(day, name, p) for day, vals in history for name,p in vals.items()]
    if hist:
        names=sorted({m for _,m,_ in hist})
        colors=["#087a70","#2852ae","#a3480a","#8b3187","#545f12","#64588c"]
        first=date.fromisoformat(hist[0][0]); last=date.fromisoformat(hist[-1][0])
        ymin=min(p for _,_,p in hist); ymax=max(p for _,_,p in hist); pad=max(1,(ymax-ymin)*.08)
        a=max(0,ymin-pad); b=ymax+pad
        x=lambda day:118+((date.fromisoformat(day)-first).days/max(1,(last-first).days))*850
        y=lambda p:1088-(p-a)/(b-a)*214
        for i in range(5):
            p=a+i*(b-a)/4
            d.line((118,y(p),968,y(p)),fill=line,width=1)
            txt(105,int(y(p)),inr(math.floor(p)),15,muted,anchor="rm")
        for i,m in enumerate(names):
            color=colors[i%len(colors)]; prev=None
            for day,name,p in hist:
                if name != m:
                    continue
                px,py=x(day),y(p)
                if prev and (date.fromisoformat(day)-date.fromisoformat(prev[0])).days<=7:
                    d.line((prev[1],prev[2],px,py),fill=color,width=2)
                d.ellipse((px-2,py-2,px+2,py+2),fill=color)
                prev=(day,px,py)
            lx=64+(i%3)*315; ly=1136+(i//3)*21
            if ly<1179:
                d.rectangle((lx,ly+3,lx+10,ly+13),fill=color)
                txt(lx+16,ly,fit(m,279,15),15,muted)
        txt(118,1100,first.strftime("%d %b %Y"),14,muted)
        txt(968,1100,last.strftime("%d %b %Y"),14,muted,anchor="ra")
    else:
        txt(62,885,"No relevant history available.",20,muted)
    txt(40,1211,"AGMARKNET  /  Historical snapshot  /  No automatic refresh",17,muted)
    canvas.save(output)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("html", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    build(args.html, args.output)
