import asyncio, pathlib
W,H=1100,860
even={2:"5V",4:"5V",6:"GND",8:"TX",10:"RX",12:"G18",14:"GND",16:"G23",18:"G24",20:"GND",22:"G25",24:"G8",26:"G7",28:"ID",30:"GND",32:"G12",34:"GND",36:"G16",38:"G20",40:"G21"}
odd={1:"3V3",3:"G2",5:"G3",7:"G4",9:"GND",11:"G17",13:"G27",15:"G22",17:"3V3",19:"G10",21:"G9",23:"G11",25:"GND",27:"ID",29:"G5",31:"G6",33:"G13",35:"G19",37:"G26",39:"GND"}
RED,BLK,BLU,ORG,GRN="#e03030","#222","#1e6fd6","#f0a000","#2a9d4a"
hi={1:ORG,2:RED,6:BLK,7:BLU,9:BLK}
pins=""
X0=100; DX=22; YE=112; YO=136
px={}
for c in range(20):
    x=X0+c*DX; e=2*c+2; o=2*c+1
    for p,y in ((e,YE),(o,YO)):
        px[p]=(x,y); h=hi.get(p)
        pins+=f'<circle cx="{x}" cy="{y}" r="{8 if h else 5}" fill="{h or "#c9a227"}" stroke="{"#fff" if h else "none"}" stroke-width="1.5"/>'
        ny = 160 if p%2 else 96; ly = 172 if p%2 else 86
        pins+=f'<text x="{x}" y="{ny}" font-size="8" text-anchor="middle" fill="#111" paint-order="stroke" stroke="#fff" stroke-width="3">{p}</text>'
        pins+=f'<text x="{x}" y="{ly}" font-size="7" text-anchor="middle" fill="#333" paint-order="stroke" stroke="#fff" stroke-width="3">{(odd if p%2 else even)[p]}</text>'

# DRV8833 box
DX0,DY0=760,300
drv_left=[("VCC / VM",RED,0),("GND",BLK,1),("AIN1 / IN1",BLU,2),("AIN2 / IN2",BLK,3),("nSLEEP / EEP / SLP",ORG,4)]
drv=f'<rect x="{DX0}" y="{DY0}" width="230" height="245" rx="8" fill="#5a2d82" stroke="#2e1545" stroke-width="2"/>'
drv+=f'<text x="{DX0+115}" y="{DY0+28}" font-size="15" fill="#fff" text-anchor="middle" font-weight="bold">DRV8833 breakout</text>'
drv+=f'<text x="{DX0+115}" y="{DY0+45}" font-size="9.5" fill="#d9c8ea" text-anchor="middle">pin names vary by board — match by function</text>'
lp={}
for name,col,i in drv_left:
    y=DY0+80+i*28; lp[i]=y
    drv+=f'<circle cx="{DX0+12}" cy="{y}" r="6" fill="{col}" stroke="#fff"/><text x="{DX0+24}" y="{y+4}" font-size="11.5" fill="#fff">{name}</text>'
oy1,oy2=DY0+80,DY0+108
drv+=f'<circle cx="{DX0+218}" cy="{oy1}" r="6" fill="{GRN}" stroke="#fff"/><text x="{DX0+206}" y="{oy1+4}" font-size="11.5" fill="#fff" text-anchor="end">AOUT1 / OUT1</text>'
drv+=f'<circle cx="{DX0+218}" cy="{oy2}" r="6" fill="{GRN}" stroke="#fff"/><text x="{DX0+206}" y="{oy2+4}" font-size="11.5" fill="#fff" text-anchor="end">AOUT2 / OUT2</text>'
drv+=f'<text x="{DX0+115}" y="{DY0+228}" font-size="10" fill="#b9a6cf" text-anchor="middle">BIN1 · BIN2 · BOUT1 · BOUT2 · ULT · FAULT: leave empty</text>'

def wire(p,i,col,bus):
    x,y=px[p]; ty=lp[i]
    if y==YE:  # top row: go up over the board
        return f'<path d="M{x} {y} V {bus} H {DX0-40-i*8} V {ty} H {DX0+6}" stroke="{col}"/>'
    return f'<path d="M{x} {y} V {bus} H {DX0-40-i*8} V {ty} H {DX0+6}" stroke="{col}"/>'
wires=wire(2,0,RED,62)+wire(6,1,BLK,56)+wire(7,2,BLU,228)+wire(9,3,BLK,238)+wire(1,4,ORG,218)
# coil wires
CX,CY=840,660
wires+=f'<path d="M{DX0+224} {oy1} H 1040 V {CY+8} H {CX+200}" stroke="{GRN}"/>'
wires+=f'<path d="M{DX0+224} {oy2} H 1030 V {CY+28} H {CX+200}" stroke="{GRN}"/>'

coil=f'<rect x="{CX-40}" y="{CY}" width="240" height="34" rx="7" fill="#555"/><rect x="{CX}" y="{CY-5}" width="130" height="44" fill="#b87333" opacity=".9"/>'
coil+="".join(f'<line x1="{CX+5+k*10}" y1="{CY-5}" x2="{CX+5+k*10}" y2="{CY+39}" stroke="#8a5a20" stroke-width="1.2"/>' for k in range(13))
coil+=f'<text x="{CX+80}" y="{CY+62}" font-size="12" text-anchor="middle">Ferrite rod + coil from the Tufgo module</text>'
coil+=f'<text x="{CX+80}" y="{CY+78}" font-size="10.5" fill="#555" text-anchor="middle">Coil wires only — receiver PCB unused. Polarity doesn\'t matter.</text>'
coil+=f'<text x="{CX+80}" y="{CY+92}" font-size="10.5" fill="#555" text-anchor="middle">Twist the two leads. No capacitor, no resistor.</text>'

legend_rows=[(RED,"Pi pin 2  (5 V)  →  DRV8833 VCC / VM"),(BLK,"Pi pin 6  (GND)  →  DRV8833 GND"),(BLU,"Pi pin 7  (GPIO 4)  →  DRV8833 AIN1 / IN1 — the 60 kHz carrier"),(BLK,"Pi pin 9  (GND)  →  DRV8833 AIN2 / IN2 — held low"),(ORG,"Pi pin 1  (3.3 V)  →  DRV8833 nSLEEP / EEP / SLP — enables the chip"),(GRN,"DRV8833 AOUT1 + AOUT2  →  the two coil wires (either way round)")]
legend=f'<rect x="40" y="330" width="640" height="230" rx="8" fill="#f4f4f4" stroke="#ccc"/><text x="56" y="358" font-size="15" font-weight="bold">Connections — 5 jumpers + 2 coil leads</text>'
for k,(c,t) in enumerate(legend_rows):
    y=388+k*30; legend+=f'<circle cx="64" cy="{y-4}" r="7" fill="{c}"/><text x="80" y="{y}" font-size="13">{t}</text>'

notes=[
 "Finding the pins: hold the Pi with the SD card on the left and the header along the far edge. Pin 1 is the inner-row pin closest to the SD card",
 "(square solder pad on the underside). Inner row reads 3V3 · G2 · G3 · G4 · GND … so GPIO 4 is the 4th inner pin and pin 9 is the 5th.",
 "Outer row reads 5V · 5V · GND … so pin 2 is the first outer pin and pin 6 is the third.",
 "",
 "Before plugging in power: the red wire must go from pin 2 to VCC/VM and nowhere else. The rest is 3.3 V or ground.",
 "Use female-to-female jumpers on the Pi; same on the DRV8833 if it has a male header (solder one on if it came bare).",
 "",
 "Power up only after everything is connected. Then:   sudo ./txtempus -s WWVB -v",
]
ntxt="".join(f'<text x="40" y="{600+k*20}" font-size="12.5" fill="{"#888" if k==7 else "#333"}">{t}</text>' for k,t in enumerate(notes))

svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">
<rect width="{W}" height="{H}" fill="#fff"/>
<text x="40" y="34" font-size="22" font-weight="bold">WWVB transmitter wiring — Raspberry Pi 2 B → DRV8833 → ferrite coil</text>
<rect x="40" y="92" width="560" height="200" rx="10" fill="#1f6b3a" stroke="#0f3d20" stroke-width="2"/>
<text x="56" y="282" font-size="14" fill="#cfe8d6">Raspberry Pi 2 Model B — viewed from above, header along the far edge</text>
<rect x="40" y="170" width="22" height="60" fill="#333"/><text x="66" y="236" font-size="10" fill="#cfe8d6">SD card</text>
<rect x="545" y="100" width="50" height="38" fill="#999"/><text x="552" y="123" font-size="9">USB</text>
<rect x="545" y="146" width="50" height="38" fill="#999"/><text x="552" y="169" font-size="9">USB</text>
<rect x="545" y="194" width="50" height="38" fill="#999"/><text x="552" y="217" font-size="9">ETH</text>
<rect x="88" y="100" width="455" height="50" fill="#111"/>
<g fill="none" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">{wires}</g>
{pins}{drv}{coil}{legend}{ntxt}
</svg>'''
pathlib.Path('wiring.svg').write_text(svg)
pathlib.Path('wiring.html').write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0}}</style></head><body>{svg}</body></html>')

from playwright.async_api import async_playwright
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':W,'height':H},device_scale_factor=2)
    await pg.goto(pathlib.Path('wiring.html').resolve().as_uri()); await pg.wait_for_timeout(200)
    await pg.screenshot(path='/mnt/user-data/outputs/WWVB_Wiring_Pi2B.png'); await b.close()
asyncio.run(m()); print('ok')
